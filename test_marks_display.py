#!/usr/bin/env python3
"""
Test Marks Display in Academic Performance Section
"""

import requests
import time
from bs4 import BeautifulSoup

def test_marks_display():
    """Test if marks are displaying in academic performance section"""
    print("🧪 Testing Marks Display in Academic Performance")
    print("=" * 60)
    
    try:
        session = requests.Session()
        
        # Step 1: Login
        print("1. 🔐 Testing Login")
        login_url = "http://localhost:5000/admin/login"
        login_data = {'username': 'admin', 'password': 'admin123'}
        
        login_response = session.post(login_url, data=login_data, allow_redirects=True)
        
        if login_response.status_code == 200:
            print("   ✅ Login successful")
        else:
            print(f"   ❌ Login failed: {login_response.status_code}")
            return False
        
        # Step 2: Access student report page
        print("\n2. 📊 Testing Student Report Page")
        report_url = "http://localhost:5000/students/1/report"
        report_response = session.get(report_url)
        
        if report_response.status_code == 200:
            print("   ✅ Student report page accessible")
        else:
            print(f"   ❌ Student report page error: {report_response.status_code}")
            return False
        
        # Step 3: Parse HTML and check for marks
        print("\n3. 🔍 Analyzing Academic Performance Section")
        soup = BeautifulSoup(report_response.text, 'html.parser')
        
        # Check if Academic Performance section exists
        academic_section = soup.find('h5', string=lambda text: text and 'Academic Performance' in text)
        if academic_section:
            print("   ✅ Academic Performance section found")
        else:
            print("   ❌ Academic Performance section not found")
            return False
        
        # Check for marks tables
        tables = soup.find_all('table')
        marks_tables = []
        
        for table in tables:
            headers = table.find_all('th')
            if any('Marks' in th.get_text() for th in headers):
                marks_tables.append(table)
        
        print(f"   📊 Found {len(marks_tables)} marks tables")
        
        if marks_tables:
            print("   ✅ Marks tables found")
            
            # Check for specific subjects and marks
            subjects_found = []
            marks_found = []
            
            for table in marks_tables:
                # Get the subject name (previous h6 element)
                subject_h6 = table.find_previous('h6')
                if subject_h6:
                    subject_name = subject_h6.get_text().strip()
                    subjects_found.append(subject_name)
                    
                    # Check for marks in this table
                    rows = table.find_all('tr')[1:]  # Skip header row
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 3:  # Year, Term, Marks, Grade, Date
                            year = cells[0].get_text().strip()
                            term = cells[1].get_text().strip()
                            marks = cells[2].get_text().strip()
                            grade = cells[3].get_text().strip()
                            
                            marks_found.append({
                                'subject': subject_name,
                                'year': year,
                                'term': term,
                                'marks': marks,
                                'grade': grade
                            })
            
            print(f"   📚 Subjects with marks: {subjects_found}")
            print(f"   📊 Total marks records: {len(marks_found)}")
            
            # Display found marks
            for mark in marks_found:
                print(f"      - {mark['subject']}: {mark['year']} {mark['term']} - {mark['marks']} ({mark['grade']})")
            
            if len(marks_found) > 0:
                print("   ✅ Marks are displaying correctly!")
                return True
            else:
                print("   ❌ No marks found in tables")
                return False
        else:
            print("   ❌ No marks tables found")
            return False
            
    except Exception as e:
        print(f"   ❌ Test failed with error: {str(e)}")
        return False

def test_database_data():
    """Test database data to ensure marks exist"""
    print("\n4. 🗄️ Testing Database Data")
    
    try:
        from app import app, db, Student, Subject, StudentSubject
        
        with app.app_context():
            # Get student
            student = Student.query.first()
            if not student:
                print("   ❌ No students found in database")
                return False
            
            print(f"   👤 Student: {student.first_name} {student.last_name}")
            
            # Get marks
            marks = StudentSubject.query.filter_by(student_id=student.id).all()
            print(f"   📊 Total marks in database: {len(marks)}")
            
            if marks:
                for mark in marks:
                    subject = Subject.query.get(mark.subject_id)
                    print(f"      - {subject.name}: {mark.year} {mark.term} - {mark.marks} ({mark.grade})")
                print("   ✅ Database has marks data")
                return True
            else:
                print("   ❌ No marks found in database")
                return False
                
    except Exception as e:
        print(f"   ❌ Database test failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Marks Display Test")
    print("=" * 60)
    
    # Test database first
    if test_database_data():
        # Test web interface
        if test_marks_display():
            print("\n🎉 SUCCESS! Marks are now displaying in Academic Performance section!")
            print("\n🌐 Access the application at: http://localhost:5000")
            print("🔑 Login: admin / admin123")
            print("📊 Go to Students → View → Report to see the marks")
        else:
            print("\n❌ Marks are still not displaying in the web interface")
    else:
        print("\n❌ Database test failed - no marks data available")
