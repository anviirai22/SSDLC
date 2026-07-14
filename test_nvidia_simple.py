# test_nvidia_simple.py
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("NVIDIA_API_KEY")
print(f"API Key exists: {bool(api_key)}")

if api_key:
    client = OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=api_key
    )
    
    try:
        print("🔄 Sending test request to NVIDIA NIM...")
        response = client.chat.completions.create(
            model="nvidia/llama-3.3-nemotron-super-49b-v1.5",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "List 5 STRIDE threats for a user registration system."}
            ],
            max_tokens=500,
            temperature=0.1
        )
        print("✅ NVIDIA NIM is working!")
        print("\n" + "=" * 50)
        #print(response.choices[0].message.content)
        print(response.choices[0].message)
        print("=" * 50)
    except Exception as e:
        print(f"❌ Error: {e}")