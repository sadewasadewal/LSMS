# School Management System

A comprehensive web-based school management system built with Flask and SQLite for managing student records.

## Features

- **Student Management**: Add, view, edit, and delete student records
- **Database Integration**: SQLite database with SQLAlchemy ORM
- **Modern UI**: Responsive Bootstrap-based interface
- **Search & Filter**: Find students by name or grade
- **REST API**: JSON API endpoints for integration
- **Form Validation**: Client and server-side validation
- **Pagination**: Efficient handling of large student lists

## Student Information Fields

- Student ID (auto-generated)
- Personal Information (Name, Phone, DOB, Email - optional)
- Academic Information (Grade)
- Contact Information (Address)
- Emergency Contact Details
- Enrollment Date
- Status (Active/Inactive)

## Installation

1. **Clone or download the project**
   ```bash
   cd "School Management Sys"
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Create a .env file with your configuration
   echo "SECRET_KEY=your-secret-key-here" > .env
   echo "DATABASE_URL=sqlite:///school_management.db" >> .env
   ```

5. **Initialize the database**
   ```bash
   python app.py
   # The database will be created automatically on first run
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   Open your browser and go to `http://localhost:5000`

## Usage

### Adding Students
1. Click "Add New Student" from the navigation or home page
2. Fill in the required fields (marked with *)
3. Click "Add Student" to save

### Viewing Students
1. Go to "Students" in the navigation
2. Use the search box to find specific students
3. Use the grade filter to view students by grade level
4. Click on a student's name or the eye icon to view details

### Editing Students
1. From the students list, click the edit icon
2. Or from a student's detail page, click "Edit"
3. Make your changes and click "Update Student"

### Deleting Students
1. From the students list, click the delete icon
2. Or from a student's detail page, click "Delete Student"
3. Confirm the deletion in the modal dialog

## API Endpoints

The system provides REST API endpoints for programmatic access:

- `GET /api/students` - Get all active students
- `POST /api/students` - Add a new student
- `GET /students/<id>` - Get student details
- `POST /students/<id>/edit` - Update student
- `POST /students/<id>/delete` - Delete student

### Example API Usage

**Get all students:**
```bash
curl http://localhost:5000/api/students
```

**Add a new student:**
```bash
curl -X POST http://localhost:5000/api/students \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "phone": "555-1234",
    "date_of_birth": "2010-05-15",
    "grade": "8",
    "address": "123 Main St, City, State",
    "emergency_contact": "Jane Doe",
    "emergency_phone": "555-5678"
  }'
```

## Database Schema

The system uses a single `Student` table with the following fields:

- `id` - Primary key
- `student_id` - Unique student identifier (format: STU-0001)
- `first_name` - Student's first name
- `last_name` - Student's last name
- `email` - Email address (unique, optional)
- `phone` - Phone number
- `date_of_birth` - Date of birth
- `grade` - Grade level (K-12)
- `address` - Home address
- `emergency_contact` - Emergency contact name
- `emergency_phone` - Emergency contact phone
- `enrollment_date` - Date of enrollment
- `is_active` - Active status (for soft deletes)

## Configuration

The application can be configured through environment variables:

- `SECRET_KEY` - Flask secret key for sessions
- `DATABASE_URL` - Database connection string
- `FLASK_ENV` - Environment (development/production)

## Production Deployment

For production deployment:

1. Set `FLASK_ENV=production`
2. Use a production database (PostgreSQL/MySQL)
3. Set a strong `SECRET_KEY`
4. Use a production WSGI server (Gunicorn, uWSGI)
5. Set up proper logging and monitoring

## Technologies Used

- **Backend**: Python Flask
- **Database**: SQLite (development), PostgreSQL/MySQL (production)
- **ORM**: SQLAlchemy
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Icons**: Font Awesome
- **Environment**: python-dotenv

## License

This project is open source and available under the MIT License.

## Support

For support or questions, please create an issue in the project repository.
