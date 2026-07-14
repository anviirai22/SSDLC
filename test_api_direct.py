import requests
import json

print("=" * 60)
print("🔍 Testing Flask API Directly")
print("=" * 60)

# Test 1: Health Check
print("\n📡 Test 1: Health Check")
try:
    response = requests.get("http://localhost:5000/api/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    exit()

# Test 2: Analyze
print("\n📡 Test 2: Analyze Story")
test_data = {
    "story": "As a user, I want to login",
    "criteria": []
}

try:
    response = requests.post(
        "http://localhost:5000/api/analyze",
        json=test_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n   📊 Results from Flask:")
        print(f"   HIGH Confidence: {len(data.get('high_confidence', []))} threats")
        print(f"   LOW Confidence: {len(data.get('low_confidence', []))} threats")
        print(f"   Requirements: {len(data.get('requirements', []))}")
        
        # Show the first threat if any
        if data.get('high_confidence'):
            print(f"\n   ✅ First HIGH threat:")
            print(f"      {json.dumps(data['high_confidence'][0], indent=2)}")
        else:
            print("\n   ⚠️ No threats in response")
            print(f"   Full response: {json.dumps(data, indent=2)}")
    else:
        print(f"   ❌ Error: {response.text}")
        
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 60)