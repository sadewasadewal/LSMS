#!/usr/bin/env python3
"""
SQL Query Tool for School Management System
This script allows you to run direct SQL queries on the database.
"""

import sys
import os
import sqlite3
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db

class SQLQueryTool:
    def __init__(self):
        self.app = app
        self.db_path = 'school_management.db'
        
    def connect_db(self):
        """Connect to the SQLite database"""
        return sqlite3.connect(self.db_path)
    
    def show_tables(self):
        """Show all tables in the database"""
        conn = self.connect_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print("\n📋 DATABASE TABLES")
        print("-" * 30)
        for table in tables:
            print(f"• {table[0]}")
        
        conn.close()
    
    def describe_table(self, table_name):
        """Show table structure"""
        conn = self.connect_db()
        cursor = conn.cursor()
        
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        
        print(f"\n📊 TABLE STRUCTURE: {table_name.upper()}")
        print("-" * 50)
        print(f"{'Column':<20} {'Type':<15} {'Null':<8} {'Key':<8} {'Default'}")
        print("-" * 50)
        
        for col in columns:
            cid, name, data_type, not_null, default_val, pk = col
            null_ok = "NO" if not_null else "YES"
            key = "PRI" if pk else ""
            default = str(default_val) if default_val else ""
            print(f"{name:<20} {data_type:<15} {null_ok:<8} {key:<8} {default}")
        
        conn.close()
    
    def execute_query(self, query):
        """Execute a SQL query and display results"""
        conn = self.connect_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute(query)
            
            # Get column names
            columns = [description[0] for description in cursor.description]
            
            # Fetch all results
            results = cursor.fetchall()
            
            if not results:
                print("No results found.")
                return
            
            # Display results in a formatted table
            print(f"\n📊 QUERY RESULTS ({len(results)} rows)")
            print("-" * 80)
            
            # Print column headers
            header = " | ".join(f"{col:<15}" for col in columns)
            print(header)
            print("-" * len(header))
            
            # Print data rows
            for row in results:
                row_str = " | ".join(f"{str(val):<15}" for val in row)
                print(row_str)
                
        except sqlite3.Error as e:
            print(f"❌ SQL Error: {e}")
        except Exception as e:
            print(f"❌ Error: {e}")
        finally:
            conn.close()
    
    def show_sample_queries(self):
        """Show some useful sample queries"""
        print("\n💡 USEFUL SAMPLE QUERIES")
        print("=" * 50)
        
        queries = {
            "1. All Students": "SELECT id, student_id, first_name, last_name, grade, class_name FROM student WHERE is_active = 1;",
            "2. All Subjects": "SELECT id, code, name, description FROM subject WHERE is_active = 1;",
            "3. All Marks": "SELECT ss.id, s.first_name, s.last_name, sub.name, ss.year, ss.semester, ss.marks, ss.grade FROM student_subject ss JOIN student s ON ss.student_id = s.id JOIN subject sub ON ss.subject_id = sub.id;",
            "4. Students by Grade": "SELECT grade, COUNT(*) as count FROM student WHERE is_active = 1 GROUP BY grade;",
            "5. Average Marks by Subject": "SELECT sub.name, AVG(ss.marks) as avg_marks FROM student_subject ss JOIN subject sub ON ss.subject_id = sub.id GROUP BY sub.name;",
            "6. Top Performing Students": "SELECT s.first_name, s.last_name, AVG(ss.marks) as avg_marks FROM student s JOIN student_subject ss ON s.id = ss.student_id GROUP BY s.id ORDER BY avg_marks DESC LIMIT 10;",
            "7. Students with No Marks": "SELECT s.id, s.student_id, s.first_name, s.last_name FROM student s LEFT JOIN student_subject ss ON s.id = ss.student_id WHERE ss.student_id IS NULL AND s.is_active = 1;",
            "8. Marks by Year": "SELECT year, COUNT(*) as count, AVG(marks) as avg_marks FROM student_subject GROUP BY year;",
            "9. Subject Enrollment": "SELECT sub.name, COUNT(DISTINCT ss.student_id) as enrolled_students FROM subject sub LEFT JOIN student_subject ss ON sub.id = ss.subject_id WHERE sub.is_active = 1 GROUP BY sub.id;",
            "10. Recent Enrollments": "SELECT student_id, first_name, last_name, enrollment_date FROM student WHERE is_active = 1 ORDER BY enrollment_date DESC LIMIT 10;"
        }
        
        for title, query in queries.items():
            print(f"\n{title}:")
            print(f"   {query}")
    
    def interactive_mode(self):
        """Interactive SQL query mode"""
        print("\n🔧 INTERACTIVE SQL MODE")
        print("=" * 40)
        print("Enter SQL queries directly. Type 'exit' to quit, 'help' for sample queries.")
        print("Type 'tables' to see all tables, 'describe <table>' for table structure.")
        
        while True:
            try:
                query = input("\nSQL> ").strip()
                
                if query.lower() == 'exit':
                    break
                elif query.lower() == 'help':
                    self.show_sample_queries()
                elif query.lower() == 'tables':
                    self.show_tables()
                elif query.lower().startswith('describe '):
                    table_name = query.split(' ', 1)[1]
                    self.describe_table(table_name)
                elif query:
                    self.execute_query(query)
                    
            except KeyboardInterrupt:
                print("\n👋 Exiting interactive mode...")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def run(self):
        """Main application"""
        print("\n" + "="*60)
        print("🎓 SCHOOL MANAGEMENT SYSTEM - SQL QUERY TOOL")
        print("="*60)
        
        while True:
            print("\nChoose an option:")
            print("1. Show all tables")
            print("2. Describe table structure")
            print("3. Execute custom query")
            print("4. Show sample queries")
            print("5. Interactive SQL mode")
            print("6. Quick database overview")
            print("0. Exit")
            
            choice = input("\nEnter your choice (0-6): ").strip()
            
            if choice == '0':
                print("👋 Goodbye!")
                break
            elif choice == '1':
                self.show_tables()
            elif choice == '2':
                table_name = input("Enter table name: ").strip()
                self.describe_table(table_name)
            elif choice == '3':
                query = input("Enter SQL query: ").strip()
                self.execute_query(query)
            elif choice == '4':
                self.show_sample_queries()
            elif choice == '5':
                self.interactive_mode()
            elif choice == '6':
                self.quick_overview()
            else:
                print("❌ Invalid choice. Please try again.")
    
    def quick_overview(self):
        """Show a quick overview of the database"""
        print("\n📊 DATABASE QUICK OVERVIEW")
        print("=" * 40)
        
        # Count records in each table
        queries = [
            ("Total Students", "SELECT COUNT(*) FROM student WHERE is_active = 1"),
            ("Total Subjects", "SELECT COUNT(*) FROM subject WHERE is_active = 1"),
            ("Total Marks Records", "SELECT COUNT(*) FROM student_subject"),
            ("Students by Grade", "SELECT grade, COUNT(*) FROM student WHERE is_active = 1 GROUP BY grade"),
            ("Average Marks", "SELECT AVG(marks) FROM student_subject"),
            ("Recent Enrollments (Last 7 days)", "SELECT COUNT(*) FROM student WHERE enrollment_date >= date('now', '-7 days') AND is_active = 1")
        ]
        
        for title, query in queries:
            try:
                conn = self.connect_db()
                cursor = conn.cursor()
                cursor.execute(query)
                result = cursor.fetchone()
                conn.close()
                
                if result and len(result) == 1:
                    print(f"{title}: {result[0]}")
                elif result and len(result) == 2:
                    print(f"{title}: {result[0]} ({result[1]})")
                else:
                    print(f"{title}: {result}")
            except Exception as e:
                print(f"{title}: Error - {e}")

if __name__ == "__main__":
    tool = SQLQueryTool()
    tool.run()

