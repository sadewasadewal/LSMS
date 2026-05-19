# Google Drive Cloud Backup Setup Guide

This guide will help you set up free Google Drive cloud backup for your School Management System.

## Prerequisites

1. A Google account (free)
2. Python installed on your system
3. Internet connection

## Step-by-Step Setup

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Sign in with your Google account
3. Click on the project dropdown at the top
4. Click "New Project"
5. Enter a project name (e.g., "School Management Backup")
6. Click "Create"

### Step 2: Enable Google Drive API

1. In your new project, go to "APIs & Services" > "Library"
2. Search for "Google Drive API"
3. Click on it and click "Enable"

### Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. If prompted, configure the OAuth consent screen:
   - Choose "External" user type
   - Fill in the required information (App name, User support email, etc.)
   - Add your email to test users (optional)
   - Click "Save and Continue" through the steps
4. For Application type, select "Desktop app"
5. Give it a name (e.g., "School Management Backup")
6. Click "Create"
7. Click "Download JSON" to download the credentials file

### Step 4: Add Credentials to Project

1. Rename the downloaded file to `credentials.json`
2. Place it in the root directory of your School Management System project (same folder as `app.py`)

### Step 5: Install Required Packages

```bash
pip install -r requirements.txt
```

This will install:
- google-auth
- google-auth-oauthlib
- google-auth-httplib2
- google-api-python-client

### Step 6: First-Time Authentication

1. Run your Flask application:
   ```bash
   python app.py
   ```
2. When you first try to backup data, the application will:
   - Open a browser window
   - Ask you to sign in with your Google account
   - Request permissions to access Google Drive
   - Save the authentication token to `token.pickle`

### Step 7: Start Backing Up

1. Log in to your School Management System
2. Go to Settings
3. Scroll to the "Cloud Backup (Google Drive)" section
4. Select backup type:
   - **Both Database and Student Data**: Full backup (recommended)
   - **Database Only**: Just the SQLite database file
   - **Student Data Only**: JSON export of students and marks
5. Click "Backup to Google Drive"

## Backup Locations

All backups are stored in a folder called "School Management Backup" in your Google Drive. You can access them at any time through the Google Drive web interface.

## Free Tier Limits

Google Drive API free tier includes:
- 15 GB of free storage (shared with Gmail and Google Photos)
- Generous API quotas suitable for school use
- No monthly fees

## Security Notes

- The `credentials.json` file contains sensitive information - keep it secure
- The `token.pickle` file stores your access token - also keep it secure
- Never commit these files to version control (they should be in `.gitignore`)
- Each backup is timestamped for easy identification

## Troubleshooting

### Authentication Issues
- Make sure `credentials.json` is in the project root
- Delete `token.pickle` and re-authenticate if you get permission errors
- Check that Google Drive API is enabled in your Google Cloud project

### Backup Failures
- Check your internet connection
- Verify you have available storage in Google Drive
- Check the application logs for error messages

### Token Expired
- Delete `token.pickle` and run the application again
- The application will automatically re-authenticate

## Manual Backup

You can also manually backup by:
1. Exporting data from the system
2. Uploading the files directly to Google Drive
3. Organizing them in the "School Management Backup" folder

## Support

For issues or questions, please check:
- Google Drive API documentation: https://developers.google.com/drive
- Flask documentation: https://flask.palletsprojects.com/


