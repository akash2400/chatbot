#!/usr/bin/env python3
"""
Model Download Script for Navy Act Legal Chatbot
Downloads and caches all required models locally
"""

import os
import sys
from sentence_transformers import SentenceTransformer
from sentence_transformers import CrossEncoder

def download_sentence_transformer():
    """Download and cache the sentence transformer model"""
    print("📥 Downloading SentenceTransformer model: all-MiniLM-L6-v2")
    try:
        # Set cache directory to local models folder
        cache_dir = os.path.join(os.getcwd(), "models", "sentence_transformers")
        os.makedirs(cache_dir, exist_ok=True)
        
        # Download the model
        model = SentenceTransformer('all-MiniLM-L6-v2', cache_folder=cache_dir)
        print("✅ SentenceTransformer model downloaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Error downloading SentenceTransformer model: {e}")
        return False

def download_cross_encoder():
    """Download and cache the CrossEncoder model"""
    print("📥 Downloading CrossEncoder model: ms-marco-MiniLM-L-6-v2")
    try:
        # Download the model (it will be cached automatically)
        model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        print("✅ CrossEncoder model downloaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Error downloading CrossEncoder model: {e}")
        return False

def main():
    """Main function to download all models"""
    print("🤖 Navy Act Legal Chatbot - Model Download")
    print("=" * 50)
    
    # Create models directory
    models_dir = os.path.join(os.getcwd(), "models")
    os.makedirs(models_dir, exist_ok=True)
    print(f"📁 Models directory created: {models_dir}")
    
    # Download models
    success = True
    
    if not download_sentence_transformer():
        success = False
    
    if not download_cross_encoder():
        success = False
    
    if success:
        print("\n🎉 All models downloaded successfully!")
        print("📁 Models are cached in the 'models' directory")
    else:
        print("\n❌ Some models failed to download")
        sys.exit(1)

if __name__ == "__main__":
    main()
