from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime, date
import os
from dotenv import load_dotenv
from functools import wraps

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Optional imports for cloud backup
try:
    from cloud_backup import GoogleDriveBackup, backup_database_to_drive, backup_student_data_to_drive
    CLOUD_BACKUP_AVAILABLE = True
except ImportError:
    CLOUD_BACKUP_AVAILABLE = False
    print("Warning: Google Drive backup not available. Install google-auth, google-auth-oauthlib, and google-api-python-client to enable.")

# Optional imports for backend API
try:
    from backend_api import api_bp
    app.register_blueprint(api_bp)
except ImportError:
    print("Warning: Backend API blueprint not available.")

# Database configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///school_management.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Marks editing passcode configuration
MARKS_EDIT_PASSCODE = os.environ.get('MARKS_EDIT_PASSCODE', 'admin555')

# Admin credentials configuration
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')

# Configuration file path for storing passwords
CONFIG_FILE = 'instance/config.txt'

# Initialize extensions
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Configuration management functions
def load_config():
    """Load configuration from file"""
    config = {}
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                for line in f:
                    if '=' in line and not line.startswith('#'):
                        key, value = line.strip().split('=', 1)
                        config[key] = value
        except Exception as e:
            print(f"Error loading config: {e}")
    return config

def save_config(config):
    """Save configuration to file"""
    try:
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            f.write("# School Management System Configuration\n")
            f.write("# This file contains sensitive information - keep it secure!\n\n")
            for key, value in config.items():
                f.write(f"{key}={value}\n")
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False

def get_current_admin_password():
    """Get current admin password from config file or environment"""
    config = load_config()
    return config.get('ADMIN_PASSWORD', ADMIN_PASSWORD)

def get_current_marks_passcode():
    """Get current marks passcode from config file or environment"""
    config = load_config()
    return config.get('MARKS_EDIT_PASSCODE', MARKS_EDIT_PASSCODE)

def get_current_admin_username():
    """Get current admin username from config file or environment"""
    config = load_config()
    return config.get('ADMIN_USERNAME', ADMIN_USERNAME)

# Passcode verification function
def verify_marks_passcode(passcode):
    """Verify the passcode for marks editing"""
    current_passcode = get_current_marks_passcode()
    return passcode == current_passcode

# Admin authentication functions
def verify_admin_credentials(username, password):
    """Verify admin login credentials - check against School model"""
    # First check if there's a school with this username
    school = School.query.filter_by(admin_username=username, is_active=True).first()
    if school and school.admin_password == password:
        return school
    # Fallback to config file for backward compatibility
    current_username = get_current_admin_username()
    current_password = get_current_admin_password()
    if username == current_username and password == current_password:
        return None  # Legacy admin
    return None

def admin_required(f):
    """Decorator to require admin login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash('Please login as admin to access this page.', 'error')
            return redirect(url_for('signin'))
        return f(*args, **kwargs)
    return decorated_function

def login_required(f):
    """Decorator to require any login (admin or marks passcode)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in') and not session.get('marks_authenticated'):
            flash('Please login to access this page.', 'error')
            return redirect(url_for('signin'))
        return f(*args, **kwargs)
    return decorated_function

# School Model
class School(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    school_name = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=True)
    country = db.Column(db.String(100), nullable=True, default='Sri Lanka')
    address = db.Column(db.Text, nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    principal_name = db.Column(db.String(100), nullable=True)
    motto = db.Column(db.String(200), nullable=True)
    established_year = db.Column(db.Integer, nullable=True)
    admin_username = db.Column(db.String(50), nullable=False, unique=True)
    admin_password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<School {self.school_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'school_name': self.school_name,
            'city': self.city,
            'state': self.state,
            'country': self.country,
            'address': self.address,
            'phone': self.phone,
            'email': self.email,
            'principal_name': self.principal_name,
            'motto': self.motto,
            'established_year': self.established_year,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active
        }

# Student Model
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=True)
    full_name = db.Column(db.String(100), nullable=True)
    name_with_initials = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(15), nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    grade = db.Column(db.String(10), nullable=True)
    class_name = db.Column(db.String(10), nullable=True)
    address = db.Column(db.Text, nullable=True)
    emergency_contact = db.Column(db.String(100), nullable=True)
    emergency_phone = db.Column(db.String(15), nullable=True)
    enrollment_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Student {self.full_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'full_name': self.full_name,
            'name_with_initials': self.name_with_initials,
            'email': self.email,
            'phone': self.phone,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'grade': self.grade,
            'class_name': self.class_name,
            'address': self.address,
            'emergency_contact': self.emergency_contact,
            'emergency_phone': self.emergency_phone,
            'enrollment_date': self.enrollment_date.isoformat() if self.enrollment_date else None,
            'is_active': self.is_active
        }

