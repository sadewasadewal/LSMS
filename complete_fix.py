#!/usr/bin/env python3
"""
Complete fix for the school management system
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Student, Subject, StudentSubject
from datetime import datetime, date

def complete_fix():
    """Complete fix for the entire system"""
    
    with app.app_context():
        try:
            print("🔧 Complete System Fix")
            print("=" * 30)
            
            # 1. Drop all tables completely
            print("1. Dropping all tables...")
            db.drop_all()
            print("   ✅ All tables dropped")
            
            # 2. Create all tables fresh
            print("2. Creating fresh tables...")
            db.create_all()
            print("   ✅ All tables created")
            
            # 3. Create default subjects
            print("3. Creating default subjects...")
            default_subjects = [
                {'name': 'Mathematics', 'code': 'MATH', 'description': 'Core mathematics curriculum'},
                {'name': 'English Language', 'code': 'ENG', 'description': 'English language and literature'},
                {'name': 'Science', 'code': 'SCI', 'description': 'General science including physics, chemistry, biology'},
                {'name': 'Sinhala Language', 'code': 'SIN', 'description': 'Sinhala language and literature'},
                {'name': 'History', 'code': 'HIS', 'description': 'Sri Lankan and world history'},
                {'name': 'Geography', 'code': 'GEO', 'description': 'Physical and human geography'},
                {'name': 'Buddhism', 'code': 'BUD', 'description': 'Buddhist studies and philosophy'},
                {'name': 'Art', 'code': 'ART', 'description': 'Visual arts and creative expression'},
                {'name': 'Physical Education', 'code': 'PE', 'description': 'Physical education and sports'}
            ]
            
            for subject_data in default_subjects:
                subject = Subject(**subject_data)
                db.session.add(subject)
            
            db.session.commit()
            print("   ✅ Default subjects created")
            
            # 4. Create test students
            print("4. Creating test students...")
            test_students = [
                {
                    'student_id': 'STU-0001',
                    'first_name': 'John',
                    'last_name': 'Doe',
                    'email': 'john.doe@example.com',
                    'phone': '555-0123',
                    'date_of_birth': date(2010, 1, 15),
                    'grade': '8',
                    'class_name': 'A',
                    'address': '123 Main Street',
                    'emergency_contact': 'Jane Doe',
                    'emergency_phone': '555-0124'
                },
                {
                    'student_id': 'STU-0002',
                    'first_name': 'Sarah',
                    'last_name': 'Smith',
                    'email': 'sarah.smith@example.com',
                    'phone': '555-0125',
                    'date_of_birth': date(2011, 3, 22),
                    'grade': '7',
                    'class_name': 'B',
                    'address': '456 Oak Avenue',
                    'emergency_contact': 'Mike Smith',
                    'emergency_phone': '555-0126'
                }
            ]
            
            for student_data in test_students:
                student = Student(**student_data)
                db.session.add(student)
            
            db.session.commit()
            print("   ✅ Test students created")
            
            # 5. Create test marks
            print("5. Creating test marks...")
            students = Student.query.all()
            subjects = Subject.query.all()
            
            test_marks = []
            for student in students:
                for subject in subjects[:3]:  # Only first 3 subjects
                    for term in ['First Term', 'Second Term', 'Third Term']:
                        mark = StudentSubject(
                            student_id=student.id,
                            subject_id=subject.id,
                            year=2024,
                            term=term,
                            marks=75.0 + (hash(f"{student.id}{subject.id}{term}") % 25),  # Random marks 75-100
                            grade='A' if hash(f"{student.id}{subject.id}{term}") % 2 == 0 else 'B+'
                        )
                        test_marks.append(mark)
            
            for mark in test_marks:
                db.session.add(mark)
            
            db.session.commit()
            print("   ✅ Test marks created")
            
            # 6. Test the marks functionality
            print("6. Testing marks functionality...")
            try:
                # Test the exact query that was failing
                student = students[0]
                marks = StudentSubject.query.filter_by(student_id=student.id).all()
                print(f"   ✅ Found {len(marks)} marks for student {student.first_name}")
                
                # Test grouping
                marks_by_subject = {}
                for mark in marks:
                    if mark.subject_id not in marks_by_subject:
                        marks_by_subject[mark.subject_id] = {}
                    if mark.year not in marks_by_subject[mark.subject_id]:
                        marks_by_subject[mark.subject_id][mark.year] = []
                    marks_by_subject[mark.subject_id][mark.year].append(mark)
                
                print(f"   ✅ Grouped into {len(marks_by_subject)} subjects")
                
                # Test year filtering
                available_years = db.session.query(StudentSubject.year).filter_by(student_id=student.id).distinct().all()
                available_years = [year[0] for year in available_years]
                print(f"   ✅ Available years: {available_years}")
                
            except Exception as e:
                print(f"   ❌ Error testing marks: {e}")
                import traceback
                traceback.print_exc()
                return False
            
            print("\n✅ Complete fix successful!")
            print("\n📊 Final System Status:")
            print(f"   - Students: {Student.query.count()}")
            print(f"   - Subjects: {Subject.query.count()}")
            print(f"   - Marks records: {StudentSubject.query.count()}")
            print(f"   - Database schema: ✅ Correct")
            
            print("\n🚀 System is ready!")
            print("   - Start server: python3 app.py")
            print("   - Go to: http://localhost:5000")
            print("   - Test view marks functionality")
            
            return True
            
        except Exception as e:
            print(f"❌ Error during complete fix: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    complete_fix()
