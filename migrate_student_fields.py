#!/usr/bin/env python3
"""
Migration script to update student fields from surname/first_name/last_name to full_name/name_with_initials
"""

import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Student

def migrate_student_fields():
    """Migrate student fields from old structure to new structure"""
    
    with app.app_context():
        print("Starting student field migration...")
        
        # Get all students
        students = Student.query.all()
        print(f"Found {len(students)} students to migrate")
        
        migrated_count = 0
        
        for student in students:
            try:
                # Create full_name from first_name and last_name
                if hasattr(student, 'first_name') and hasattr(student, 'last_name'):
                    first_name = getattr(student, 'first_name', '') or ''
                    last_name = getattr(student, 'last_name', '') or ''
                    surname = getattr(student, 'surname', '') or ''
                    
                    # Combine names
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
                    
                    # Update the student record
                    student.full_name = full_name
                    student.name_with_initials = name_with_initials
                    
                    migrated_count += 1
                    print(f"Migrated student {student.student_id}: {full_name}")
                
            except Exception as e:
                print(f"Error migrating student {student.id}: {e}")
                continue
        
        # Commit all changes
        try:
            db.session.commit()
            print(f"Successfully migrated {migrated_count} students")
        except Exception as e:
            db.session.rollback()
            print(f"Error committing changes: {e}")
            return False
        
        return True

def cleanup_old_fields():
    """Remove old fields from the database (optional - be careful!)"""
    print("\nWARNING: This will permanently remove old name fields from the database!")
    print("Make sure you have a backup before proceeding.")
    
    response = input("Do you want to remove old fields? (yes/no): ").lower().strip()
    
    if response == 'yes':
        with app.app_context():
            try:
                # Note: In a real migration, you would use ALTER TABLE statements
                # For SQLite, we can't easily drop columns, so we'll just leave them
                print("Old fields will remain in the database for safety.")
                print("You can manually remove them later if needed.")
                return True
            except Exception as e:
                print(f"Error during cleanup: {e}")
                return False
    else:
        print("Skipping cleanup of old fields.")
        return True

if __name__ == "__main__":
    print("Student Field Migration Script")
    print("=" * 40)
    
    # Check if database exists
    if not os.path.exists('instance/school_management.db'):
        print("Database not found! Please run the application first to create the database.")
        sys.exit(1)
    
    # Run migration
    if migrate_student_fields():
        print("\nMigration completed successfully!")
        
        # Ask about cleanup
        cleanup_old_fields()
        
        print("\nNext steps:")
        print("1. Test the application to ensure everything works correctly")
        print("2. If everything is working, you can manually remove old fields from the database")
        print("3. Update any remaining references to old field names in your code")
    else:
        print("\nMigration failed! Please check the errors above.")
        sys.exit(1)
