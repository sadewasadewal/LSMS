#!/usr/bin/env python3
"""
Create Test Data for Grade 10 Class B
Adds 15 students with random marks for all 9 subjects
"""

from app import app, db, Student, Subject, StudentSubject, ExtraCurricularActivity
from datetime import date, datetime
import random

def create_test_students():
    """Create 15 test students for Grade 10 Class B"""
    with app.app_context():
        print("🎓 Creating Test Students for Grade 10 Class B")
        print("=" * 60)
        
        # Get all subjects
        subjects = Subject.query.filter_by(is_active=True).all()
        if not subjects:
            print("❌ No subjects found. Please create subjects first.")
            return False
        
        print(f"📚 Found {len(subjects)} subjects: {[s.name for s in subjects]}")
        
        # Create 15 test students
        test_students = [
            {"first_name": "Alex", "last_name": "Johnson", "student_id": "G10B001"},
            {"first_name": "Sarah", "last_name": "Williams", "student_id": "G10B002"},
            {"first_name": "Michael", "last_name": "Brown", "student_id": "G10B003"},
            {"first_name": "Emily", "last_name": "Davis", "student_id": "G10B004"},
            {"first_name": "James", "last_name": "Miller", "student_id": "G10B005"},
            {"first_name": "Jessica", "last_name": "Wilson", "student_id": "G10B006"},
            {"first_name": "David", "last_name": "Moore", "student_id": "G10B007"},
            {"first_name": "Ashley", "last_name": "Taylor", "student_id": "G10B008"},
            {"first_name": "Christopher", "last_name": "Anderson", "student_id": "G10B009"},
            {"first_name": "Amanda", "last_name": "Thomas", "student_id": "G10B010"},
            {"first_name": "Matthew", "last_name": "Jackson", "student_id": "G10B011"},
            {"first_name": "Jennifer", "last_name": "White", "student_id": "G10B012"},
            {"first_name": "Daniel", "last_name": "Harris", "student_id": "G10B013"},
            {"first_name": "Lisa", "last_name": "Martin", "student_id": "G10B014"},
            {"first_name": "Robert", "last_name": "Garcia", "student_id": "G10B015"}
        ]
        
        created_students = []
        
        for i, student_data in enumerate(test_students, 1):
            # Check if student already exists
            existing_student = Student.query.filter_by(student_id=student_data["student_id"]).first()
            if existing_student:
                print(f"   ⚠️  Student {student_data['student_id']} already exists, skipping...")
                created_students.append(existing_student)
                continue
            
            # Create new student
            student = Student(
                student_id=student_data["student_id"],
                surname=student_data["last_name"],
                first_name=student_data["first_name"],
                last_name=student_data["last_name"],
                email=f"{student_data['first_name'].lower()}.{student_data['last_name'].lower()}@school.edu",
                phone=f"555-{1000 + i:04d}",
                date_of_birth=date(2008, random.randint(1, 12), random.randint(1, 28)),
                address=f"{random.randint(100, 999)} Test Street, Test City",
                emergency_contact=f"Parent of {student_data['first_name']}",
                emergency_phone=f"555-{2000 + i:04d}",
                grade="10",
                class_name="B",
                enrollment_date=datetime(2024, 1, 1),
                is_active=True
            )
            
            db.session.add(student)
            created_students.append(student)
            print(f"   ✅ Created student {i}/15: {student_data['first_name']} {student_data['last_name']} ({student_data['student_id']})")
        
        db.session.commit()
        print(f"\n🎉 Successfully created {len(created_students)} students for Grade 10 Class B")
        
        return created_students

def add_random_marks():
    """Add random marks for all subjects to all students"""
    with app.app_context():
        print("\n📊 Adding Random Marks for All Subjects")
        print("=" * 50)
        
        # Get all students and subjects
        students = Student.query.filter_by(grade='10', class_name='B').all()
        subjects = Subject.query.filter_by(is_active=True).all()
        terms = ['Term 1', 'Term 2', 'Term 3']
        years = [2024, 2025]
        
        total_marks_added = 0
        
        for student in students:
            print(f"\n👤 Adding marks for {student.first_name} {student.last_name} ({student.student_id})")
            
            for subject in subjects:
                # Check if marks already exist for this student and subject
                existing_marks = StudentSubject.query.filter_by(
                    student_id=student.id, 
                    subject_id=subject.id
                ).first()
                
                if existing_marks:
                    print(f"   ⚠️  Marks already exist for {subject.name}, skipping...")
                    continue
                
                # Add marks for each term and year
                for year in years:
                    for term in terms:
                        # Generate random marks (60-100 range for realistic grades)
                        marks = random.randint(60, 100)
                        
                        # Determine grade based on marks
                        if marks >= 95:
                            grade = 'A+'
                        elif marks >= 90:
                            grade = 'A'
                        elif marks >= 85:
                            grade = 'B+'
                        elif marks >= 80:
                            grade = 'B'
                        elif marks >= 75:
                            grade = 'C+'
                        elif marks >= 70:
                            grade = 'C'
                        elif marks >= 65:
                            grade = 'D+'
                        elif marks >= 60:
                            grade = 'D'
                        else:
                            grade = 'F'
                        
                        # Create marks record
                        mark_record = StudentSubject(
                            student_id=student.id,
                            subject_id=subject.id,
                            year=year,
                            term=term,
                            marks=float(marks),
                            grade=grade
                        )
                        
                        db.session.add(mark_record)
                        total_marks_added += 1
                
                print(f"   ✅ Added marks for {subject.name}")
            
            db.session.commit()
        
        print(f"\n🎉 Successfully added {total_marks_added} mark records")
        return total_marks_added

