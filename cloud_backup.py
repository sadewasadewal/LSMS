"""
Google Drive Cloud Backup Module
Provides free cloud backup functionality for student data and marks
"""
import os
import json
import io
from datetime import datetime
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload, MediaIoBaseUpload
from googleapiclient.errors import HttpError
import pickle

# Google Drive API scopes
SCOPES = ['https://www.googleapis.com/auth/drive.file']

class GoogleDriveBackup:
    """Handles Google Drive backup operations"""
    
    def __init__(self, credentials_file='credentials.json', token_file='token.pickle'):
        """
        Initialize Google Drive backup service
        
        Args:
            credentials_file: Path to Google OAuth2 credentials JSON file
            token_file: Path to store access token
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self.creds = None
        
    def authenticate(self):
        """Authenticate and create Google Drive service"""
        try:
            # Load existing token if available
            if os.path.exists(self.token_file):
                with open(self.token_file, 'rb') as token:
                    self.creds = pickle.load(token)
            
            # If no valid credentials, get new ones
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    if not os.path.exists(self.credentials_file):
                        raise FileNotFoundError(
                            f"Credentials file not found: {self.credentials_file}\n"
                            "Please download credentials.json from Google Cloud Console"
                        )
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES)
                    self.creds = flow.run_local_server(port=0)
                
                # Save credentials for future use
                with open(self.token_file, 'wb') as token:
                    pickle.dump(self.creds, token)
            
            # Build service
            self.service = build('drive', 'v3', credentials=self.creds)
            return True
            
        except Exception as e:
            print(f"Authentication error: {str(e)}")
            return False
    
    def create_backup_folder(self, folder_name="School Management Backup"):
        """Create or get backup folder in Google Drive"""
        try:
            if not self.service:
                if not self.authenticate():
                    return None
            
            # Check if folder already exists
            query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
            results = self.service.files().list(q=query, fields="files(id, name)").execute()
            folders = results.get('files', [])
            
            if folders:
                return folders[0]['id']
            
            # Create new folder
            folder_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            folder = self.service.files().create(body=folder_metadata, fields='id').execute()
            return folder.get('id')
            
        except HttpError as e:
            print(f"Error creating folder: {str(e)}")
            return None
    
    def upload_file(self, file_path, folder_id=None, file_name=None):
        """
        Upload a file to Google Drive
        
        Args:
            file_path: Local file path to upload
            folder_id: Optional folder ID to upload into
            file_name: Optional custom file name
        """
        try:
            if not self.service:
                if not self.authenticate():
                    return None
            
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            file_metadata = {
                'name': file_name or os.path.basename(file_path)
            }
            
            if folder_id:
                file_metadata['parents'] = [folder_id]
            
            media = MediaFileUpload(file_path, resumable=True)
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink'
            ).execute()
            
            return {
                'id': file.get('id'),
                'name': file.get('name'),
                'link': file.get('webViewLink')
            }
            
        except HttpError as e:
            print(f"Error uploading file: {str(e)}")
            return None
    
    def upload_json_data(self, data, file_name, folder_id=None):
        """
        Upload JSON data directly to Google Drive
        
        Args:
            data: Dictionary or list to upload as JSON
            file_name: Name for the JSON file
            folder_id: Optional folder ID to upload into
        """
        try:
            if not self.service:
                if not self.authenticate():
                    return None
            
            # Create JSON string
            json_str = json.dumps(data, indent=2, default=str)
            
            # Create file metadata
            file_metadata = {
                'name': file_name,
                'mimeType': 'application/json'
            }
            
            if folder_id:
                file_metadata['parents'] = [folder_id]
            
            # Upload JSON
            media = MediaIoBaseUpload(
                io.BytesIO(json_str.encode('utf-8')),
                mimetype='application/json',
                resumable=True
            )
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink'
            ).execute()
            
            return {
                'id': file.get('id'),
                'name': file.get('name'),
                'link': file.get('webViewLink')
            }
            
        except HttpError as e:
            print(f"Error uploading JSON: {str(e)}")
            return None
    
    def download_file(self, file_id, save_path):
        """
        Download a file from Google Drive
        
        Args:
            file_id: Google Drive file ID
            save_path: Local path to save the file
        """
        try:
            if not self.service:
                if not self.authenticate():
                    return False
            
            request = self.service.files().get_media(fileId=file_id)
            file_handle = io.FileIO(save_path, 'wb')
            downloader = MediaIoBaseDownload(file_handle, request)
            
            done = False
            while done is False:
                status, done = downloader.next_chunk()
            
            return True
            
        except HttpError as e:
            print(f"Error downloading file: {str(e)}")
            return False
    
    def list_backup_files(self, folder_id=None):
        """List all backup files in Google Drive"""
        try:
            if not self.service:
                if not self.authenticate():
                    return []
            
            query = "trashed=false"
            if folder_id:
                query += f" and '{folder_id}' in parents"
            
            results = self.service.files().list(
                q=query,
                fields="files(id, name, createdTime, modifiedTime, size)"
            ).execute()
            
            return results.get('files', [])
            
        except HttpError as e:
            print(f"Error listing files: {str(e)}")
            return []
    
    def delete_file(self, file_id):
        """Delete a file from Google Drive"""
        try:
            if not self.service:
                if not self.authenticate():
                    return False
            
            self.service.files().delete(fileId=file_id).execute()
            return True
            
        except HttpError as e:
            print(f"Error deleting file: {str(e)}")
            return False


def backup_database_to_drive(db_path, backup_service):
    """
    Backup SQLite database to Google Drive
    
    Args:
        db_path: Path to SQLite database file
        backup_service: GoogleDriveBackup instance
    """
    try:
        # Create backup folder
        folder_id = backup_service.create_backup_folder()
        if not folder_id:
            return None
        
        # Create backup filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"school_db_backup_{timestamp}.db"
        
        # Upload database file
        result = backup_service.upload_file(db_path, folder_id, backup_name)
        return result
        
    except Exception as e:
        print(f"Error backing up database: {str(e)}")
        return None


def backup_student_data_to_drive(student_data, marks_data, backup_service):
    """
    Backup student data and marks as JSON to Google Drive
    
    Args:
        student_data: List of student dictionaries
        marks_data: List of marks dictionaries
        backup_service: GoogleDriveBackup instance
    """
    try:
        # Create backup folder
        folder_id = backup_service.create_backup_folder()
        if not folder_id:
            return None
        
        # Prepare backup data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_data = {
            'timestamp': timestamp,
            'students': student_data,
            'marks': marks_data,
            'backup_date': datetime.now().isoformat()
        }
        
        # Upload JSON backup
        file_name = f"student_data_backup_{timestamp}.json"
        result = backup_service.upload_json_data(backup_data, file_name, folder_id)
        return result
        
    except Exception as e:
        print(f"Error backing up student data: {str(e)}")
        return None

