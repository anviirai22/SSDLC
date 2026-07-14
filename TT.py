# import requests
# import json

# # Test the health endpoint first
# print("=" * 60)
# print("🔍 Testing Flask API")
# print("=" * 60)

# # Test 1: Health Check
# print("\n📡 Test 1: Health Check")
# try:
#     response = requests.get("http://localhost:5000/api/health")
#     print(f"   Status: {response.status_code}")
#     print(f"   Response: {response.json()}")
# except Exception as e:
#     print(f"   ❌ Error: {e}")
#     print("   Make sure Flask is running! (python app.py)")
#     exit()

# # Test 2: Analyze a story
# print("\n📡 Test 2: Analyze User Story")
# test_story = {
#     "story": "As a new customer, I want to register using my name, email, and password so that I can create a wallet account.",
#     "criteria": [
#         "The email address must be unique",
#         "The password must not be stored in plaintext",
#         "The system must validate required fields"
#     ]
# }

# try:
#     response = requests.post(
#         "http://localhost:5000/api/analyze",
#         json=test_story,
#         headers={"Content-Type": "application/json"}
#     )
    
#     print(f"   Status: {response.status_code}")
    
#     if response.status_code == 200:
#         data = response.json()
#         print(f"\n   📊 Results:")
#         print(f"   HIGH Confidence: {len(data.get('high_confidence', []))} threats")
#         print(f"   LOW Confidence: {len(data.get('low_confidence', []))} threats")
#         print(f"   Requirements: {len(data.get('requirements', []))}")
        
#         if data.get('high_confidence'):
#             print("\n   ✅ HIGH Confidence Threats:")
#             for t in data['high_confidence'][:3]:
#                 print(f"      - [{t['severity']}] {t['category']}: {t['description'][:60]}...")
        
#         if data.get('low_confidence'):
#             print("\n   ⚠️ LOW Confidence Threats:")
#             for t in data['low_confidence'][:3]:
#                 print(f"      - [{t['severity']}] {t['category']}: {t['description'][:60]}...")
#     else:
#         print(f"   ❌ Error: {response.text}")
        
# except Exception as e:
#     print(f"   ❌ Error: {e}")

# print("\n" + "=" * 60)
# print("✅ Test complete")
# print("=" * 60)


import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

def test_gemini():
    print("=" * 60)
    print("🔍 Testing Gemini API")
    print("=" * 60)
    
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("❌ GEMINI_API_KEY not found in .env file")
        print("   Please add: GEMINI_API_KEY=your-key-here")
        return
    
    print(f"✅ API Key found: {api_key[:10]}...")
    
    models_to_try = [
        "gemini-2.0-flash-exp",
        "gemini-2.5-flash",
        "gemini-1.5-flash",
        "gemini-1.5-pro",
    ]
    
    client = genai.Client()
    
    for model in models_to_try:
        try:
            print(f"\n📡 Testing model: {model}")
            response = client.models.generate_content(
                model=model,
                contents="Hello, are you working? Respond with a short confirmation.",
            )
            print(f"   ✅ SUCCESS! Response: {response.text[:100]}...")
            print(f"   🎉 This model works! Use: {model}")
            return
        except Exception as e:
            print(f"   ❌ Failed: {str(e)[:80]}...")
    
    print("\n❌ All models failed. Your API key might be invalid or expired.")

if __name__ == "__main__":
    test_gemini()