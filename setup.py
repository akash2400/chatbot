#!/usr/bin/env python3
"""
Setup script for Navy Act Legal Chatbot
"""

import subprocess
import sys
import os

def install_requirements():
    """Install Python requirements"""
    print("📦 Installing Python requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def check_ollama_installation():
    """Check if Ollama is installed"""
    try:
        result = subprocess.run(["ollama", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Ollama is installed: {result.stdout.strip()}")
            return True
        else:
            print("❌ Ollama is not installed or not in PATH")
            return False
    except FileNotFoundError:
        print("❌ Ollama is not installed")
        return False

def setup_ollama():
    """Setup Ollama with LLaMA model"""
    print("🤖 Setting up Ollama...")
    
    # Check if Ollama is installed
    if not check_ollama_installation():
        print("Please install Ollama from: https://ollama.ai/")
        return False
    
    # Start Ollama service
    print("🚀 Starting Ollama service...")
    try:
        # Check if Ollama is already running
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            print("✅ Ollama is already running")
        else:
            print("❌ Ollama is not running. Please start it with: ollama serve")
            return False
    except:
        print("❌ Ollama is not running. Please start it with: ollama serve")
        return False
    
    # Pull LLaMA model
    print("📥 Pulling LLaMA model...")
    try:
        subprocess.check_call(["ollama", "pull", "llama2"])
        print("✅ LLaMA model pulled successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error pulling LLaMA model: {e}")
        return False

def create_sample_data():
    """Create sample data file if it doesn't exist"""
    if not os.path.exists("navy_act_data.json"):
        print("📄 Creating sample data file...")
        sample_data = {
            "1": {
                "title": "Short title, extent and commencement.",
                "content": "This Act may be called the Navy Act, 1957. It extends to the whole of India. It shall come into force on such date as the Central Government may, by notification in the Official Gazette, appoint."
            },
            "2": {
                "title": "Definitions.",
                "content": "In this Act, unless the context otherwise requires,— (a) \"active service\" means service in or with the naval forces engaged in operations against an enemy or in operations in which the naval forces are engaged in hostilities; (b) \"Chief of the Naval Staff\" means the officer commanding the naval forces; (c) \"civil offence\" means an offence which is triable by a criminal court; (d) \"civil prison\" means any jail or place used for the detention of any criminal prisoner under the Prisons Act, 1894, or under any other law for the time being in force; (e) \"commanding officer\" means the officer in command of a ship or establishment; (f) \"court-martial\" means a court-martial held under this Act; (g) \"enemy\" includes all armed mutineers, armed rebels, armed rioters, pirates and any person in arms against whom it is the duty of any person subject to naval law to take action; (h) \"naval forces\" means the Indian Navy; (i) \"naval law\" means the law contained in this Act and the rules and regulations made thereunder; (j) \"officer\" means a person commissioned, gazetted or in pay as an officer of the naval forces; (k) \"prescribed\" means prescribed by rules made under this Act; (l) \"sailor\" means a person in or belonging to the naval forces, other than an officer; (m) \"ship\" includes any vessel used in the naval service; (n) \"superior officer\" means, in relation to a person subject to naval law, an officer or sailor to whose command such person is for the time being subject."
            }
        }
        
        import json
        with open("navy_act_data.json", "w", encoding="utf-8") as f:
            json.dump(sample_data, f, indent=2, ensure_ascii=False)
        
        print("✅ Sample data file created!")
        print("📝 Please replace 'navy_act_data.json' with your complete Navy Act data")
    else:
        print("✅ Data file already exists")

def main():
    """Main setup function"""
    print("⚙️  Navy Act Legal Chatbot Setup")
    print("=" * 40)
    
    # Install Python requirements
    if not install_requirements():
        print("❌ Setup failed at requirements installation")
        return
    
    # Setup Ollama
    if not setup_ollama():
        print("❌ Setup failed at Ollama configuration")
        print("Please manually:")
        print("1. Install Ollama from: https://ollama.ai/")
        print("2. Start Ollama: ollama serve")
        print("3. Pull LLaMA: ollama pull llama2")
        return
    
    # Create sample data
    create_sample_data()
    
    print("\n🎉 Setup completed successfully!")
    print("=" * 40)
    print("Next steps:")
    print("1. Replace 'navy_act_data.json' with your complete Navy Act data")
    print("2. Run the application: python run.py")
    print("3. Open http://localhost:5000 in your browser")
    print("4. Click 'Load Data' button to initialize the system")

if __name__ == "__main__":
    main()
