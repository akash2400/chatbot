from flask import Flask, render_template, request, jsonify
import sqlite3
import json
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from sentence_transformers import CrossEncoder
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Global variables for models and index
embedding_model = None
reranker_model = None
faiss_index = None
section_data = {}

class NavyActChatbot:
    def __init__(self):
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.reranker_model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        self.faiss_index = None
        self.section_data = {}
        self.ollama_url = "http://localhost:11434/api/generate"
        
    def load_data_from_json(self, json_file_path):
        """Load Navy Act data from JSON file"""
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Store section data
        self.section_data = data
        
        # Create database and store sections
        self.create_database()
        self.store_sections_to_db()
        
        # Generate embeddings and create FAISS index
        self.create_embeddings_and_index()
        
    def create_database(self):
        """Create SQLite database with sections table"""
        conn = sqlite3.connect('navy_act.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sections (
                section_id TEXT PRIMARY KEY,
                section_heading TEXT,
                section_content TEXT,
                embedding BLOB
            )
        ''')
        
        conn.commit()
        conn.close()
        
    def store_sections_to_db(self):
        """Store sections in SQLite database"""
        conn = sqlite3.connect('navy_act.db')
        cursor = conn.cursor()
        
        for section_id, section_info in self.section_data.items():
            cursor.execute('''
                INSERT OR REPLACE INTO sections (section_id, section_heading, section_content)
                VALUES (?, ?, ?)
            ''', (section_id, section_info['title'], section_info['content']))
        
        conn.commit()
        conn.close()
        
    def create_embeddings_and_index(self):
        """Generate embeddings and create FAISS index"""
        conn = sqlite3.connect('navy_act.db')
        cursor = conn.cursor()
        
        # Get all sections
        cursor.execute('SELECT section_id, section_content FROM sections')
        sections = cursor.fetchall()
        
        # Generate embeddings
        embeddings = []
        section_ids = []
        
        for section_id, content in sections:
            # Combine title and content for embedding
            full_text = f"{self.section_data[section_id]['title']} {content}"
            embedding = self.embedding_model.encode(full_text)
            embeddings.append(embedding)
            section_ids.append(section_id)
            
            # Store embedding in database
            cursor.execute('''
                UPDATE sections SET embedding = ? WHERE section_id = ?
            ''', (embedding.tobytes(), section_id))
        
        conn.commit()
        conn.close()
        
        # Create FAISS index
        embeddings_array = np.array(embeddings).astype('float32')
        dimension = embeddings_array.shape[1]
        
        self.faiss_index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        self.faiss_index.add(embeddings_array)
        
        # Store section IDs for mapping
        self.section_ids = section_ids
        
    def retrieve_relevant_sections(self, query, top_k=5):
        """Retrieve top-k relevant sections using FAISS"""
        query_embedding = self.embedding_model.encode(query)
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        
        # Search FAISS index
        scores, indices = self.faiss_index.search(query_embedding, top_k)
        
        # Get section IDs and scores
        relevant_sections = []
        for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < len(self.section_ids):
                section_id = self.section_ids[idx]
                relevant_sections.append({
                    'section_id': section_id,
                    'score': float(score),
                    'title': self.section_data[section_id]['title'],
                    'content': self.section_data[section_id]['content']
                })
        
        return relevant_sections
        
    def rerank_sections(self, query, sections):
        """Rerank sections using CrossEncoder"""
        if not sections:
            return sections
            
        # Prepare query-document pairs for reranking
        pairs = [(query, f"{section['title']} {section['content']}") for section in sections]
        
        # Get reranking scores
        rerank_scores = self.reranker_model.predict(pairs)
        
        # Sort sections by rerank scores
        for i, section in enumerate(sections):
            section['rerank_score'] = float(rerank_scores[i])
            
        sections.sort(key=lambda x: x['rerank_score'], reverse=True)
        
        return sections[:2]  # Return top 2 after reranking
        
    def generate_answer(self, query, relevant_sections):
        """Generate answer using Ollama LLM"""
        if not relevant_sections:
            return "I couldn't find relevant information in the Navy Act, 1957 to answer your question."
        
        # Prepare context
        context = ""
        for section in relevant_sections:
            context += f"Section {section['section_id']}: {section['title']}\n{section['content']}\n\n"
        
        # Create prompt
        prompt = f"""You are a legal assistant. Use the Navy Act, 1957 to answer questions. 
Only answer from the provided context. Do not invent new information.  

Context: {context}

Question: {query}

Answer:"""
        
        # Call Ollama API
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": "llama2",
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get('response', 'Unable to generate answer.')
                
                # Add section references
                section_refs = [f"Section {s['section_id']}" for s in relevant_sections]
                answer += f"\n\nReferences: {', '.join(section_refs)}"
                
                return answer
            else:
                return "Error generating answer from the language model."
                
        except Exception as e:
            return f"Error connecting to language model: {str(e)}"
    
    def process_query(self, query):
        """Main method to process user query"""
        # Retrieve relevant sections
        relevant_sections = self.retrieve_relevant_sections(query, top_k=5)
        
        # Rerank sections
        reranked_sections = self.rerank_sections(query, relevant_sections)
        
        # Generate answer
        answer = self.generate_answer(query, reranked_sections)
        
        return {
            'answer': answer,
            'relevant_sections': reranked_sections
        }

# Initialize chatbot
chatbot = NavyActChatbot()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        # Process query
        result = chatbot.process_query(query)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/load_data', methods=['POST'])
def load_data():
    try:
        # Check if JSON file exists
        json_file = 'navy_act_data.json'
        if not os.path.exists(json_file):
            return jsonify({'error': 'navy_act_data.json file not found'}), 404
        
        # Load data
        chatbot.load_data_from_json(json_file)
        
        return jsonify({'message': 'Data loaded successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
