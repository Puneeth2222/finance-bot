#!/usr/bin/env python3
"""
Test database and API connections
"""

import os
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

def test_database_connection():
    """Test PostgreSQL database connection"""
    try:
        from config import config
        from sqlalchemy import create_engine, text
        
        print("🔍 Testing database connection...")
        engine = create_engine(config.DB_URI)
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"✅ Database connected successfully!")
            print(f"   PostgreSQL version: {version[:50]}...")
            
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_gemini_api():
    """Test Gemini API connection"""
    try:
        from config import config
        import google.generativeai as genai
        
        print("🔍 Testing Gemini API connection...")
        genai.configure(api_key=config.GEMINI_API_KEY)
        
        model = genai.GenerativeModel(config.GEMINI_MODEL)
        response = model.generate_content("Hello, this is a test.")
        
        print("✅ Gemini API connected successfully!")
        print(f"   Test response: {response.text[:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ Gemini API connection failed: {e}")
        return False

def test_vector_store():
    """Test ChromaDB vector store"""
    try:
        print("🔍 Testing vector store...")
        from rag.vector_store import FinancialRAG
        
        rag = FinancialRAG()
        rag.initialize_compliance_data()
        
        # Test search
        results = rag.search_similar("investment advice", n_results=1)
        
        print("✅ Vector store working successfully!")
        print(f"   Test search returned {len(results)} results")
        
        return True
    except Exception as e:
        print(f"❌ Vector store test failed: {e}")
        return False

def main():
    print("🧪 Financial Chatbot Connection Tests")
    print("=" * 40)
    
    tests = [
        ("Database", test_database_connection),
        ("Gemini API", test_gemini_api),
        ("Vector Store", test_vector_store)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n📋 Testing {test_name}...")
        results[test_name] = test_func()
    
    print("\n" + "=" * 40)
    print("📊 Test Results Summary:")
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {test_name}: {status}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n🎉 All tests passed! Your system is ready to run.")
    else:
        print("\n⚠️  Some tests failed. Please check your configuration.")
        sys.exit(1)

if __name__ == "__main__":
    main()