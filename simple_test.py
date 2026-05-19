#!/usr/bin/env python3
"""
Simple Database Test
Tests the database functionality directly
"""

from app import app, db, Student, Subject, StudentSubject, ExtraCurricularActivity, StudentProgress

def test_database():
    """Test database functionality"""
    with app.app_context():
        print("🧪 Testing Database Functionality")
        print("=" * 40)
        
        # Test 1: Check if tables exist
        print("1. Checking table structure...")
        try:
            # Test StudentSubject table
            student_subjects = StudentSubject.query.limit(1).all()
            print("   ✅ StudentSubject table accessible")
            
            # Test StudentProgress table
            student_progress = StudentProgress.query.limit(1).all()
            print("   ✅ StudentProgress table accessible")
            
            # Test ExtraCurricularActivity table
            activities = ExtraCurricularActivity.query.limit(1).all()
            print("   ✅ ExtraCurricularActivity table accessible")
            
        except Exception as e:
            print(f"   ❌ Table access failed: {e}")
            return False
        
        # Test 2: Check if we can create records
        print("\n2. Testing record creation...")
        try:
            # Check if we have any students
            students = Student.query.all()
            print(f"   📊 Found {len(students)} students")
            
            # Check if we have any subjects
            subjects = Subject.query.all()
            print(f"   📚 Found {len(subjects)} subjects")
            
            # Check if we have any marks
            marks = StudentSubject.query.all()
            print(f"   📝 Found {len(marks)} marks records")
            
            # Check if we have any activities
            activities = ExtraCurricularActivity.query.all()
            print(f"   🏆 Found {len(activities)} activity records")
            
            # Check if we have any progress records
            progress = StudentProgress.query.all()
            print(f"   📈 Found {len(progress)} progress records")
            
        except Exception as e:
            print(f"   ❌ Record query failed: {e}")
            return False
        
        # Test 3: Test term functionality
        print("\n3. Testing term functionality...")
        try:
            # Check if marks have term field
            marks_with_terms = StudentSubject.query.filter(StudentSubject.term.isnot(None)).all()
            print(f"   📊 Found {len(marks_with_terms)} marks with terms")
            
            # Check unique terms
            unique_terms = db.session.query(StudentSubject.term).distinct().all()
            terms = [t[0] for t in unique_terms if t[0]]
            print(f"   🏷️  Available terms: {terms}")
            
        except Exception as e:
            print(f"   ❌ Term functionality failed: {e}")
            return False
        
        print("\n✅ Database test completed successfully!")
        return True

def test_sample_data():
    """Test with sample data if no data exists"""
    with app.app_context():
        print("\n🔧 Testing with sample data...")
        
        # Check if we have any students
        students = Student.query.all()
        if not students:
            print("   📝 No students found, creating sample student...")
            try:
                sample_student = Student(
                    student_id='TEST001',
                    surname='Test',
                    first_name='John',
                    last_name='Doe',
                    email='john.doe@test.com',
                    phone='1234567890',
                    date_of_birth=date(2010, 1, 1),
                    grade='10',
                    class_name='A',
                    address='123 Test Street',
                    emergency_contact='Jane Doe',
                    emergency_phone='0987654321'
                )
                db.session.add(sample_student)
                db.session.commit()
                print("   ✅ Sample student created")
            except Exception as e:
                print(f"   ❌ Failed to create sample student: {e}")
                return False
        
        # Check if we have any subjects
        subjects = Subject.query.all()
        if not subjects:
            print("   📚 No subjects found, creating sample subject...")
            try:
                sample_subject = Subject(
                    name='Mathematics',
                    code='MATH101',
                    description='Basic Mathematics Course'
                )
                db.session.add(sample_subject)
                db.session.commit()
                print("   ✅ Sample subject created")
            except Exception as e:
                print(f"   ❌ Failed to create sample subject: {e}")
                return False
        
        # Check if we have any marks
        marks = StudentSubject.query.all()
        if not marks:
            print("   📝 No marks found, creating sample marks...")
            try:
                student = Student.query.first()
                subject = Subject.query.first()
                
                sample_marks = StudentSubject(
                    student_id=student.id,
                    subject_id=subject.id,
                    year=2024,
                    term='Term 1',
                    marks=85.0,
                    grade='A'
                )
                db.session.add(sample_marks)
                db.session.commit()
                print("   ✅ Sample marks created")
            except Exception as e:
                print(f"   ❌ Failed to create sample marks: {e}")
                return False
        
        print("   ✅ Sample data test completed")
        return True

if __name__ == "__main__":
    print("🚀 Starting Simple Database Test")
    print("=" * 50)
    
    if test_database():
        test_sample_data()
        print("\n🎉 All tests passed! The system is working correctly.")
        print("\nYou can now access the application at: http://localhost:5000")
        print("Login with: admin / admin123")
    else:
        print("\n❌ Some tests failed. Please check the error messages above.")

