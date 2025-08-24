#!/usr/bin/env python3
"""
Test warranty deletion functionality
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"
ACCOUNT_ADDRESS = "0xd44f559f2cb554ccbd9a4b52080707ce2ebac47a3d03907ee765a7080788fce9"

def test_warranty_deletion():
    print("🚀 Testing Warranty Deletion Flow")
    
    # Step 1: Get authentication token
    print("\n1️⃣ Getting authentication token...")
    auth_response = requests.post(f"{BASE_URL}/auth", json={
        "account_address": ACCOUNT_ADDRESS
    })
    
    if auth_response.status_code != 200:
        print(f"❌ Auth failed: {auth_response.status_code}")
        return
    
    auth_data = auth_response.json()
    token = auth_data['data']['token']
    print(f"✅ Got token")
    
    # Step 2: Create a test warranty
    print("\n2️⃣ Creating test warranty...")
    warranty_id = f"DELETE-TEST-{int(time.time())}"
    warranty_data = {
        "warranty_id": warranty_id,
        "product_name": "Test Product for Deletion",
        "description": "This warranty will be deleted",
        "purchase_date": int(time.time()) - 86400,
        "expiry_date": int(time.time()) + (365 * 24 * 60 * 60),
        "purchase_price": 50000,
        "retailer": "Test Store"
    }
    
    create_response = requests.post(
        f"{BASE_URL}/warranty/{ACCOUNT_ADDRESS}",
        json=warranty_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if create_response.status_code != 201:
        print(f"❌ Failed to create test warranty: {create_response.status_code}")
        print(create_response.text)
        return
    
    print(f"✅ Created test warranty: {warranty_id}")
    
    # Step 3: Verify warranty exists
    print("\n3️⃣ Verifying warranty exists...")
    get_response = requests.get(
        f"{BASE_URL}/warranty/{ACCOUNT_ADDRESS}/{warranty_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if get_response.status_code == 200:
        print("✅ Warranty exists and can be retrieved")
    else:
        print(f"❌ Warranty not found: {get_response.status_code}")
        return
    
    # Step 4: Delete the warranty
    print("\n4️⃣ Deleting warranty...")
    delete_response = requests.delete(
        f"{BASE_URL}/warranty/{ACCOUNT_ADDRESS}/{warranty_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    print(f"📡 Delete response status: {delete_response.status_code}")
    
    try:
        delete_data = delete_response.json()
        print(f"📡 Delete response: {json.dumps(delete_data, indent=2)}")
        
        if delete_response.status_code == 200 and delete_data.get('success'):
            print("✅ Warranty deleted successfully!")
            
            # Step 5: Verify warranty is no longer in active list
            print("\n5️⃣ Verifying warranty is removed from active list...")
            list_response = requests.get(
                f"{BASE_URL}/warranty/{ACCOUNT_ADDRESS}",
                headers={"Authorization": f"Bearer {token}"}
            )
            
            if list_response.status_code == 200:
                warranties = list_response.json().get('data', [])
                deleted_warranty = next((w for w in warranties if w['warranty_id'] == warranty_id), None)
                
                if deleted_warranty is None:
                    print("✅ Warranty successfully removed from active list")
                else:
                    print("⚠️ Warranty still appears in active list (but may be marked as inactive)")
                    
        else:
            print(f"❌ Warranty deletion failed: {delete_data.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Error parsing delete response: {e}")
        print(f"Raw response: {delete_response.text}")

if __name__ == "__main__":
    test_warranty_deletion()