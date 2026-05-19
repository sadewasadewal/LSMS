#!/usr/bin/env python3
"""
Script to recreate the database with new schema and migrate existing data
"""

import os
import sys
import sqlite3
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Student, Subject

def migrate_data_from_backup():
    """Migrate data from backup database to new schema"""
    
    backup_path = 'instance/school_management_backup.db'
    if not os.path.exists(backup_path):
        print("No backup database found. Creating fresh database.")
        return True
    
    print("Migrating data from backup database...")
    
    try:
        # Connect to backup database
        backup_conn = sqlite3.connect(backup_path)
        backup_cursor = backup_conn.cursor()
        
        # Get all students from backup
        backup_cursor.execute("""
            SELECT id, student_id, surname, first_name, last_name, email, phone, 
                   date_of_birth, grade, class_name, address, emergency_contact, 
                   emergency_phone, enrollment_date, is_active
            FROM student
        """)
        
        students_data = backup_cursor.fetchall()
        print(f"Found {len(students_data)} students to migrate")
        
        # Create new students with updated schema
        with app.app_context():
            for student_data in students_data:
                (id, student_id, surname, first_name, last_name, email, phone,
                 date_of_birth, grade, class_name, address, emergency_contact,
                 emergency_phone, enrollment_date, is_active) = student_data
                
                # Create full_name from old fields
                if surname and first_name and last_name:
                    full_name = f"{surname} {first_name} {last_name}"
                    name_with_initials = f"{surname} {first_name[0]}.{last_name[0]}." if first_name and last_name else full_name
                elif first_name and last_name:
                    full_name = f"{first_name} {last_name}"
                    name_with_initials = f"{first_name[0]}.{last_name[0]}." if first_name and last_name else full_name
                elif surname:
                    full_name = surname
                    name_with_initials = surname
                else:
                    full_name = None
                    name_with_initials = None
                
                # Create new student record
                new_student = Student(
                    student_id=student_id,
                    full_name=full_name,
                    name_with_initials=name_with_initials,
                    email=email,
                    phone=phone,
                    date_of_birth=datetime.strptime(date_of_birth, '%Y-%m-%d').date() if date_of_birth else None,
                    grade=grade,
                    class_name=class_name,
                    address=address,
                    emergency_contact=emergency_contact,
                    emergency_phone=emergency_phone,
                    enrollment_date=datetime.strptime(enrollment_date, '%Y-%m-%d %H:%M:%S.%f') if enrollment_date else datetime.utcnow(),
                    is_active=bool(is_active)
                )
                
                db.session.add(new_student)
                print(f"Migrated student: {full_name}")
            
            # Commit all changes
            db.session.commit()
            print(f"Successfully migrated {len(students_data)} students")
        
        backup_conn.close()
        return True
        
    except Exception as e:
        print(f"Error during migration: {e}")
        return False

def initialize_database():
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
        
        db.session.commit()
        print("Database initialized successfully!")

if __name__ == "__main__":
    print("Database Recreation Script")
    print("=" * 40)
    
    # Initialize new database
    if initialize_database():
        print("\nDatabase created successfully!")
        
        # Migrate data from backup
        if migrate_data_from_backup():
            print("\nData migration completed successfully!")
            print("\nThe school management system is ready to run with the new schema.")
            print("Changes made:")
            print("- Removed kindergarten from grade options")
            print("- Replaced surname/first_name/last_name with full_name/name_with_initials")
            print("- Made all form fields optional (no longer compulsory)")
        else:
            print("\nData migration failed, but database is ready with new schema.")
    else:
        print("\nDatabase creation failed!")
        sys.exit(1)
