#!/usr/bin/env python3
"""
Test warranty creation functionality
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"
ACCOUNT_ADDRESS = "0xd44f559f2cb554ccbd9a4b52080707ce2ebac47a3d03907ee765a7080788fce9"

def test_warranty_creation():
    print("🚀 Testing Warranty Creation Flow")
    
    # Step 1: Get authentication token
    print("\n1️⃣ Getting authentication token...")
    auth_response = requests.post(f"{BASE_URL}/auth", json={
        "account_address": ACCOUNT_ADDRESS
    })
    
    if auth_response.status_code != 200:
        print(f"❌ Auth failed: {auth_response.status_code}")
        print(auth_response.text)
        return
    
    auth_data = auth_response.json()
    if not auth_data.get('success'):
        print(f"❌ Auth failed: {auth_data}")
        return
    
    token = auth_data['data']['token']
    print(f"✅ Got token: {token[:50]}...")
    
    # Step 2: Create a warranty
    print("\n2️⃣ Creating warranty...")
    warranty_data = {
        "warranty_id": f"TEST-{int(time.time())}",
        "product_name": "Test Laptop",
        "description": "Gaming laptop for testing",
        "purchase_date": int(time.time()) - 86400,  # Yesterday
        "expiry_date": int(time.time()) + (365 * 24 * 60 * 60),  # 1 year from now
        "purchase_price": 150000,  # $1500.00 in cents
        "retailer": "Test Electronics Store"
    }
    
    print(f"📝 Warranty data: {json.dumps(warranty_data, indent=2)}")
    
    warranty_response = requests.post(
        f"{BASE_URL}/warranty/{ACCOUNT_ADDRESS}",
        json=warranty_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"📡 Response status: {warranty_response.status_code}")
    print(f"📡 Response text: {warranty_response.text}")
    
    try:
        response_json = warranty_response.json()
        print(f"📡 Response JSON: {json.dumps(response_json, indent=2)}")
    except:
        print("❌ Could not parse JSON response")
    
    if warranty_response.status_code == 201:
        print("✅ Warranty created successfully!")
        
        # Step 3: Verify the warranty was created
        print("\n3️⃣ Verifying warranty creation...")
        get_response = requests.get(
            f"{BASE_URL}/warranty/{ACCOUNT_ADDRESS}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if get_response.status_code == 200:
            warranties = get_response.json()
            print(f"📊 Found {len(warranties.get('data', []))} warranties")
            if warranties.get('data'):
                print(f"📋 Latest warranty: {warranties['data'][-1]['product_name']}")
        
    else:
        print(f"❌ Warranty creation failed: {warranty_response.status_code}")

if __name__ == "__main__":
    test_warranty_creation()