def add_sample_activities():
    """Add sample extra curricular activities for some students"""
    with app.app_context():
        print("\n🏆 Adding Sample Extra Curricular Activities")
        print("=" * 50)
        
        # Get all students
        students = Student.query.filter_by(grade='10', class_name='B').all()
        
        activity_types = ['Sports', 'Arts', 'Academic', 'Leadership', 'Community Service']
        sports_activities = ['Basketball', 'Football', 'Cricket', 'Tennis', 'Swimming']
        arts_activities = ['Drama Club', 'Music Band', 'Art Society', 'Dance Team', 'Photography']
        academic_activities = ['Science Club', 'Math Olympiad', 'Debate Team', 'Quiz Club', 'Robotics']
        leadership_activities = ['Student Council', 'Prefect', 'Class Monitor', 'Event Organizer', 'Mentor']
        community_activities = ['Volunteer Work', 'Charity Drive', 'Environmental Club', 'Social Service', 'Fundraising']
        
        all_activities = {
            'Sports': sports_activities,
            'Arts': arts_activities,
            'Academic': academic_activities,
            'Leadership': leadership_activities,
            'Community Service': community_activities
        }
        
        activities_added = 0
        
        # Add 1-3 activities per student
        for student in students:
            num_activities = random.randint(1, 3)
            selected_types = random.sample(activity_types, num_activities)
            
            for activity_type in selected_types:
                activity_name = random.choice(all_activities[activity_type])
                
                # Random date in 2024
                start_date = date(2024, random.randint(1, 12), random.randint(1, 28))
                end_date = date(2024, random.randint(start_date.month, 12), random.randint(1, 28))
                
                activity = ExtraCurricularActivity(
                    student_id=student.id,
                    activity_name=activity_name,
                    activity_type=activity_type,
                    description=f"Active member of {activity_name}",
                    start_date=start_date,
                    end_date=end_date,
                    position=random.choice(['Member', 'Captain', 'Leader', 'Coordinator', 'Assistant']),
                    achievements=random.choice([
                        'Won inter-school competition',
                        'Received recognition for outstanding performance',
                        'Led successful project',
                        'Contributed significantly to team success',
                        'Demonstrated excellent leadership skills'
                    ]),
                    is_active=True
                )
                
                db.session.add(activity)
                activities_added += 1
                print(f"   ✅ Added {activity_name} ({activity_type}) for {student.first_name}")
        
        db.session.commit()
        print(f"\n🎉 Successfully added {activities_added} extra curricular activities")
        return activities_added

def test_system():
    """Test the system with the new data"""
    with app.app_context():
        print("\n🧪 Testing System with New Data")
        print("=" * 50)
        
        # Count students
        total_students = Student.query.count()
        grade_10_students = Student.query.filter_by(grade='10', class_name='B').count()
        print(f"📊 Total students: {total_students}")
        print(f"📊 Grade 10 Class B students: {grade_10_students}")
        
        # Count marks
        total_marks = StudentSubject.query.count()
        print(f"📊 Total marks records: {total_marks}")
        
        # Count activities
        total_activities = ExtraCurricularActivity.query.count()
        print(f"📊 Total activities: {total_activities}")
        
        # Test position calculation
        print("\n🏆 Testing Position Calculation")
        students = Student.query.filter_by(grade='10', class_name='B').all()
        
        if students:
            student = students[0]
            print(f"👤 Testing with: {student.first_name} {student.last_name}")
            
            # Get student marks
            student_marks = StudentSubject.query.filter_by(student_id=student.id).all()
            if student_marks:
                total_marks = sum(mark.marks for mark in student_marks)
                student_avg = total_marks / len(student_marks)
                print(f"   📈 Student average: {student_avg:.1f}%")
                
                # Check for activities
                student_activities = ExtraCurricularActivity.query.filter_by(student_id=student.id).all()
                bonus = 20 if student_activities else 0
                final_avg = student_avg + bonus
                print(f"   🎯 With bonus: {final_avg:.1f}%")
                print(f"   🏆 Activities: {len(student_activities)}")
        
        print("\n✅ System test completed successfully!")
        return True

def main():
    """Main function to create all test data"""
    print("🚀 Creating Test Data for Grade 10 Class B")
    print("=" * 60)
    
    try:
        # Create students
        students = create_test_students()
        if not students:
            return False
        
        # Add marks
        marks_added = add_random_marks()
        
        # Add activities
        activities_added = add_sample_activities()
        
        # Test system
        test_system()
        
        print("\n🎉 ALL TEST DATA CREATED SUCCESSFULLY!")
        print("=" * 60)
        print(f"👥 Students created: {len(students)}")
        print(f"📊 Marks added: {marks_added}")
        print(f"🏆 Activities added: {activities_added}")
        print("\n🌐 Access the system at: http://localhost:5000")
        print("🔑 Login: admin / admin123")
        print("📋 Go to Students → View → Report to see the enhanced reports!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error creating test data: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    main()