# Subject Model
class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    code = db.Column(db.String(10), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Subject {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'is_active': self.is_active
        }

# StudentSubject Model
class StudentSubject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    term = db.Column(db.String(20), nullable=True)  # Term 1, Term 2, Term 3
    marks = db.Column(db.Float, nullable=False)
    grade = db.Column(db.String(5), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('Student', backref=db.backref('student_subjects', lazy=True))
    subject = db.relationship('Subject', backref=db.backref('student_subjects', lazy=True))
    
    def __repr__(self):
        return f'<StudentSubject {self.student.full_name} {self.subject.name} {self.year}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'subject_id': self.subject_id,
            'year': self.year,
            'term': self.term,
            'marks': self.marks,
            'grade': self.grade,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Extra Curricular Activity Model
class ExtraCurricularActivity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    activity_name = db.Column(db.String(100), nullable=False)
    activity_type = db.Column(db.String(50), nullable=False)  # Sports, Arts, Academic, Leadership, etc.
    description = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)
    position = db.Column(db.String(100), nullable=True)  # Captain, Member, Leader, etc.
    achievements = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('Student', backref=db.backref('extra_curricular_activities', lazy=True))
    
    def __repr__(self):
        return f'<ExtraCurricularActivity {self.student.full_name or "N/A"} - {self.activity_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'activity_name': self.activity_name,
            'activity_type': self.activity_type,
            'description': self.description,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'position': self.position,
            'achievements': self.achievements,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Student Progress Model
class StudentProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    term = db.Column(db.String(20), nullable=True)
    assessment_type = db.Column(db.String(50), nullable=False)  # Quiz, Test, Assignment, Project, etc.
    marks_obtained = db.Column(db.Float, nullable=False)
    total_marks = db.Column(db.Float, nullable=False)
    percentage = db.Column(db.Float, nullable=False)
    grade = db.Column(db.String(5), nullable=True)
    assessment_date = db.Column(db.Date, nullable=False)
    comments = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('Student', backref=db.backref('student_progress', lazy=True))
    subject = db.relationship('Subject', backref=db.backref('student_progress', lazy=True))
    
    def __repr__(self):
        return f'<StudentProgress {self.student.full_name} {self.subject.name} {self.assessment_type}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'subject_id': self.subject_id,
            'year': self.year,
            'term': self.term,
            'assessment_type': self.assessment_type,
            'marks_obtained': self.marks_obtained,
            'total_marks': self.total_marks,
            'percentage': self.percentage,
            'grade': self.grade,
            'assessment_date': self.assessment_date.isoformat() if self.assessment_date else None,
            'comments': self.comments,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Event Model
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    event_date = db.Column(db.DateTime, nullable=False)
    event_type = db.Column(db.String(50), nullable=False)  # e.g., 'Meeting', 'Exam', 'Sports', 'Holiday'
    location = db.Column(db.String(200), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Event {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'event_date': self.event_date.isoformat() if self.event_date else None,
            'event_type': self.event_type,
            'location': self.location,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Teacher Model
class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.String(20), unique=True, nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(15), nullable=True)
    date_of_birth = db.Column(db.Date, nullable=False)
    qualification = db.Column(db.String(200), nullable=True)
    specialization = db.Column(db.String(100), nullable=True)  # Subject specialization
    experience_years = db.Column(db.Integer, nullable=True)
    address = db.Column(db.Text, nullable=True)
    emergency_contact = db.Column(db.String(100), nullable=True)
    emergency_phone = db.Column(db.String(15), nullable=True)
    hire_date = db.Column(db.DateTime, default=datetime.utcnow)
    salary = db.Column(db.Float, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Teacher {self.first_name} {self.last_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'teacher_id': self.teacher_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'qualification': self.qualification,
            'specialization': self.specialization,
            'experience_years': self.experience_years,
            'address': self.address,
            'emergency_contact': self.emergency_contact,
            'emergency_phone': self.emergency_phone,
            'hire_date': self.hire_date.isoformat() if self.hire_date else None,
            'salary': self.salary,
            'is_active': self.is_active
        }

# Teacher Subject Assignment Model
class TeacherSubject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    grade = db.Column(db.String(10), nullable=True)  # Specific grade if applicable
    class_name = db.Column(db.String(10), nullable=True)  # Specific class if applicable
    year = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    assigned_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    teacher = db.relationship('Teacher', backref=db.backref('teacher_subjects', lazy=True))
    subject = db.relationship('Subject', backref=db.backref('teacher_subjects', lazy=True))
    
    def __repr__(self):
        return f'<TeacherSubject {self.teacher.first_name} - {self.subject.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'teacher_id': self.teacher_id,
            'subject_id': self.subject_id,
            'grade': self.grade,
            'class_name': self.class_name,
            'year': self.year,
            'is_active': self.is_active,
            'assigned_date': self.assigned_date.isoformat() if self.assigned_date else None
        }

# Examination Model
class Examination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam_name = db.Column(db.String(200), nullable=False)
    exam_type = db.Column(db.String(50), nullable=False)  # Mid-term, Final, Quiz, Test, etc.
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    grade = db.Column(db.String(10), nullable=False)
    class_name = db.Column(db.String(10), nullable=True)
    year = db.Column(db.Integer, nullable=False)
    term = db.Column(db.String(20), nullable=True)  # Term 1, Term 2, Term 3
    exam_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=True)
    end_time = db.Column(db.Time, nullable=True)
    duration_minutes = db.Column(db.Integer, nullable=True)
    total_marks = db.Column(db.Float, nullable=False)
    pass_marks = db.Column(db.Float, nullable=False)
    venue = db.Column(db.String(200), nullable=True)
    instructions = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    subject = db.relationship('Subject', backref=db.backref('examinations', lazy=True))
    
    def __repr__(self):
        return f'<Examination {self.exam_name} - {self.subject.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'exam_name': self.exam_name,
            'exam_type': self.exam_type,
            'subject_id': self.subject_id,
            'grade': self.grade,
            'class_name': self.class_name,
            'year': self.year,
            'term': self.term,
            'exam_date': self.exam_date.isoformat() if self.exam_date else None,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration_minutes': self.duration_minutes,
            'total_marks': self.total_marks,
            'pass_marks': self.pass_marks,
            'venue': self.venue,
            'instructions': self.instructions,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Student Examination Result Model
class StudentExamResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    examination_id = db.Column(db.Integer, db.ForeignKey('examination.id'), nullable=False)
    marks_obtained = db.Column(db.Float, nullable=False)
    percentage = db.Column(db.Float, nullable=False)
    grade = db.Column(db.String(5), nullable=True)
    status = db.Column(db.String(20), nullable=False)  # Pass, Fail, Absent
    remarks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('Student', backref=db.backref('exam_results', lazy=True))
    examination = db.relationship('Examination', backref=db.backref('exam_results', lazy=True))
    
    def __repr__(self):
        return f'<StudentExamResult {self.student.full_name} - {self.examination.exam_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'examination_id': self.examination_id,
            'marks_obtained': self.marks_obtained,
            'percentage': self.percentage,
            'grade': self.grade,
            'status': self.status,
            'remarks': self.remarks,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Routes
@app.route('/')
def index():
    # Check if admin is logged in
    if session.get('admin_logged_in'):
        # Enhanced dashboard with statistics and analytics
        # Get basic statistics
        total_students = Student.query.filter_by(is_active=True).count()
        total_subjects = Subject.query.filter_by(is_active=True).count()
        total_marks = StudentSubject.query.count()
        total_activities = ExtraCurricularActivity.query.count()
        
        # Calculate average marks
        all_marks = StudentSubject.query.all()
        avg_marks = sum(mark.marks for mark in all_marks) / len(all_marks) if all_marks else 0
        
        # Get new students this month (simplified - just count recent students)
        from datetime import datetime, timedelta
        one_month_ago = datetime.now() - timedelta(days=30)
        new_students_this_month = Student.query.filter(
            Student.enrollment_date >= one_month_ago,
            Student.is_active == True
        ).count()
        
        # Get grade distribution
        grade_counts = db.session.query(Student.grade, db.func.count(Student.id)).filter_by(is_active=True).group_by(Student.grade).all()
        grade_labels = [f"Grade {grade}" for grade, count in grade_counts]
        grade_data = [count for grade, count in grade_counts]
        
        # Get top performing students
        top_students = []
        students_with_marks = db.session.query(Student).join(StudentSubject).filter(Student.is_active == True).distinct().all()
        
        for student in students_with_marks:
            student_marks = StudentSubject.query.filter_by(student_id=student.id).all()
            if student_marks:
                average = sum(mark.marks for mark in student_marks) / len(student_marks)
                top_students.append({
                    'name': student.full_name or student.name_with_initials or 'N/A',
                    'grade': student.grade or 'N/A',
                    'average': average
                })
        
        # Sort by average and take top 5
        top_students.sort(key=lambda x: x['average'], reverse=True)
        top_students = top_students[:5]
        
        # Recent activities (simulated)
        recent_activities = [
            {
                'title': 'New Student Added',
                'description': 'A new student was registered in the system',
                'time': '2 hours ago'
            },
            {
                'title': 'Marks Updated',
                'description': 'Academic records were updated for Grade 10',
                'time': '4 hours ago'
            },
            {
                'title': 'Activity Logged',
                'description': 'Extra curricular activity was recorded',
                'time': '1 day ago'
            },
            {
                'title': 'Report Generated',
                'description': 'Student report was generated and printed',
                'time': '2 days ago'
            }
        ]
        
        # Upcoming events (from database)
        upcoming_events = []
        events = Event.query.filter_by(is_active=True).filter(Event.event_date >= datetime.now()).order_by(Event.event_date.asc()).limit(3).all()
        for event in events:
            upcoming_events.append({
                'title': event.title,
                'date': event.event_date.strftime('%B %d, %Y at %I:%M %p')
            })
        
        stats = {
            'total_students': total_students,
            'total_subjects': total_subjects,
            'total_marks': total_marks,
            'total_activities': total_activities,
            'avg_marks': round(avg_marks, 1),
            'new_students_this_month': new_students_this_month
        }
        
        # Get school information if available
        school = None
        if session.get('school_id'):
            school = School.query.get(session.get('school_id'))
        elif session.get('school_name'):
            # Try to find by name for backward compatibility
            school = School.query.filter_by(school_name=session.get('school_name')).first()
        
        return render_template('index.html',
                             stats=stats,
                             grade_labels=grade_labels,
                             grade_data=grade_data,
                             top_students=top_students,
                             recent_activities=recent_activities,
                             upcoming_events=upcoming_events,
                             school=school)
    else:
        return redirect(url_for('signin'))

# Authentication Routes
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """School sign up page"""
    if request.method == 'POST':
        try:
            # Check if username already exists
            existing_school = School.query.filter_by(admin_username=request.form.get('admin_username', '').strip()).first()
            if existing_school:
                flash('Username already exists. Please choose a different username.', 'error')
                return render_template('signup.html')
            
            # Create new school
            school = School(
                school_name=request.form.get('school_name', '').strip(),
                city=request.form.get('city', '').strip(),
                state=request.form.get('state', '').strip() or None,
                country=request.form.get('country', '').strip() or 'Sri Lanka',
                address=request.form.get('address', '').strip() or None,
                phone=request.form.get('phone', '').strip() or None,
                email=request.form.get('email', '').strip() or None,
                principal_name=request.form.get('principal_name', '').strip() or None,
                motto=request.form.get('motto', '').strip() or None,
                established_year=int(request.form.get('established_year')) if request.form.get('established_year') else None,
                admin_username=request.form.get('admin_username', '').strip(),
                admin_password=request.form.get('admin_password', '')
            )
            
            db.session.add(school)
            db.session.commit()
            
            flash('School registered successfully! Please sign in.', 'success')
            return redirect(url_for('signin'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error registering school: {str(e)}', 'error')
    
    return render_template('signup.html')

@app.route('/signin', methods=['GET', 'POST'])
@app.route('/admin/login', methods=['GET', 'POST'])
def signin():
    """Sign in page"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        school = verify_admin_credentials(username, password)
        if school:
            session['admin_logged_in'] = True
            session['admin_username'] = username
            session['school_id'] = school.id
            session['school_name'] = school.school_name
            flash(f'Welcome back, {school.school_name}!', 'success')
            return redirect(url_for('index'))
        else:
            # Check legacy admin
            current_username = get_current_admin_username()
            current_password = get_current_admin_password()
            if username == current_username and password == current_password:
                session['admin_logged_in'] = True
                session['admin_username'] = username
                flash('Welcome back, Admin!', 'success')
                return redirect(url_for('index'))
            else:
                flash('Invalid username or password. Please try again.', 'error')
    
    return render_template('signin.html')

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    # Get some statistics for the dashboard
    total_students = Student.query.filter_by(is_active=True).count()
    total_subjects = Subject.query.filter_by(is_active=True).count()
    total_marks = StudentSubject.query.count()
    
    # Get recent students
    recent_students = Student.query.filter_by(is_active=True).order_by(Student.enrollment_date.desc()).limit(5).all()
    
    return render_template('admin_dashboard.html', 
                         total_students=total_students,
                         total_subjects=total_subjects,
                         total_marks=total_marks,
                         recent_students=recent_students)

@app.route('/admin/logout')
@app.route('/logout')
def admin_logout():
    """Admin logout"""
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('signin'))

# Settings Routes
@app.route('/admin/settings')
@admin_required
def settings():
    """Settings page for changing passwords"""
    # Check if Google Drive backup is configured
    backup_status = {'configured': False, 'available': CLOUD_BACKUP_AVAILABLE, 'last_backup': None, 'folder_id': None}
    
    if CLOUD_BACKUP_AVAILABLE:
        backup_configured = os.path.exists('credentials.json') and os.path.exists('token.pickle')
        backup_status['configured'] = backup_configured
        
        if backup_configured:
            try:
                backup_service = GoogleDriveBackup()
                if backup_service.authenticate():
                    folder_id = backup_service.create_backup_folder()
                    backup_status['folder_id'] = folder_id
                    # Get last backup info if available
                    files = backup_service.list_backup_files(folder_id)
                    if files:
                        # Sort by modified time, get most recent
                        files.sort(key=lambda x: x.get('modifiedTime', ''), reverse=True)
                        backup_status['last_backup'] = files[0].get('modifiedTime')
            except Exception as e:
                backup_status['error'] = str(e)
    else:
        backup_status['error'] = 'Google Drive backup packages not installed. Run: pip install -r requirements.txt'
    
    return render_template('settings.html', backup_status=backup_status)

@app.route('/admin/settings/change-admin-password', methods=['POST'])
@admin_required
def change_admin_password():
    """Change admin login password"""
    current_password = request.form.get('current_admin_password', '')
    new_password = request.form.get('new_admin_password', '')
    confirm_password = request.form.get('confirm_admin_password', '')
    
    # Validate current password
    if not verify_admin_credentials(ADMIN_USERNAME, current_password):
        flash('Current password is incorrect!', 'error')
        return redirect(url_for('settings'))
    
    # Validate new password
    if len(new_password) < 6:
        flash('New password must be at least 6 characters long!', 'error')
        return redirect(url_for('settings'))
    
    if new_password != confirm_password:
        flash('New passwords do not match!', 'error')
        return redirect(url_for('settings'))
    
    # Save new password
    config = load_config()
    config['ADMIN_PASSWORD'] = new_password
    if save_config(config):
        flash('Admin password changed successfully!', 'success')
    else:
        flash('Error saving new password. Please try again.', 'error')
    
    return redirect(url_for('settings'))

@app.route('/admin/settings/change-marks-passcode', methods=['POST'])
@admin_required
def change_marks_passcode():
    """Change marks editing passcode"""
    current_passcode = request.form.get('current_marks_passcode', '')
    new_passcode = request.form.get('new_marks_passcode', '')
    confirm_passcode = request.form.get('confirm_marks_passcode', '')
    
    # Validate current passcode
    if not verify_marks_passcode(current_passcode):
        flash('Current passcode is incorrect!', 'error')
        return redirect(url_for('settings'))
    
    # Validate new passcode
    if len(new_passcode) < 4:
        flash('New passcode must be at least 4 characters long!', 'error')
        return redirect(url_for('settings'))
    
    if new_passcode != confirm_passcode:
        flash('New passcodes do not match!', 'error')
        return redirect(url_for('settings'))
    
    # Save new passcode
    config = load_config()
    config['MARKS_EDIT_PASSCODE'] = new_passcode
    if save_config(config):
        flash('Marks passcode changed successfully!', 'success')
    else:
        flash('Error saving new passcode. Please try again.', 'error')
    
    return redirect(url_for('settings'))

@app.route('/admin/settings/change-admin-username', methods=['POST'])
@admin_required
def change_admin_username():
    """Change admin username"""
    current_username = request.form.get('current_admin_username', '')
    new_username = request.form.get('new_admin_username', '')
    confirm_username = request.form.get('confirm_admin_username', '')
    
    # Validate current username
    current_admin_username = get_current_admin_username()
    if current_username != current_admin_username:
        flash('Current username is incorrect!', 'error')
        return redirect(url_for('settings'))
    
    # Validate new username
    if len(new_username) < 3:
        flash('New username must be at least 3 characters long!', 'error')
        return redirect(url_for('settings'))
    
    if new_username != confirm_username:
        flash('New usernames do not match!', 'error')
        return redirect(url_for('settings'))
    
    # Save new username
    config = load_config()
    config['ADMIN_USERNAME'] = new_username
    if save_config(config):
        # Update session with new username
        session['admin_username'] = new_username
        flash('Admin username changed successfully!', 'success')
    else:
        flash('Error saving new username. Please try again.', 'error')
    
    return redirect(url_for('settings'))

@app.route('/admin/settings/delete-all-data', methods=['POST'])
@admin_required
def delete_all_data():
    """Delete all data from the system - requires admin password confirmation"""
    password = request.form.get('admin_password', '')
    
    # Verify admin password
    if not verify_admin_credentials(ADMIN_USERNAME, password):
        flash('Admin password is incorrect! Data deletion cancelled.', 'error')
        return redirect(url_for('settings'))
    
    try:
        # Delete all data in the correct order to avoid foreign key constraints
        with app.app_context():
            # Delete student-related data first
            StudentSubject.query.delete()
            ExtraCurricularActivity.query.delete()
            StudentProgress.query.delete()
            
            # Delete students
            Student.query.delete()
            
            # Delete subjects
            Subject.query.delete()
            
            # Delete events
            Event.query.delete()
            
            # Commit all deletions
            db.session.commit()
            
        flash('All data has been successfully deleted from the system!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting data: {str(e)}', 'error')
    
    return redirect(url_for('settings'))

@app.route('/admin/settings/cloud-backup', methods=['POST'])
@admin_required
def cloud_backup():
    """Backup data to Google Drive"""
    if not CLOUD_BACKUP_AVAILABLE:
        flash('Google Drive backup is not available. Please install required packages: pip install -r requirements.txt', 'error')
        return redirect(url_for('settings'))
    
    try:
        backup_type = request.form.get('backup_type', 'both')  # 'database', 'students', 'both'
        
        backup_service = GoogleDriveBackup()
        if not backup_service.authenticate():
            flash('Failed to authenticate with Google Drive. Please check your credentials.', 'error')
            return redirect(url_for('settings'))
        
        results = []
        
        # Backup database
        if backup_type in ['database', 'both']:
            db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
            # Handle instance folder path
            if not os.path.isabs(db_path):
                db_path = os.path.join('instance', db_path)
            if os.path.exists(db_path):
                result = backup_database_to_drive(db_path, backup_service)
                if result:
                    results.append(f"Database backed up: {result['name']}")
                else:
                    results.append("Database backup failed")
            else:
                results.append("Database file not found")
        
        # Backup student data
        if backup_type in ['students', 'both']:
            students = Student.query.filter_by(is_active=True).all()
            marks = StudentSubject.query.all()
            
            student_data = [student.to_dict() for student in students]
            marks_data = [mark.to_dict() for mark in marks]
            
            result = backup_student_data_to_drive(student_data, marks_data, backup_service)
            if result:
                results.append(f"Student data backed up: {result['name']}")
            else:
                results.append("Student data backup failed")
        
        if results:
            flash('Backup completed: ' + '; '.join(results), 'success')
        else:
            flash('Backup failed. Please check your configuration.', 'error')
            
    except Exception as e:
        flash(f'Backup error: {str(e)}', 'error')
    
    return redirect(url_for('settings'))

@app.route('/students')
def students():
    class_filter = request.args.get('class', '')
    students = Student.query.filter_by(is_active=True)
    
    if class_filter:
        students = students.filter_by(class_name=class_filter)
    
    students = students.all()
    return render_template('students.html', students=students, selected_class=class_filter)

@app.route('/students/add', methods=['GET', 'POST'])
@admin_required
def add_student():
    if request.method == 'POST':
        try:
            # Get student ID from form
            student_id = request.form.get('student_id', '').strip()
            
            # Check if student ID already exists (only if provided)
            if student_id:
                existing_student = Student.query.filter_by(student_id=student_id).first()
                if existing_student:
                    flash('Student ID already exists! Please choose a different one.', 'error')
                    return render_template('add_student.html')
            
            # Parse date of birth if provided
            date_of_birth = None
            if request.form.get('date_of_birth'):
                try:
                    date_of_birth = datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d').date()
                except ValueError:
                    flash('Invalid date format. Please use YYYY-MM-DD format.', 'error')
                    return render_template('add_student.html')
            
            student = Student(
                student_id=student_id or None,
                full_name=request.form.get('full_name', '').strip() or None,
                name_with_initials=request.form.get('name_with_initials', '').strip() or None,
                email=request.form.get('email', '').strip() or None,
                phone=request.form.get('phone', '').strip() or None,
                date_of_birth=date_of_birth,
                grade=request.form.get('grade', '').strip() or None,
                class_name=request.form.get('class_name', '').strip() or None,
                address=request.form.get('address', '').strip() or None,
                emergency_contact=request.form.get('emergency_contact', '').strip() or None,
                emergency_phone=request.form.get('emergency_phone', '').strip() or None
            )
            
            db.session.add(student)
            db.session.commit()
            flash('Student added successfully!', 'success')
            return redirect(url_for('students'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding student: {str(e)}', 'error')
    
    return render_template('add_student.html')

@app.route('/students/<int:student_id>')
def view_student(student_id):
    from datetime import date
    student = Student.query.get_or_404(student_id)
    return render_template('view_student.html', student=student, today=date.today())

@app.route('/students/<int:student_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    
    if request.method == 'POST':
        try:
            # Update student_id if provided and different
            new_student_id = request.form.get('student_id', '').strip()
            if new_student_id and new_student_id != student.student_id:
                # Check if new student ID already exists
                existing_student = Student.query.filter(Student.student_id == new_student_id, Student.id != student.id).first()
                if existing_student:
                    flash('Student ID already exists! Please choose a different one.', 'error')
                    return render_template('edit_student.html', student=student)
                student.student_id = new_student_id
            
            # Parse date of birth if provided
            if request.form.get('date_of_birth'):
                try:
                    student.date_of_birth = datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d').date()
                except ValueError:
                    flash('Invalid date format. Please use YYYY-MM-DD format.', 'error')
                    return render_template('edit_student.html', student=student)
            else:
                student.date_of_birth = None
            
            student.full_name = request.form.get('full_name', '').strip() or None
            student.name_with_initials = request.form.get('name_with_initials', '').strip() or None
            student.email = request.form.get('email', '').strip() or None
            student.phone = request.form.get('phone', '').strip() or None
            student.grade = request.form.get('grade', '').strip() or None
            student.class_name = request.form.get('class_name', '').strip() or None
            student.address = request.form.get('address', '').strip() or None
            student.emergency_contact = request.form.get('emergency_contact', '').strip() or None
            student.emergency_phone = request.form.get('emergency_phone', '').strip() or None
            
            # Check for email uniqueness if email is provided
            if student.email:
                existing_student = Student.query.filter(Student.email == student.email, Student.id != student.id).first()
                if existing_student:
                    flash('Email address is already in use by another student!', 'error')
                    return render_template('edit_student.html', student=student)
            
            db.session.commit()
            flash('Student updated successfully!', 'success')
            return redirect(url_for('view_student', student_id=student.id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating student: {str(e)}', 'error')
    
    return render_template('edit_student.html', student=student)

@app.route('/students/<int:student_id>/delete', methods=['POST'])
@admin_required
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    try:
        student.is_active = False  # Soft delete
        db.session.commit()
        flash('Student deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting student: {str(e)}', 'error')
    
    return redirect(url_for('students'))

# Subject Management Routes
@app.route('/subjects')
def subjects():
    subjects = Subject.query.filter_by(is_active=True).all()
    return render_template('subjects.html', subjects=subjects)

@app.route('/subjects/add', methods=['GET', 'POST'])
@admin_required
def add_subject():
    if request.method == 'POST':
        try:
            subject = Subject(
                name=request.form['name'],
                code=request.form['code'],
                description=request.form.get('description')
            )
            
            db.session.add(subject)
            db.session.commit()
            flash('Subject added successfully!', 'success')
            return redirect(url_for('subjects'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding subject: {str(e)}', 'error')
    
    return render_template('add_subject.html')

@app.route('/subjects/<int:subject_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    
    if request.method == 'POST':
        try:
            subject.name = request.form['name']
            subject.code = request.form['code']
            subject.description = request.form.get('description')
            
            db.session.commit()
            flash('Subject updated successfully!', 'success')
            return redirect(url_for('subjects'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating subject: {str(e)}', 'error')
    
    return render_template('edit_subject.html', subject=subject)

@app.route('/subjects/<int:subject_id>/delete', methods=['POST'])
@admin_required
def delete_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    try:
        subject.is_active = False  # Soft delete
        db.session.commit()
        flash('Subject deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting subject: {str(e)}', 'error')
    
    return redirect(url_for('subjects'))

# Passcode verification route
@app.route('/verify-passcode', methods=['POST'])
def verify_passcode():
    """Verify passcode for marks editing"""
    passcode = request.form.get('passcode', '')
    if verify_marks_passcode(passcode):
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'message': 'Invalid passcode'})

# Student Marks Management Routes
@app.route('/students/<int:student_id>/marks')
def student_marks(student_id):
    from datetime import date
    student = Student.query.get_or_404(student_id)
    subjects = Subject.query.filter_by(is_active=True).all()
    
    # Get filters from request
    selected_year = request.args.get('year', '')
    selected_term = request.args.get('term', '')
    
    # Get all marks for this student
    query = StudentSubject.query.filter_by(student_id=student_id)
    
    # Apply year filter if selected
    if selected_year:
        query = query.filter_by(year=int(selected_year))
    
    # Apply term filter if selected
    if selected_term:
        query = query.filter_by(term=selected_term)
    
    marks = query.all()
    
    # Get available years for filter dropdown
    available_years = db.session.query(StudentSubject.year).filter_by(student_id=student_id).distinct().order_by(StudentSubject.year.desc()).all()
    available_years = [year[0] for year in available_years]
    
    # Get available terms for filter dropdown
    # Only show Term 1, Term 2, Term 3
    available_terms = ['Term 1', 'Term 2', 'Term 3']
    
    # Group marks by subject and year
    marks_by_subject = {}
    for mark in marks:
        if mark.subject_id not in marks_by_subject:
            marks_by_subject[mark.subject_id] = {}
        if mark.year not in marks_by_subject[mark.subject_id]:
            marks_by_subject[mark.subject_id][mark.year] = []
        marks_by_subject[mark.subject_id][mark.year].append(mark)
    
    return render_template('student_marks.html', 
                         student=student, 
                         subjects=subjects, 
                         marks_by_subject=marks_by_subject,
                         selected_year=selected_year,
                         selected_term=selected_term,
                         available_years=available_years,
                         available_terms=available_terms)

@app.route('/students/<int:student_id>/marks/add', methods=['GET', 'POST'])
def add_student_marks(student_id):
    student = Student.query.get_or_404(student_id)
    subjects = Subject.query.filter_by(is_active=True).all()
    
    if request.method == 'POST':
        # Check passcode first
        passcode = request.form.get('passcode', '')
        if not verify_marks_passcode(passcode):
            flash('Invalid passcode! Access denied.', 'error')
            return render_template('add_student_marks.html', student=student, subjects=subjects)
        
        try:
            student_subject = StudentSubject(
                student_id=student_id,
                subject_id=request.form.get('subject_id'),
                year=request.form.get('year'),
                term=request.form.get('term'),
                marks=request.form.get('marks'),
                grade=request.form.get('grade')
            )
            
            db.session.add(student_subject)
            db.session.commit()
            flash('Marks added successfully!', 'success')
            return redirect(url_for('student_marks', student_id=student_id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding marks: {str(e)}', 'error')
    
    return render_template('add_student_marks.html', student=student, subjects=subjects)

@app.route('/students/<int:student_id>/marks/<int:marks_id>/edit', methods=['GET', 'POST'])
def edit_student_marks(student_id, marks_id):
    student = Student.query.get_or_404(student_id)
    student_subject = StudentSubject.query.get_or_404(marks_id)
    subjects = Subject.query.filter_by(is_active=True).all()
    
    if request.method == 'POST':
        # Check passcode first
        passcode = request.form.get('passcode', '')
        if not verify_marks_passcode(passcode):
            flash('Invalid passcode! Access denied.', 'error')
            return render_template('edit_student_marks.html', 
                                 student=student, 
                                 student_subject=student_subject, 
                                 subjects=subjects)
        
        try:
            student_subject.subject_id = request.form.get('subject_id')
            student_subject.year = request.form.get('year')
            student_subject.term = request.form.get('term')
            student_subject.marks = request.form.get('marks')
            student_subject.grade = request.form.get('grade')
            
            db.session.commit()
            flash('Marks updated successfully!', 'success')
            return redirect(url_for('student_marks', student_id=student_id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating marks: {str(e)}', 'error')
    
    return render_template('edit_student_marks.html', 
                         student=student, 
                         student_subject=student_subject, 
                         subjects=subjects)

@app.route('/student_marks/<int:marks_id>/delete', methods=['POST'])
def delete_student_marks(marks_id):
    student_subject = StudentSubject.query.get_or_404(marks_id)
    student_id = student_subject.student_id
    
    # Check passcode first
    passcode = request.form.get('passcode', '')
    if not verify_marks_passcode(passcode):
        flash('Invalid passcode! Access denied.', 'error')
        return redirect(url_for('student_marks', student_id=student_id))
    
    try:
        db.session.delete(student_subject)
        db.session.commit()
        flash('Marks deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting marks: {str(e)}', 'error')
    
    return redirect(url_for('student_marks', student_id=student_id))

# Extra Curricular Activities Routes
@app.route('/students/<int:student_id>/activities')
@admin_required
def student_activities(student_id):
    student = Student.query.get_or_404(student_id)
    activities = ExtraCurricularActivity.query.filter_by(student_id=student_id).order_by(ExtraCurricularActivity.start_date.desc()).all()
    return render_template('student_activities.html', student=student, activities=activities)

@app.route('/students/<int:student_id>/activities/add', methods=['GET', 'POST'])
@admin_required
def add_student_activity(student_id):
    student = Student.query.get_or_404(student_id)
    
    if request.method == 'POST':
        try:
            activity = ExtraCurricularActivity(
                student_id=student_id,
                activity_name=request.form['activity_name'],
                activity_type=request.form['activity_type'],
                description=request.form.get('description', ''),
                start_date=datetime.strptime(request.form['start_date'], '%Y-%m-%d').date(),
                end_date=datetime.strptime(request.form['end_date'], '%Y-%m-%d').date() if request.form.get('end_date') else None,
                position=request.form.get('position', ''),
                achievements=request.form.get('achievements', ''),
                is_active=request.form.get('is_active') == 'on'
            )
            db.session.add(activity)
            db.session.commit()
            flash('Activity added successfully!', 'success')
            return redirect(url_for('student_activities', student_id=student_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding activity: {str(e)}', 'error')
    
    return render_template('add_student_activity.html', student=student)

@app.route('/students/<int:student_id>/activities/<int:activity_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_student_activity(student_id, activity_id):
    student = Student.query.get_or_404(student_id)
    activity = ExtraCurricularActivity.query.get_or_404(activity_id)
    
    if request.method == 'POST':
        try:
            activity.activity_name = request.form['activity_name']
            activity.activity_type = request.form['activity_type']
            activity.description = request.form.get('description', '')
            activity.start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
            activity.end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d').date() if request.form.get('end_date') else None
            activity.position = request.form.get('position', '')
            activity.achievements = request.form.get('achievements', '')
            activity.is_active = request.form.get('is_active') == 'on'
            
            db.session.commit()
            flash('Activity updated successfully!', 'success')
            return redirect(url_for('student_activities', student_id=student_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating activity: {str(e)}', 'error')
    
    return render_template('edit_student_activity.html', student=student, activity=activity)

@app.route('/students/<int:student_id>/activities/<int:activity_id>/delete', methods=['POST'])
@admin_required
def delete_student_activity(student_id, activity_id):
    try:
        activity = ExtraCurricularActivity.query.get_or_404(activity_id)
        db.session.delete(activity)
        db.session.commit()
        flash('Activity deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting activity: {str(e)}', 'error')
    
    return redirect(url_for('student_activities', student_id=student_id))

# Student Progress Routes
@app.route('/students/<int:student_id>/progress')
@admin_required
def student_progress(student_id):
    student = Student.query.get_or_404(student_id)
    progress_records = StudentProgress.query.filter_by(student_id=student_id).order_by(StudentProgress.assessment_date.desc()).all()
    subjects = Subject.query.filter_by(is_active=True).all()
    return render_template('student_progress.html', student=student, progress_records=progress_records, subjects=subjects)

@app.route('/students/<int:student_id>/progress/add', methods=['GET', 'POST'])
@admin_required
def add_student_progress(student_id):
    student = Student.query.get_or_404(student_id)
    subjects = Subject.query.filter_by(is_active=True).all()
    
    if request.method == 'POST':
        try:
            marks_obtained = float(request.form['marks_obtained'])
            total_marks = float(request.form['total_marks'])
            percentage = (marks_obtained / total_marks) * 100 if total_marks > 0 else 0
            
            # Calculate grade based on percentage
            if percentage >= 90:
                grade = 'A+'
            elif percentage >= 80:
                grade = 'A'
            elif percentage >= 70:
                grade = 'B+'
            elif percentage >= 60:
                grade = 'B'
            elif percentage >= 50:
                grade = 'C+'
            elif percentage >= 40:
                grade = 'C'
            else:
                grade = 'F'
            
            progress = StudentProgress(
                student_id=student_id,
                subject_id=int(request.form['subject_id']),
                year=int(request.form['year']),
                term=request.form.get('term', ''),
                assessment_type=request.form['assessment_type'],
                marks_obtained=marks_obtained,
                total_marks=total_marks,
                percentage=percentage,
                grade=grade,
                assessment_date=datetime.strptime(request.form['assessment_date'], '%Y-%m-%d').date(),
                comments=request.form.get('comments', '')
            )
            db.session.add(progress)
            db.session.commit()
            flash('Progress record added successfully!', 'success')
            return redirect(url_for('student_progress', student_id=student_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding progress record: {str(e)}', 'error')
    
    return render_template('add_student_progress.html', student=student, subjects=subjects)

# Student Report Route
@app.route('/students/<int:student_id>/report')
@admin_required
def student_report(student_id):
    student = Student.query.get_or_404(student_id)
    
    # Get filter parameters
    selected_year = request.args.get('year', '')
    selected_term = request.args.get('term', '')
    
    # Get academic performance data with filters
    subjects = Subject.query.filter_by(is_active=True).all()
    academic_data = {}
    all_student_marks = []  # For position calculation
    
    for subject in subjects:
        query = StudentSubject.query.filter_by(student_id=student_id, subject_id=subject.id)
        
        # Apply year filter
        if selected_year:
            query = query.filter_by(year=int(selected_year))
        
        # Apply term filter
        if selected_term:
            query = query.filter_by(term=selected_term)
        
        subject_marks = query.order_by(StudentSubject.year.desc(), StudentSubject.term).all()
        academic_data[subject.name] = subject_marks
        all_student_marks.extend(subject_marks)
    
    # Calculate class position and averages
    class_position = None
    class_average = None
    student_average = None
    extra_curricular_bonus = 0
    
    if all_student_marks:
        # Calculate student's average (without extra curricular bonus)
        total_marks = sum(mark.marks for mark in all_student_marks)
        student_average = total_marks / len(all_student_marks) if all_student_marks else 0
        
        # Check for extra curricular activities (for display only, no bonus)
        if selected_year:
            year_activities = ExtraCurricularActivity.query.filter_by(
                student_id=student_id
            ).filter(
                ExtraCurricularActivity.start_date <= f"{selected_year}-12-31",
                ExtraCurricularActivity.start_date >= f"{selected_year}-01-01"
            ).all()
        else:
            year_activities = ExtraCurricularActivity.query.filter_by(student_id=student_id).all()
        
        # No bonus added to marks - extra curricular activities are for display only
        
        # Calculate class position (comparing with all students in same grade and class)
        student_grade = student.grade
        student_class = student.class_name
        
        if student_grade:
            # Get all students in the same grade and class
            same_grade_students = Student.query.filter_by(
                grade=student_grade, 
                class_name=student_class,
                is_active=True
            ).all()
            
            if len(same_grade_students) > 1:
                student_averages = []
                for other_student in same_grade_students:
                    other_marks = StudentSubject.query.filter_by(student_id=other_student.id)
                    
                    # Apply same filters
                    if selected_year:
                        other_marks = other_marks.filter_by(year=int(selected_year))
                    if selected_term:
                        other_marks = other_marks.filter_by(term=selected_term)
                    
                    other_marks_list = other_marks.all()
                    if other_marks_list:
                        other_total = sum(mark.marks for mark in other_marks_list)
                        other_avg = other_total / len(other_marks_list)
                        student_averages.append(other_avg)
                
                if student_averages:
                    # Sort in descending order and find position
                    student_averages.sort(reverse=True)
                    try:
                        class_position = student_averages.index(student_average) + 1
                    except ValueError:
                        class_position = len(student_averages) + 1
                    
                    class_average = sum(student_averages) / len(student_averages)
    
    # Get extra curricular activities (no filtering for activities as they span multiple years)
    activities = ExtraCurricularActivity.query.filter_by(student_id=student_id).order_by(ExtraCurricularActivity.start_date.desc()).all()
    
    # Get progress data for charts with filters
    progress_query = StudentProgress.query.filter_by(student_id=student_id)
    
    # Apply year filter to progress data
    if selected_year:
        progress_query = progress_query.filter_by(year=int(selected_year))
    
    # Apply term filter to progress data
    if selected_term:
        progress_query = progress_query.filter_by(term=selected_term)
    
    progress_data = progress_query.order_by(StudentProgress.assessment_date).all()
    
    # Prepare chart data
    chart_data = {}
    for subject in subjects:
        subject_progress = [p for p in progress_data if p.subject_id == subject.id]
        if subject_progress:
            chart_data[subject.name] = {
                'dates': [p.assessment_date.isoformat() for p in subject_progress],
                'percentages': [p.percentage for p in subject_progress],
                'marks': [p.marks_obtained for p in subject_progress]
            }
    
    # Get available years and terms for filter dropdowns
    available_years = db.session.query(StudentSubject.year).filter_by(student_id=student_id).distinct().order_by(StudentSubject.year.desc()).all()
    available_years = [year[0] for year in available_years]
    
    # Only show Term 1, Term 2, Term 3
    available_terms = ['Term 1', 'Term 2', 'Term 3']
    
    return render_template('student_report.html', 
                         student=student, 
                         academic_data=academic_data,
                         activities=activities,
                         progress_data=chart_data,
                         chart_data=chart_data,
                         selected_year=selected_year,
                         selected_term=selected_term,
                         available_years=available_years,
                         available_terms=available_terms,
                         class_position=class_position,
                         class_average=class_average,
                         student_average=student_average,
                         extra_curricular_bonus=extra_curricular_bonus)

@app.route('/students/<int:student_id>/update_info', methods=['POST'])
@admin_required
def update_student_info(student_id):
    """Update student grade and class information"""
    student = Student.query.get_or_404(student_id)
    
    try:
        # Get form data
        grade = request.form.get('grade')
        class_name = request.form.get('class_name', '').strip()
        
        # Update student information
        if grade:
            student.grade = grade
        if class_name:
            student.class_name = class_name
        
        db.session.commit()
        flash('Student information updated successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating student information: {str(e)}', 'error')
    
    # Redirect back to the report page with current filters
    year = request.args.get('year', '')
    term = request.args.get('term', '')
    return redirect(url_for('student_report', student_id=student_id, year=year, term=term))

@app.route('/students/<int:student_id>/promote', methods=['POST'])
@admin_required
def promote_student(student_id):
    """Promote student to next grade based on current year"""
    student = Student.query.get_or_404(student_id)
    
    try:
        current_year = datetime.now().year
        enrollment_year = student.enrollment_date.year if student.enrollment_date else current_year
        
        # Calculate expected grade based on years since enrollment
        years_since_enrollment = current_year - enrollment_year
        expected_grade = min(12, years_since_enrollment + 1)  # Cap at grade 12
        
        # Update grade
        student.grade = str(expected_grade)
        
        # Update class name if it follows a pattern
        if student.class_name and student.class_name.isdigit():
            student.class_name = str(expected_grade)
        
        db.session.commit()
        flash(f'Student promoted to Grade {expected_grade} for {current_year}', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error promoting student: {str(e)}', 'error')
    
    # Redirect back to the report page
    year = request.args.get('year', '')
    term = request.args.get('term', '')
    return redirect(url_for('student_report', student_id=student_id, year=year, term=term))

@app.route('/classes')
@admin_required
def classes():
    """Display classes with student positions"""
    # Get filter parameters
    selected_grade = request.args.get('grade', '')
    selected_class = request.args.get('class', '')
    selected_year = request.args.get('year', '')
    selected_term = request.args.get('term', '')
    
    # Get all unique grades and classes
    grades = db.session.query(Student.grade).filter_by(is_active=True).distinct().order_by(Student.grade).all()
    grades = [grade[0] for grade in grades if grade[0]]
    
    classes = db.session.query(Student.class_name).filter_by(is_active=True).distinct().all()
    classes = [cls[0] for cls in classes if cls[0]]
    
    years = db.session.query(StudentSubject.year).distinct().order_by(StudentSubject.year.desc()).all()
    years = [year[0] for year in years]
    
    # Only show Term 1, Term 2, Term 3
    terms = ['Term 1', 'Term 2', 'Term 3']
    
    # Get students based on filters
    query = Student.query.filter_by(is_active=True)
    
    if selected_grade:
        query = query.filter_by(grade=selected_grade)
    if selected_class:
        query = query.filter_by(class_name=selected_class)
    
    students = query.all()
    
    # Calculate positions and averages for each student
    student_data = []
    
    for student in students:
        # Get student marks with filters
        marks_query = StudentSubject.query.filter_by(student_id=student.id)
        
        if selected_year:
            marks_query = marks_query.filter_by(year=int(selected_year))
        if selected_term:
            marks_query = marks_query.filter_by(term=selected_term)
        
        student_marks = marks_query.all()
        
        if student_marks:
            # Calculate student average (without extra curricular bonus)
            total_marks = sum(mark.marks for mark in student_marks)
            student_average = total_marks / len(student_marks)
            
            # Count subjects
            subject_count = len(set(mark.subject_id for mark in student_marks))
            
            student_data.append({
                'student': student,
                'average': student_average,
                'subject_count': subject_count,
                'marks_count': len(student_marks)
            })
    
    # Sort by average (descending) to get positions
    student_data.sort(key=lambda x: x['average'], reverse=True)
    
    # Assign positions
    for i, data in enumerate(student_data):
        data['position'] = i + 1
    
    return render_template('classes.html',
                         student_data=student_data,
                         selected_grade=selected_grade,
                         selected_class=selected_class,
                         selected_year=selected_year,
                         selected_term=selected_term,
                         grades=grades,
                         classes=classes,
                         years=years,
                         terms=terms)

# Events Management Routes
@app.route('/events')
@admin_required
def events():
    """Display all events"""
    events = Event.query.filter_by(is_active=True).order_by(Event.event_date.desc()).all()
    return render_template('events.html', events=events)

@app.route('/events/add', methods=['GET', 'POST'])
@admin_required
def add_event():
    """Add a new event"""
    if request.method == 'POST':
        try:
            event = Event(
                title=request.form['title'],
                description=request.form.get('description', ''),
                event_date=datetime.strptime(request.form['event_date'], '%Y-%m-%dT%H:%M'),
                event_type=request.form['event_type'],
                location=request.form.get('location', ''),
                is_active=True
            )
            db.session.add(event)
            db.session.commit()
            flash('Event added successfully!', 'success')
            return redirect(url_for('events'))
        except Exception as e:
            flash(f'Error adding event: {str(e)}', 'error')
    
    return render_template('add_event.html')

@app.route('/events/edit/<int:event_id>', methods=['GET', 'POST'])
@admin_required
def edit_event(event_id):
    """Edit an existing event"""
    event = Event.query.get_or_404(event_id)
    
    if request.method == 'POST':
        try:
            event.title = request.form['title']
            event.description = request.form.get('description', '')
            event.event_date = datetime.strptime(request.form['event_date'], '%Y-%m-%dT%H:%M')
            event.event_type = request.form['event_type']
            event.location = request.form.get('location', '')
            db.session.commit()
            flash('Event updated successfully!', 'success')
            return redirect(url_for('events'))
        except Exception as e:
            flash(f'Error updating event: {str(e)}', 'error')
    
    return render_template('edit_event.html', event=event)

@app.route('/events/delete/<int:event_id>', methods=['POST'])
@admin_required
def delete_event(event_id):
    """Delete an event"""
    event = Event.query.get_or_404(event_id)
    try:
        event.is_active = False
        db.session.commit()
        flash('Event deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting event: {str(e)}', 'error')
    
    return redirect(url_for('events'))

# Teacher Management Routes
@app.route('/teachers')
@admin_required
def teachers():
    """Display all teachers"""
    teachers = Teacher.query.filter_by(is_active=True).all()
    return render_template('teachers.html', teachers=teachers)

@app.route('/teachers/add', methods=['GET', 'POST'])
@admin_required
def add_teacher():
    """Add a new teacher"""
    if request.method == 'POST':
        try:
            # Generate teacher ID
            last_teacher = Teacher.query.order_by(Teacher.id.desc()).first()
            if last_teacher:
                last_id = int(last_teacher.teacher_id[1:]) if last_teacher.teacher_id.startswith('T') else 0
                teacher_id = f'T{last_id + 1:04d}'
            else:
                teacher_id = 'T0001'
            
            # Normalize optional fields
            email = request.form.get('email', '').strip() or None
            phone = request.form.get('phone', '').strip() or None
            qualification = request.form.get('qualification', '').strip() or None
            specialization = request.form.get('specialization', '').strip() or None
            experience_years = int(request.form.get('experience_years', 0)) if request.form.get('experience_years') else None
            address = request.form.get('address', '').strip() or None
            emergency_contact = request.form.get('emergency_contact', '').strip() or None
            emergency_phone = request.form.get('emergency_phone', '').strip() or None
            salary = float(request.form.get('salary')) if request.form.get('salary') else None

            # Enforce email uniqueness only if provided
            if email:
                existing_teacher = Teacher.query.filter_by(email=email).first()
                if existing_teacher:
                    flash('Email address is already in use by another teacher!', 'error')
                    return render_template('add_teacher.html')

            teacher = Teacher(
                teacher_id=teacher_id,
                first_name=request.form['first_name'],
                last_name=request.form['last_name'],
                email=email,
                phone=phone,
                date_of_birth=datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d').date(),
                qualification=qualification,
                specialization=specialization,
                experience_years=experience_years,
                address=address,
                emergency_contact=emergency_contact,
                emergency_phone=emergency_phone,
                salary=salary
            )
            
            db.session.add(teacher)
            db.session.commit()
            flash('Teacher added successfully!', 'success')
            return redirect(url_for('teachers'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding teacher: {str(e)}', 'error')
    
    return render_template('add_teacher.html')

@app.route('/teachers/edit/<int:teacher_id>', methods=['GET', 'POST'])
@admin_required
def edit_teacher(teacher_id):
    """Edit a teacher"""
    teacher = Teacher.query.get_or_404(teacher_id)
    
    if request.method == 'POST':
        try:
            teacher.first_name = request.form['first_name']
            teacher.last_name = request.form['last_name']
            new_email = request.form.get('email', '').strip() or None
            new_phone = request.form.get('phone', '').strip() or None
            teacher.date_of_birth = datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d').date()
            teacher.qualification = request.form.get('qualification', '').strip() or None
            teacher.specialization = request.form.get('specialization', '').strip() or None
            teacher.experience_years = int(request.form.get('experience_years', 0)) if request.form.get('experience_years') else None
            teacher.address = request.form.get('address', '').strip() or None
            teacher.emergency_contact = request.form.get('emergency_contact', '').strip() or None
            teacher.emergency_phone = request.form.get('emergency_phone', '').strip() or None
            teacher.salary = float(request.form.get('salary')) if request.form.get('salary') else None

            # Enforce email uniqueness only if provided and changed
            if new_email:
                existing_teacher = Teacher.query.filter(Teacher.email == new_email, Teacher.id != teacher.id).first()
                if existing_teacher:
                    flash('Email address is already in use by another teacher!', 'error')
                    return render_template('edit_teacher.html', teacher=teacher)

            teacher.email = new_email
            teacher.phone = new_phone
            
            db.session.commit()
            flash('Teacher updated successfully!', 'success')
            return redirect(url_for('teachers'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating teacher: {str(e)}', 'error')
    
    return render_template('edit_teacher.html', teacher=teacher)

@app.route('/teachers/delete/<int:teacher_id>', methods=['POST'])
@admin_required
def delete_teacher(teacher_id):
    """Delete a teacher (soft delete)"""
    try:
        teacher = Teacher.query.get_or_404(teacher_id)
        teacher.is_active = False
        db.session.commit()
        flash('Teacher deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting teacher: {str(e)}', 'error')
    
    return redirect(url_for('teachers'))

@app.route('/teachers/view/<int:teacher_id>')
@admin_required
def view_teacher(teacher_id):
    """View teacher details"""
    teacher = Teacher.query.get_or_404(teacher_id)
    # Get teacher's subject assignments
    teacher_subjects = TeacherSubject.query.filter_by(teacher_id=teacher_id, is_active=True).all()
    return render_template('view_teacher.html', teacher=teacher, teacher_subjects=teacher_subjects)

@app.route('/teachers/assign-subject', methods=['GET', 'POST'])
@admin_required
def assign_teacher_subject():
    """Assign teacher to subject"""
    if request.method == 'POST':
        try:
            teacher_subject = TeacherSubject(
                teacher_id=request.form['teacher_id'],
                subject_id=request.form['subject_id'],
                grade=request.form.get('grade'),
                class_name=request.form.get('class_name'),
                year=int(request.form['year'])
            )
            
            db.session.add(teacher_subject)
            db.session.commit()
            flash('Teacher assigned to subject successfully!', 'success')
            return redirect(url_for('teachers'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error assigning teacher: {str(e)}', 'error')
    
    teachers = Teacher.query.filter_by(is_active=True).all()
    subjects = Subject.query.filter_by(is_active=True).all()
    return render_template('assign_teacher_subject.html', teachers=teachers, subjects=subjects)

# Examination Management Routes
@app.route('/examinations')
@admin_required
def examinations():
    """Display all examinations"""
    examinations = Examination.query.filter_by(is_active=True).all()
    from datetime import date as _date
    return render_template('examinations.html', examinations=examinations, today=_date.today)

@app.route('/examinations/add', methods=['GET', 'POST'])
@admin_required
def add_examination():
    """Add a new examination"""
    if request.method == 'POST':
        try:
            examination = Examination(
                exam_name=request.form['exam_name'],
                exam_type=request.form['exam_type'],
                subject_id=int(request.form['subject_id']),
                grade=request.form['grade'],
                class_name=request.form.get('class_name'),
                year=int(request.form['year']),
                term=request.form.get('term'),
                exam_date=datetime.strptime(request.form['exam_date'], '%Y-%m-%d').date(),
                start_time=datetime.strptime(request.form['start_time'], '%H:%M').time() if request.form.get('start_time') else None,
                end_time=datetime.strptime(request.form['end_time'], '%H:%M').time() if request.form.get('end_time') else None,
                duration_minutes=int(request.form.get('duration_minutes')) if request.form.get('duration_minutes') else None,
                total_marks=float(request.form['total_marks']),
                pass_marks=float(request.form['pass_marks']),
                venue=request.form.get('venue'),
                instructions=request.form.get('instructions')
            )
            
            db.session.add(examination)
            db.session.commit()
            flash('Examination added successfully!', 'success')
            return redirect(url_for('examinations'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding examination: {str(e)}', 'error')
    
    subjects = Subject.query.filter_by(is_active=True).all()
    return render_template('add_examination.html', subjects=subjects)

@app.route('/examinations/edit/<int:exam_id>', methods=['GET', 'POST'])
@admin_required
def edit_examination(exam_id):
    """Edit an examination"""
    examination = Examination.query.get_or_404(exam_id)
    
    if request.method == 'POST':
        try:
            examination.exam_name = request.form['exam_name']
            examination.exam_type = request.form['exam_type']
            examination.subject_id = request.form['subject_id']
            examination.grade = request.form['grade']
            examination.class_name = request.form.get('class_name')
            examination.year = int(request.form['year'])
            examination.term = request.form.get('term')
            examination.exam_date = datetime.strptime(request.form['exam_date'], '%Y-%m-%d').date()
            examination.start_time = datetime.strptime(request.form['start_time'], '%H:%M').time() if request.form.get('start_time') else None
            examination.end_time = datetime.strptime(request.form['end_time'], '%H:%M').time() if request.form.get('end_time') else None
            examination.duration_minutes = int(request.form.get('duration_minutes')) if request.form.get('duration_minutes') else None
            examination.total_marks = float(request.form['total_marks'])
            examination.pass_marks = float(request.form['pass_marks'])
            examination.venue = request.form.get('venue')
            examination.instructions = request.form.get('instructions')
            
            db.session.commit()
            flash('Examination updated successfully!', 'success')
            return redirect(url_for('examinations'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating examination: {str(e)}', 'error')
    
    subjects = Subject.query.filter_by(is_active=True).all()
    return render_template('edit_examination.html', examination=examination, subjects=subjects)

@app.route('/examinations/delete/<int:exam_id>', methods=['POST'])
@admin_required
def delete_examination(exam_id):
    """Delete an examination (soft delete)"""
    try:
        examination = Examination.query.get_or_404(exam_id)
        examination.is_active = False
        db.session.commit()
        flash('Examination deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting examination: {str(e)}', 'error')
    
    return redirect(url_for('examinations'))

@app.route('/examinations/view/<int:exam_id>')
@admin_required
def view_examination(exam_id):
    """View examination details and results"""
    examination = Examination.query.get_or_404(exam_id)
    # Get students who took this exam
    exam_results = StudentExamResult.query.filter_by(examination_id=exam_id).all()
    return render_template('view_examination.html', examination=examination, exam_results=exam_results)

@app.route('/examinations/<int:exam_id>/results/add', methods=['GET', 'POST'])
@admin_required
def add_exam_results(exam_id):
    """Add exam results for students"""
    examination = Examination.query.get_or_404(exam_id)
    
    if request.method == 'POST':
        try:
            student_id = request.form['student_id']
            marks_obtained = float(request.form['marks_obtained'])
            percentage = (marks_obtained / examination.total_marks) * 100
            status = 'Pass' if percentage >= examination.pass_marks else 'Fail'
            
            # Determine grade based on percentage
            if percentage >= 90:
                grade = 'A+'
            elif percentage >= 80:
                grade = 'A'
            elif percentage >= 70:
                grade = 'B+'
            elif percentage >= 60:
                grade = 'B'
            elif percentage >= 50:
                grade = 'C+'
            elif percentage >= 40:
                grade = 'C'
            else:
                grade = 'F'
            
            exam_result = StudentExamResult(
                student_id=student_id,
                examination_id=exam_id,
                marks_obtained=marks_obtained,
                percentage=percentage,
                grade=grade,
                status=status,
                remarks=request.form.get('remarks')
            )
            
            db.session.add(exam_result)
            db.session.commit()
            flash('Exam result added successfully!', 'success')
            return redirect(url_for('view_examination', exam_id=exam_id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding exam result: {str(e)}', 'error')
    
    # Get students for the same grade and class
    students = Student.query.filter_by(
        grade=examination.grade, 
        class_name=examination.class_name, 
        is_active=True
    ).all()
    
    return render_template('add_exam_results.html', examination=examination, students=students)

# API Routes
@app.route('/api/students')
def api_students():
    students = Student.query.filter_by(is_active=True).all()
    return jsonify([student.to_dict() for student in students])

@app.route('/api/students', methods=['POST'])
def api_add_student():
    data = request.get_json()
    try:
        student = Student(
            student_id=data['student_id'],
            surname=data['surname'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data.get('email') or None,
            phone=data.get('phone'),
            date_of_birth=datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date(),
            grade=data['grade'],
            class_name=data.get('class_name'),
            address=data.get('address'),
            emergency_contact=data.get('emergency_contact'),
            emergency_phone=data.get('emergency_phone')
        )
        
        db.session.add(student)
        db.session.commit()
        return jsonify(student.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

# Initialize default subjects
def initialize_subjects():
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
        existing = Subject.query.filter_by(code=subject_data['code']).first()
        if not existing:
            subject = Subject(**subject_data)
            db.session.add(subject)
    
    db.session.commit()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        initialize_subjects()  # Initialize default subjects
    app.run(debug=True)
