# School Management System - Enhanced Version

## Overview

This is an enhanced School Management System web application with:
- **Monochrome UI Theme**: Clean, professional black and white design
- **Smooth Animations**: Improved user experience with micro-interactions
- **Separate Backend API**: Organized API structure for scalability
- **Google Drive Cloud Backup**: Free cloud backup for student data and marks
- **Database Management**: SQLite database with backup/restore functionality

## Features

### Core Features
- Student management (add, edit, delete, view)
- Subject management
- Marks/grade tracking
- Class management
- Teacher management
- Examination management
- Extra-curricular activities
- Student reports and analytics
- Event calendar

### New Enhancements
- **Monochrome Theme**: Professional black, white, and gray color scheme
- **Improved Animations**: Smooth transitions and hover effects
- **Cloud Backup**: Free Google Drive integration for data backup
- **RESTful API**: Separate API layer for better architecture
- **Responsive Design**: Works on all device sizes

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Database Setup

The database will be created automatically on first run:

```bash
python app.py
```

### 3. Google Drive Backup Setup (Optional)

See `GOOGLE_DRIVE_SETUP.md` for detailed instructions on setting up cloud backup.

## Usage

### Starting the Application

```bash
python app.py
```

The application will run on `http://localhost:5000`

### Default Credentials

- **Username**: admin
- **Password**: admin123

**Important**: Change these credentials immediately after first login in Settings.

### Cloud Backup

1. Follow the setup guide in `GOOGLE_DRIVE_SETUP.md`
2. Go to Settings > Cloud Backup
3. Select backup type and click "Backup to Google Drive"

## Project Structure

```
LSMS/
├── app.py                 # Main Flask application
├── backend_api.py         # API routes (separate backend)
├── cloud_backup.py        # Google Drive backup module
├── requirements.txt       # Python dependencies
├── instance/
│   └── school_management.db  # SQLite database
├── templates/             # HTML templates
└── GOOGLE_DRIVE_SETUP.md  # Cloud backup setup guide
```

## API Endpoints

### Student API
- `GET /api/v1/students` - Get all students
- `GET /api/v1/students/<id>` - Get single student
- `POST /api/v1/students` - Create student
- `GET /api/v1/students/<id>/marks` - Get student marks

### Statistics API
- `GET /api/v1/statistics` - Get dashboard statistics

### Backup API
- `POST /api/v1/students/backup` - Backup student data

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite (SQLAlchemy ORM)
- **Frontend**: Bootstrap 5, HTML, CSS, JavaScript
- **Cloud**: Google Drive API
- **Charts**: Chart.js

## Security Features

- Admin authentication
- Marks editing passcode protection
- Password hashing (configure in production)
- Session management
- CSRF protection (enable in production)

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

This project is provided as-is for educational and school use.

## Support

For issues or questions:
1. Check the documentation files
2. Review error messages in the application logs
3. Ensure all dependencies are installed correctly

## Future Enhancements

- Automated scheduled backups
- Email notifications
- Advanced reporting
- Mobile app
- Multi-school support
- Role-based access control


