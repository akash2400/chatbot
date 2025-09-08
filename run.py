#!/usr/bin/env python3
"""
Navy Act Legal Chatbot - Main Entry Point

This script starts the Flask application for the Navy Act Legal Chatbot.
Make sure Ollama is running with the LLaMA model before starting.
"""

import os
import sys
import subprocess
import time
import requests

def check_ollama():
    """Check if Ollama is running and has the required model"""
    try:
        # Check if Ollama is running
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            model_names = [model['name'] for model in models]
            
            # Check for LLaMA model
            llama_models = [name for name in model_names if 'llama' in name.lower()]
            if not llama_models:
                print("❌ LLaMA model not found in Ollama.")
                print("Please run: ollama pull llama2")
                return False
            else:
                print(f"✅ Ollama is running with models: {', '.join(model_names)}")
                return True
        else:
            print("❌ Ollama is not responding properly.")
            return False
    except requests.exceptions.RequestException:
        print("❌ Ollama is not running.")
        print("Please start Ollama with: ollama serve")
        return False

def check_data_file():
    """Check if the Navy Act data file exists"""
    data_file = "navy_act_data.json"
    if os.path.exists(data_file):
        print(f"✅ Data file found: {data_file}")
        return True
    else:
        print(f"❌ Data file not found: {data_file}")
        print("Please ensure your Navy Act JSON data is in the root directory.")
        return False

def main():
    """Main entry point"""
    print("🚀 Starting Navy Act Legal Chatbot...")
    print("=" * 50)
    
    # Check prerequisites
    print("Checking prerequisites...")
    
    if not check_ollama():
        print("\n❌ Ollama setup required. Please:")
        print("1. Install Ollama: https://ollama.ai/")
        print("2. Start Ollama: ollama serve")
        print("3. Pull LLaMA model: ollama pull llama2")
        sys.exit(1)
    
    if not check_data_file():
        print("\n❌ Data file required. Please:")
        print("1. Add your Navy Act JSON data as 'navy_act_data.json'")
        print("2. Ensure it follows the required format")
        sys.exit(1)
    
    print("\n✅ All prerequisites met!")
    print("=" * 50)
    
    # Start the Flask application
    print("🌐 Starting Flask application...")
    print("📱 Web interface will be available at: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Shutting down Navy Act Legal Chatbot...")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
