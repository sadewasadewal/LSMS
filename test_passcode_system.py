#!/usr/bin/env python3
"""
Test script to verify the passcode protection system for marks editing
"""

import requests
import json

# Base URL for the application
BASE_URL = "http://localhost:5000"

def test_passcode_verification():
    """Test the passcode verification endpoint"""
    
    print("Testing Passcode Protection System")
    print("=" * 40)
    
    # Test with correct passcode
    print("\n1. Testing with correct passcode...")
    correct_data = {'passcode': 'admin555'}
    
    try:
        response = requests.post(f"{BASE_URL}/verify-passcode", data=correct_data)
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✓ Correct passcode accepted")
            else:
                print(f"✗ Correct passcode rejected: {result.get('message')}")
        else:
            print(f"✗ Request failed with status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to the application. Make sure it's running on localhost:5000")
        return
    except Exception as e:
        print(f"✗ Error: {e}")
        return
    
    # Test with incorrect passcode
    print("\n2. Testing with incorrect passcode...")
    incorrect_data = {'passcode': 'wrong123'}
    
    try:
        response = requests.post(f"{BASE_URL}/verify-passcode", data=incorrect_data)
        if response.status_code == 200:
            result = response.json()
            if not result.get('success'):
                print("✓ Incorrect passcode rejected")
            else:
                print("✗ Incorrect passcode accepted (security issue!)")
        else:
            print(f"✗ Request failed with status: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test with empty passcode
    print("\n3. Testing with empty passcode...")
    empty_data = {'passcode': ''}
    
    try:
        response = requests.post(f"{BASE_URL}/verify-passcode", data=empty_data)
        if response.status_code == 200:
            result = response.json()
            if not result.get('success'):
                print("✓ Empty passcode rejected")
            else:
                print("✗ Empty passcode accepted (security issue!)")
        else:
            print(f"✗ Request failed with status: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n" + "=" * 40)
    print("Passcode system test completed!")
    print("\nTo change the passcode:")
    print("1. Create a .env file in the project root")
    print("2. Add: MARKS_EDIT_PASSCODE=your_new_passcode")
    print("3. Restart the application")

if __name__ == "__main__":
    test_passcode_verification()

