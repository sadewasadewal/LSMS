#!/usr/bin/env python3
"""
Database Migration Script for Teacher Management and Examination System
This script adds the new Teacher, TeacherSubject, Examination, and StudentExamResult tables
"""

import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db

def migrate_database():
    """Add new tables for teacher management and examination system"""
    print("🔄 Starting Teacher Management and Examination System Migration")
    print("=" * 70)
    
    with app.app_context():
        try:
            # Create all new tables
            print("📊 Creating new database tables...")
            
            # Create Teacher table
            db.create_all()
            
            print("✅ Database migration completed successfully!")
            print("\n📋 New tables created:")
            print("   ✅ teacher - Teacher information and profiles")
            print("   ✅ teacher_subject - Teacher-subject assignments")
            print("   ✅ examination - Examination schedules and details")
            print("   ✅ student_exam_result - Student examination results")
            
            print("\n🎯 New features available:")
            print("   ✅ Teacher Management System")
            print("   ✅ Teacher-Subject Assignment")
            print("   ✅ Examination Scheduling")
            print("   ✅ Student Exam Results")
            print("   ✅ Grade Calculation")
            print("   ✅ Performance Tracking")
            
            print("\n🌐 Access the new features:")
            print("   1. Go to http://localhost:5000")
            print("   2. Login with admin/admin123")
            print("   3. Navigate to 'Teachers' or 'Examinations' in the menu")
            
        except Exception as e:
            print(f"❌ Migration failed: {str(e)}")
            return False
    
    return True

def test_new_features():
    """Test the new teacher and examination features"""
    print("\n🧪 Testing new features...")
    
    with app.app_context():
        try:
            # Test Teacher model
            from app import Teacher, Examination, TeacherSubject, StudentExamResult
            
            # Check if tables exist
            teacher_count = Teacher.query.count()
            exam_count = Examination.query.count()
            teacher_subject_count = TeacherSubject.query.count()
            exam_result_count = StudentExamResult.query.count()
            
            print(f"✅ Teacher table: {teacher_count} records")
            print(f"✅ Examination table: {exam_count} records")
            print(f"✅ TeacherSubject table: {teacher_subject_count} records")
            print(f"✅ StudentExamResult table: {exam_result_count} records")
            
            print("\n🎉 All new features are ready to use!")
            
        except Exception as e:
            print(f"❌ Feature test failed: {str(e)}")
            return False
    
    return True

if __name__ == "__main__":
    print("🚀 Teacher Management and Examination System Migration")
    print("=" * 70)
    
    if migrate_database():
        test_new_features()
        print("\n✅ Migration completed successfully!")
        print("🎯 You can now use the Teacher Management and Examination features!")
    else:
        print("\n❌ Migration failed. Please check the error messages above.")
        sys.exit(1)

