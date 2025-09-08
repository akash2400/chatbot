#!/usr/bin/env python3
"""
Embedding Extraction Script for Navy Act Legal Chatbot
Extracts embeddings from JSON data and stores in SQLite database
"""

import sqlite3
import json
import numpy as np
from sentence_transformers import SentenceTransformer
import os
import sys

def create_database():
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
    print("✅ Database created successfully!")

def load_json_data(json_file_path):
    """Load Navy Act data from JSON file"""
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✅ Loaded {len(data)} sections from {json_file_path}")
        return data
    except Exception as e:
        print(f"❌ Error loading JSON file: {e}")
        return None

def extract_embeddings_and_store(data):
    """Extract embeddings and store in database"""
    print("🤖 Loading SentenceTransformer model...")
    
    # Load the embedding model
    model = SentenceTransformer('all-MiniLM-L6-v2')
    print("✅ Model loaded successfully!")
    
    # Connect to database
    conn = sqlite3.connect('navy_act.db')
    cursor = conn.cursor()
    
    # Clear existing data
    cursor.execute('DELETE FROM sections')
    conn.commit()
    print("🗑️  Cleared existing data")
    
    print("📊 Processing sections and extracting embeddings...")
    
    for i, (section_id, section_info) in enumerate(data.items(), 1):
        try:
            title = section_info.get('title', '')
            content = section_info.get('content', '')
            
            # Combine title and content for embedding
            full_text = f"{title} {content}"
            
            # Generate embedding
            embedding = model.encode(full_text)
            
            # Store in database
            cursor.execute('''
                INSERT INTO sections (section_id, section_heading, section_content, embedding)
                VALUES (?, ?, ?, ?)
            ''', (section_id, title, content, embedding.tobytes()))
            
            if i % 10 == 0:
                print(f"📝 Processed {i}/{len(data)} sections...")
                
        except Exception as e:
            print(f"❌ Error processing section {section_id}: {e}")
            continue
    
    conn.commit()
    conn.close()
    print(f"✅ Successfully processed and stored {len(data)} sections with embeddings!")

def verify_database():
    """Verify the database contents"""
    conn = sqlite3.connect('navy_act.db')
    cursor = conn.cursor()
    
    # Count total sections
    cursor.execute('SELECT COUNT(*) FROM sections')
    count = cursor.fetchone()[0]
    
    # Check a few sample sections
    cursor.execute('SELECT section_id, section_heading, LENGTH(embedding) FROM sections LIMIT 5')
    samples = cursor.fetchall()
    
    conn.close()
    
    print(f"📊 Database verification:")
    print(f"   Total sections: {count}")
    print(f"   Sample sections:")
    for section_id, heading, embedding_size in samples:
        print(f"     - {section_id}: {heading[:50]}... (embedding: {embedding_size} bytes)")

def main():
    """Main function"""
    print("🚀 Navy Act Legal Chatbot - Embedding Extraction")
    print("=" * 60)
    
    # Check if JSON file exists
    json_file = 'navy_act_data.json'
    if not os.path.exists(json_file):
        print(f"❌ JSON file not found: {json_file}")
        print("Please ensure your Navy Act JSON data is in the current directory.")
        sys.exit(1)
    
    # Create database
    create_database()
    
    # Load JSON data
    data = load_json_data(json_file)
    if not data:
        sys.exit(1)
    
    # Extract embeddings and store
    extract_embeddings_and_store(data)
    
    # Verify database
    verify_database()
    
    print("\n🎉 Embedding extraction completed successfully!")
    print("📁 Database file: navy_act.db")
    print("🔍 You can now start the Flask application!")

if __name__ == "__main__":
    main()
