#!/usr/bin/env python3
"""
Simple test script to check API endpoints
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_endpoint(endpoint, method="GET", data=None):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    print(f"\n🔍 Testing {method} {url}")
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - is the server running?")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 Testing Aptos Warranty Vault API")
    
    # Test root endpoint
    test_endpoint("/")
    
    # Test health endpoint
    test_endpoint("/health")
    
    # Test auth endpoint
    test_endpoint("/auth", "POST", {
        "account_address": "0xd44f559f2cb554ccbd9a4b52080707ce2ebac47a3d03907ee765a7080788fce9"
    })
    
    # Test stats endpoint
    test_endpoint("/stats")