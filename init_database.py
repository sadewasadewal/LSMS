#!/usr/bin/env python3
"""
Initialize database with new schema
"""

import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Student, Subject

def init_database():
    """Initialize the database with new schema"""
    
    with app.app_context():
        print("Creating database with new schema...")
        
        # Create all tables
        db.create_all()
        
        # Initialize default subjects
        default_subjects = [
            {'name': 'Mathematics', 'code': 'MATH', 'description': 'Core mathematics curriculum'},
            {'name': 'English Language', 'code': 'ENG', 'description': 'English language and literature'},
            {'name': 'Science', 'code': 'SCI', 'description': 'General science curriculum'},
            {'name': 'Social Studies', 'code': 'SOC', 'description': 'History, geography, and social sciences'},
            {'name': 'Physical Education', 'code': 'PE', 'description': 'Physical education and sports'},
            {'name': 'Art', 'code': 'ART', 'description': 'Visual arts and creativity'},
            {'name': 'Music', 'code': 'MUS', 'description': 'Music theory and practice'},
            {'name': 'Computer Science', 'code': 'CS', 'description': 'Computer programming and technology'}
        ]
        
        for subject_data in default_subjects:
            existing_subject = Subject.query.filter_by(name=subject_data['name']).first()
            if not existing_subject:
                subject = Subject(
                    name=subject_data['name'],
                    code=subject_data['code'],
                    description=subject_data['description']
                )
                db.session.add(subject)
        
        # Add a test student to verify the new schema works
        test_student = Student(
            student_id='TEST-001',
            full_name='John Doe',
            name_with_initials='J. D.',
            email='john.doe@example.com',
            phone='123-456-7890',
            date_of_birth=datetime(2010, 5, 15).date(),
            grade='5',
            class_name='A',
            address='123 Test Street, Test City',
            emergency_contact='Jane Doe',
            emergency_phone='098-765-4321'
        )
        db.session.add(test_student)
        
        db.session.commit()
        print("Database initialized successfully!")
        print("Added test student: John Doe (TEST-001)")

if __name__ == "__main__":
    print("Database Initialization Script")
    print("=" * 40)
    
    init_database()
    print("\nDatabase is ready!")
