# Navy Act Legal Chatbot

A Flask-based legal chatbot that answers questions about the Navy Act, 1957 using advanced NLP techniques including semantic search, reranking, and local LLM integration.

## Architecture

The application follows a multi-layered architecture:

1. **Data Layer**: SQLite database storing Navy Act sections with embeddings
2. **Indexing Layer**: FAISS vector index for semantic similarity search
3. **Reranking Layer**: CrossEncoder for precision filtering
4. **Answer Generation**: Ollama with LLaMA 7B for natural language responses
5. **Application Layer**: Flask web interface

## Features

- ✅ Semantic search using sentence transformers
- ✅ FAISS vector indexing for fast retrieval
- ✅ CrossEncoder reranking for precision
- ✅ Local LLM integration with Ollama
- ✅ Modern web interface
- ✅ Section reference citations
- ✅ SQLite database for data persistence

## Prerequisites

1. **Python 3.8+**
2. **Ollama installed and running** with LLaMA 7B model
3. **Navy Act data in JSON format**

## Installation

1. Clone or download this repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Ensure Ollama is running with LLaMA model:
```bash
ollama serve
ollama pull llama2
```

## Data Format

The application expects a JSON file named `navy_act_data.json` in the root directory with the following structure:

```json
{
  "section_id": {
    "title": "Section Title",
    "content": "Section content text..."
  }
}
```

## Usage

1. **Prepare your data**: Replace the sample `navy_act_data.json` with your complete Navy Act data
2. **Start the application**:
```bash
python app.py
```

3. **Access the web interface**: Open http://localhost:5000 in your browser
4. **Load data**: Click the "Load Data" button to initialize the system
5. **Ask questions**: Type your questions about the Navy Act

## API Endpoints

- `GET /`: Main web interface
- `POST /load_data`: Load and process Navy Act data
- `POST /chat`: Send a query and get a response

## Example Queries

- "Who is subject to naval law under the Navy Act?"
- "What are the powers of the Central Government to make regulations?"
- "What happens if someone is absent without leave?"
- "How are regulations laid before Parliament?"

## System Flow

1. User enters a query
2. System encodes query using sentence transformer
3. FAISS retrieves top-5 relevant sections
4. CrossEncoder reranks and selects top-2 sections
5. Ollama generates answer with section references
6. Response displayed to user

## Technical Details

- **Embedding Model**: all-MiniLM-L6-v2 (384 dimensions)
- **Reranker**: ms-marco-MiniLM-L-6-v2
- **Vector Index**: FAISS IndexFlatIP
- **LLM**: Ollama with LLaMA 7B
- **Database**: SQLite with BLOB embeddings storage

## Troubleshooting

1. **Ollama not responding**: Ensure Ollama is running on localhost:11434
2. **Model not found**: Pull the LLaMA model with `ollama pull llama2`
3. **Data loading errors**: Check JSON format and file path
4. **Memory issues**: Reduce batch size or use smaller models

## Customization

- Modify the prompt template in `generate_answer()` method
- Adjust top-k retrieval and reranking parameters
- Change embedding model or LLM as needed
- Customize the web interface styling

## Security Notes

- All processing happens locally
- No data is sent to external services
- Embeddings and models are stored locally
- SQLite database provides data persistence
