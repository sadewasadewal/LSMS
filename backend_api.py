"""
Backend API Module
Separate API layer for better architecture
"""
from flask import Blueprint, jsonify, request
from functools import wraps
from datetime import datetime
from app import db
from app import Student, Subject, StudentSubject, ExtraCurricularActivity, School

api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

def json_response(data=None, message="", status_code=200, error=None):
    """Standard JSON response format"""
    response = {
        'status': 'success' if status_code < 400 else 'error',
        'message': message,
        'data': data,
        'timestamp': datetime.now().isoformat()
    }
    if error:
        response['error'] = error
    return jsonify(response), status_code

def admin_required_api(f):
    """API decorator for admin authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # This would check API key or token in production
        # For now, we'll rely on session-based auth from main app
        return f(*args, **kwargs)
    return decorated_function

@api_bp.route('/students', methods=['GET'])
def get_students():
    """Get all students"""
    try:
        students = Student.query.filter_by(is_active=True).all()
        data = [student.to_dict() for student in students]
        return json_response(data=data, message="Students retrieved successfully")
    except Exception as e:
        return json_response(
            error=str(e),
            message="Error retrieving students",
            status_code=500
        )

@api_bp.route('/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Get single student by ID"""
    try:
        student = Student.query.get_or_404(student_id)
        return json_response(data=student.to_dict(), message="Student retrieved successfully")
    except Exception as e:
        return json_response(
            error=str(e),
            message="Error retrieving student",
            status_code=404
        )

@api_bp.route('/students', methods=['POST'])
@admin_required_api
def create_student():
    """Create new student"""
    try:
        data = request.get_json()
        
        student = Student(
            student_id=data.get('student_id'),
            full_name=data.get('full_name'),
            name_with_initials=data.get('name_with_initials'),
            email=data.get('email'),
            phone=data.get('phone'),
            date_of_birth=datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date() if data.get('date_of_birth') else None,
            grade=data.get('grade'),
            class_name=data.get('class_name'),
            address=data.get('address'),
            emergency_contact=data.get('emergency_contact'),
            emergency_phone=data.get('emergency_phone')
        )
        
        db.session.add(student)
        db.session.commit()
        
        return json_response(
            data=student.to_dict(),
            message="Student created successfully",
            status_code=201
        )
    except Exception as e:
        db.session.rollback()
        return json_response(
            error=str(e),
            message="Error creating student",
            status_code=400
        )

@api_bp.route('/students/<int:student_id>/marks', methods=['GET'])
def get_student_marks(student_id):
    """Get marks for a student"""
    try:
        student = Student.query.get_or_404(student_id)
        marks = StudentSubject.query.filter_by(student_id=student_id).all()
        data = {
            'student': student.to_dict(),
            'marks': [mark.to_dict() for mark in marks]
        }
        return json_response(data=data, message="Marks retrieved successfully")
    except Exception as e:
        return json_response(
            error=str(e),
            message="Error retrieving marks",
            status_code=500
        )

@api_bp.route('/students/backup', methods=['POST'])
@admin_required_api
def backup_students():
    """Backup all student data and marks"""
    try:
        students = Student.query.filter_by(is_active=True).all()
        marks = StudentSubject.query.all()
        
        student_data = [student.to_dict() for student in students]
        marks_data = [mark.to_dict() for mark in marks]
        
        data = {
            'students': student_data,
            'marks': marks_data,
            'backup_date': datetime.now().isoformat(),
            'total_students': len(student_data),
            'total_marks': len(marks_data)
        }
        
        return json_response(
            data=data,
            message="Backup data prepared successfully"
        )
    except Exception as e:
        return json_response(
            error=str(e),
            message="Error preparing backup",
            status_code=500
        )

@api_bp.route('/subjects', methods=['GET'])
def get_subjects():
    """Get all subjects"""
    try:
        subjects = Subject.query.filter_by(is_active=True).all()
        data = [subject.to_dict() for subject in subjects]
        return json_response(data=data, message="Subjects retrieved successfully")
    except Exception as e:
        return json_response(
            error=str(e),
            message="Error retrieving subjects",
            status_code=500
        )

@api_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """Get dashboard statistics"""
    try:
        total_students = Student.query.filter_by(is_active=True).count()
        total_subjects = Subject.query.filter_by(is_active=True).count()
        total_marks = StudentSubject.query.count()
        total_activities = ExtraCurricularActivity.query.count()
        
        all_marks = StudentSubject.query.all()
        avg_marks = sum(mark.marks for mark in all_marks) / len(all_marks) if all_marks else 0
        
        data = {
            'total_students': total_students,
            'total_subjects': total_subjects,
            'total_marks': total_marks,
            'total_activities': total_activities,
            'avg_marks': round(avg_marks, 2)
        }
        
        return json_response(data=data, message="Statistics retrieved successfully")
    except Exception as e:
        return json_response(
            error=str(e),
            message="Error retrieving statistics",
            status_code=500
        )


