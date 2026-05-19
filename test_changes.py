#!/usr/bin/env python3
"""
Test script to verify all changes work correctly
"""

import os
import sys
import requests
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Student, Subject

def test_database_schema():
    """Test that the database has the new schema"""
    print("Testing database schema...")
    
    with app.app_context():
        # Test that we can query students with new fields
        students = Student.query.all()
        print(f"✓ Found {len(students)} students in database")
        
        if students:
            student = students[0]
            print(f"✓ Student has full_name: {student.full_name}")
            print(f"✓ Student has name_with_initials: {student.name_with_initials}")
            print(f"✓ Student ID: {student.student_id}")
            print(f"✓ Student Grade: {student.grade}")
        
        # Test that subjects exist
        subjects = Subject.query.all()
        print(f"✓ Found {len(subjects)} subjects in database")
        
        return True

def test_student_creation():
    """Test creating a new student with minimal data"""
    print("\nTesting student creation with minimal data...")
    
    with app.app_context():
        # Check if test student already exists
        existing_student = Student.query.filter_by(student_id='TEST-002').first()
        if existing_student:
            print("✓ Test student already exists (minimal data creation works)")
            print(f"✓ Student name: {existing_student.full_name}")
            print(f"✓ Student ID: {existing_student.student_id}")
            return True
        
        # Test creating student with only required fields (none are required now)
        minimal_student = Student(
            student_id='TEST-002',
            full_name='Jane Smith'
        )
        
        db.session.add(minimal_student)
        db.session.commit()
        
        # Verify it was created
        created_student = Student.query.filter_by(student_id='TEST-002').first()
        if created_student:
            print("✓ Successfully created student with minimal data")
            print(f"✓ Student name: {created_student.full_name}")
            print(f"✓ Student ID: {created_student.student_id}")
            return True
        else:
            print("✗ Failed to create student")
            return False

def test_grade_options():
    """Test that kindergarten is removed from grade options"""
    print("\nTesting grade options...")
    
    # Read the add_student.html template to check for kindergarten
    with open('templates/add_student.html', 'r') as f:
        content = f.read()
        
    if 'Kindergarten' in content:
        print("✗ Kindergarten still found in add_student.html")
        return False
    else:
        print("✓ Kindergarten removed from add_student.html")
    
    # Check edit_student.html
    with open('templates/edit_student.html', 'r') as f:
        content = f.read()
        
    if 'Kindergarten' in content:
        print("✗ Kindergarten still found in edit_student.html")
        return False
    else:
        print("✓ Kindergarten removed from edit_student.html")
    
    return True

def test_form_fields():
    """Test that form fields are no longer required"""
    print("\nTesting form field requirements...")
    
    # Check add_student.html for required attributes
    with open('templates/add_student.html', 'r') as f:
        content = f.read()
        
    required_count = content.count('required')
    if required_count == 0:
        print("✓ No required fields found in add_student.html")
    else:
        print(f"✗ Found {required_count} required fields in add_student.html")
        return False
    
    # Check edit_student.html
    with open('templates/edit_student.html', 'r') as f:
        content = f.read()
        
    required_count = content.count('required')
    if required_count == 0:
        print("✓ No required fields found in edit_student.html")
    else:
        print(f"✗ Found {required_count} required fields in edit_student.html")
        return False
    
    return True

def test_name_fields():
    """Test that new name fields are present in templates"""
    print("\nTesting new name fields...")
    
    # Check add_student.html for new fields
    with open('templates/add_student.html', 'r') as f:
        content = f.read()
        
    if 'full_name' in content and 'name_with_initials' in content:
        print("✓ New name fields found in add_student.html")
    else:
        print("✗ New name fields not found in add_student.html")
        return False
    
    # Check edit_student.html
    with open('templates/edit_student.html', 'r') as f:
        content = f.read()
        
    if 'full_name' in content and 'name_with_initials' in content:
        print("✓ New name fields found in edit_student.html")
    else:
        print("✗ New name fields not found in edit_student.html")
        return False
    
    # Check that old fields are removed
    if 'surname' in content or 'first_name' in content or 'last_name' in content:
        print("✗ Old name fields still found in templates")
        return False
    else:
        print("✓ Old name fields removed from templates")
    
    return True

def run_all_tests():
    """Run all tests"""
    print("School Management System - Change Verification Tests")
    print("=" * 60)
    
    tests = [
        ("Database Schema", test_database_schema),
        ("Student Creation", test_student_creation),
        ("Grade Options", test_grade_options),
        ("Form Fields", test_form_fields),
        ("Name Fields", test_name_fields)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✓ {test_name}: PASSED")
            else:
                print(f"✗ {test_name}: FAILED")
        except Exception as e:
            print(f"✗ {test_name}: ERROR - {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The changes have been successfully implemented.")
        return True
    else:
        print("❌ Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    run_all_tests()
