#!/usr/bin/env python3
"""
Comprehensive System Test
Tests all major functionality of the school management system
"""

import requests
import json
from datetime import datetime, date

BASE_URL = "http://localhost:5000"

def test_connection():
    """Test if the application is running"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        print(f"✅ Connection test: {response.status_code}")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def test_admin_login():
    """Test admin login functionality"""
    try:
        # Test login page
        response = requests.get(f"{BASE_URL}/admin/login")
        if response.status_code == 200:
            print("✅ Admin login page accessible")
        else:
            print(f"❌ Admin login page failed: {response.status_code}")
            return False
        
        # Test login with default credentials
        login_data = {
            'username': 'admin',
            'password': 'admin123'
        }
        
        session = requests.Session()
        response = session.post(f"{BASE_URL}/admin/login", data=login_data, allow_redirects=False)
        
        if response.status_code == 302:  # Redirect after successful login
            print("✅ Admin login successful")
            return session
        else:
            print(f"❌ Admin login failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Admin login test failed: {e}")
        return False

def test_students_page(session):
    """Test students page functionality"""
    try:
        response = session.get(f"{BASE_URL}/students")
        if response.status_code == 200:
            print("✅ Students page accessible")
            return True
        else:
            print(f"❌ Students page failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Students page test failed: {e}")
        return False

def test_add_student(session):
    """Test adding a new student"""
    try:
        student_data = {
            'student_id': 'TEST001',
            'surname': 'Test',
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john.doe@test.com',
            'phone': '1234567890',
            'date_of_birth': '2010-01-01',
            'grade': '10',
            'class_name': 'A',
            'address': '123 Test Street',
            'emergency_contact': 'Jane Doe',
            'emergency_phone': '0987654321'
        }
        
        response = session.post(f"{BASE_URL}/students/add", data=student_data, allow_redirects=False)
        
        if response.status_code == 302:  # Redirect after successful creation
            print("✅ Add student successful")
            return True
        else:
            print(f"❌ Add student failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Add student test failed: {e}")
        return False

def test_add_subject(session):
    """Test adding a new subject"""
    try:
        subject_data = {
            'name': 'Test Mathematics',
            'code': 'MATH101',
            'description': 'Test Mathematics Course'
        }
        
        response = session.post(f"{BASE_URL}/subjects/add", data=subject_data, allow_redirects=False)
        
        if response.status_code == 302:  # Redirect after successful creation
            print("✅ Add subject successful")
            return True
        else:
            print(f"❌ Add subject failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Add subject test failed: {e}")
        return False

def test_add_marks(session):
    """Test adding marks for a student"""
    try:
        # First, get the student ID (assuming TEST001 was created)
        students_response = session.get(f"{BASE_URL}/students")
        if "TEST001" not in students_response.text:
            print("❌ Test student not found")
            return False
        
        # Get student ID from the page (simplified - in real test would parse HTML)
        student_id = 1  # Assuming first student
        
        marks_data = {
            'subject_id': '1',  # Assuming first subject
            'year': '2024',
            'term': 'Term 1',
            'marks': '85',
            'grade': 'A',
            'passcode': 'admin555'  # Default passcode
        }
        
        response = session.post(f"{BASE_URL}/students/{student_id}/marks/add", data=marks_data, allow_redirects=False)
        
        if response.status_code == 302:  # Redirect after successful creation
            print("✅ Add marks successful")
            return True
        else:
            print(f"❌ Add marks failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Add marks test failed: {e}")
        return False

def test_student_report(session):
    """Test student report functionality"""
    try:
        student_id = 1  # Assuming first student
        
        response = session.get(f"{BASE_URL}/students/{student_id}/report")
        
        if response.status_code == 200:
            print("✅ Student report accessible")
            return True
        else:
            print(f"❌ Student report failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Student report test failed: {e}")
        return False

def test_extra_curricular_activities(session):
    """Test extra curricular activities functionality"""
    try:
        student_id = 1  # Assuming first student
        
        response = session.get(f"{BASE_URL}/students/{student_id}/activities")
        
        if response.status_code == 200:
            print("✅ Extra curricular activities page accessible")
            return True
        else:
            print(f"❌ Extra curricular activities failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Extra curricular activities test failed: {e}")
        return False

def test_student_progress(session):
    """Test student progress functionality"""
    try:
        student_id = 1  # Assuming first student
        
        response = session.get(f"{BASE_URL}/students/{student_id}/progress")
        
        if response.status_code == 200:
            print("✅ Student progress page accessible")
            return True
        else:
            print(f"❌ Student progress failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Student progress test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Starting Comprehensive System Test")
    print("=" * 50)
    
    # Test 1: Connection
    if not test_connection():
        print("❌ Cannot proceed - application not running")
        return
    
    # Test 2: Admin Login
    session = test_admin_login()
    if not session:
        print("❌ Cannot proceed - admin login failed")
        return
    
    # Test 3: Core Pages
    test_students_page(session)
    test_add_student(session)
    test_add_subject(session)
    
    # Test 4: Marks System
    test_add_marks(session)
    
    # Test 5: New Features
    test_student_report(session)
    test_extra_curricular_activities(session)
    test_student_progress(session)
    
    print("=" * 50)
    print("🎉 System test completed!")
    print("\nTo manually test the system:")
    print("1. Go to http://localhost:5000")
    print("2. Login with admin/admin123")
    print("3. Test all features including marks, reports, and activities")

if __name__ == "__main__":
    main()

