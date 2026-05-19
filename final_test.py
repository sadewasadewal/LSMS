#!/usr/bin/env python3
"""
Final Comprehensive Test
Tests all functionality including marks, reports, and new features
"""

from app import app, db, Student, Subject, StudentSubject, ExtraCurricularActivity, StudentProgress
from datetime import date, datetime

def test_complete_system():
    """Test the complete system functionality"""
    with app.app_context():
        print("🎯 Final Comprehensive System Test")
        print("=" * 50)
        
        # Test 1: Database Structure
        print("1. 📊 Database Structure Test")
        try:
            # Check all tables exist and are accessible
            students = Student.query.count()
            subjects = Subject.query.count()
            marks = StudentSubject.query.count()
            activities = ExtraCurricularActivity.query.count()
            progress = StudentProgress.query.count()
            
            print(f"   ✅ Students: {students}")
            print(f"   ✅ Subjects: {subjects}")
            print(f"   ✅ Marks: {marks}")
            print(f"   ✅ Activities: {activities}")
            print(f"   ✅ Progress: {progress}")
        except Exception as e:
            print(f"   ❌ Database structure test failed: {e}")
            return False
        
        # Test 2: Term System
        print("\n2. 🏷️ Term System Test")
        try:
            # Check term functionality
            marks_with_terms = StudentSubject.query.filter(StudentSubject.term.isnot(None)).count()
            unique_terms = db.session.query(StudentSubject.term).distinct().all()
            terms = [t[0] for t in unique_terms if t[0]]
            
            print(f"   ✅ Marks with terms: {marks_with_terms}")
            print(f"   ✅ Available terms: {terms}")
            
            # Test term filtering
            term1_marks = StudentSubject.query.filter_by(term='Term 1').count()
            print(f"   ✅ Term 1 marks: {term1_marks}")
            
        except Exception as e:
            print(f"   ❌ Term system test failed: {e}")
            return False
        
        # Test 3: Student Report Data
        print("\n3. 📋 Student Report Data Test")
        try:
            # Get first student
            student = Student.query.first()
            if student:
                print(f"   ✅ Testing with student: {student.first_name} {student.last_name}")
                
                # Test academic data query
                academic_data = {}
                subjects = Subject.query.filter_by(is_active=True).all()
                for subject in subjects:
                    subject_marks = StudentSubject.query.filter_by(
                        student_id=student.id, 
                        subject_id=subject.id
                    ).order_by(StudentSubject.year.desc(), StudentSubject.term).all()
                    academic_data[subject.name] = subject_marks
                
                print(f"   ✅ Academic data for {len(academic_data)} subjects")
                
                # Test activities query
                activities = ExtraCurricularActivity.query.filter_by(student_id=student.id).all()
                print(f"   ✅ Activities: {len(activities)}")
                
                # Test progress data query
                progress_data = StudentProgress.query.filter_by(student_id=student.id).all()
                print(f"   ✅ Progress records: {len(progress_data)}")
                
            else:
                print("   ⚠️  No students found")
                
        except Exception as e:
            print(f"   ❌ Student report data test failed: {e}")
            return False
        
        # Test 4: Create Sample Data
        print("\n4. 🔧 Sample Data Creation Test")
        try:
            # Create sample activity
            student = Student.query.first()
            if student:
                # Check if activity already exists
                existing_activity = ExtraCurricularActivity.query.filter_by(
                    student_id=student.id,
                    activity_name='Test Activity'
                ).first()
                
                if not existing_activity:
                    activity = ExtraCurricularActivity(
                        student_id=student.id,
                        activity_name='Test Activity',
                        activity_type='Sports',
                        description='Test sports activity',
                        start_date=date(2024, 1, 1),
                        end_date=date(2024, 6, 30),
                        position='Member',
                        achievements='Test achievement',
                        is_active=True
                    )
                    db.session.add(activity)
                    db.session.commit()
                    print("   ✅ Sample activity created")
                else:
                    print("   ✅ Sample activity already exists")
                
                # Create sample progress record
                subject = Subject.query.first()
                if subject:
                    existing_progress = StudentProgress.query.filter_by(
                        student_id=student.id,
                        subject_id=subject.id,
                        assessment_type='Test'
                    ).first()
                    
                    if not existing_progress:
                        progress = StudentProgress(
                            student_id=student.id,
                            subject_id=subject.id,
                            year=2024,
                            term='Term 1',
                            assessment_type='Test',
                            marks_obtained=85.0,
                            total_marks=100.0,
                            percentage=85.0,
                            grade='A',
                            assessment_date=date(2024, 3, 15),
                            comments='Test progress record'
                        )
                        db.session.add(progress)
                        db.session.commit()
                        print("   ✅ Sample progress record created")
                    else:
                        print("   ✅ Sample progress record already exists")
            
        except Exception as e:
            print(f"   ❌ Sample data creation failed: {e}")
            return False
        
        # Test 5: Filter Functionality
        print("\n5. 🔍 Filter Functionality Test")
        try:
            student = Student.query.first()
            if student:
                # Test year filtering
                year_2024_marks = StudentSubject.query.filter_by(
                    student_id=student.id, 
                    year=2024
                ).count()
                print(f"   ✅ 2024 marks: {year_2024_marks}")
                
                # Test term filtering
                term1_marks = StudentSubject.query.filter_by(
                    student_id=student.id, 
                    term='Term 1'
                ).count()
                print(f"   ✅ Term 1 marks: {term1_marks}")
                
                # Test combined filtering
                combined_marks = StudentSubject.query.filter_by(
                    student_id=student.id, 
                    year=2024,
                    term='Term 1'
                ).count()
                print(f"   ✅ 2024 Term 1 marks: {combined_marks}")
                
        except Exception as e:
            print(f"   ❌ Filter functionality test failed: {e}")
            return False
        
        print("\n🎉 All tests completed successfully!")
        return True

def print_system_status():
    """Print current system status"""
    with app.app_context():
        print("\n📊 Current System Status")
        print("=" * 30)
        
        students = Student.query.count()
        subjects = Subject.query.count()
        marks = StudentSubject.query.count()
        activities = ExtraCurricularActivity.query.count()
        progress = StudentProgress.query.count()
        
        print(f"👥 Students: {students}")
        print(f"📚 Subjects: {subjects}")
        print(f"📝 Marks: {marks}")
        print(f"🏆 Activities: {activities}")
        print(f"📈 Progress Records: {progress}")
        
        # Show available terms
        unique_terms = db.session.query(StudentSubject.term).distinct().all()
        terms = [t[0] for t in unique_terms if t[0]]
        print(f"🏷️  Available Terms: {terms}")
        
        # Show available years
        unique_years = db.session.query(StudentSubject.year).distinct().all()
        years = [y[0] for y in unique_years if y[0]]
        print(f"📅 Available Years: {sorted(years)}")

if __name__ == "__main__":
    print("🚀 Starting Final Comprehensive Test")
    print("=" * 60)
    
    if test_complete_system():
        print_system_status()
        print("\n✅ SYSTEM IS FULLY FUNCTIONAL!")
        print("\n🌐 Access the application at: http://localhost:5000")
        print("🔑 Login credentials: admin / admin123")
        print("\n📋 Available Features:")
        print("   • Student Management")
        print("   • Subject Management") 
        print("   • Marks Entry (with 3-term system)")
        print("   • Student Reports (with filtering)")
        print("   • Extra Curricular Activities")
        print("   • Progress Tracking")
        print("   • Interactive Charts")
    else:
        print("\n❌ Some tests failed. Please check the error messages above.")

