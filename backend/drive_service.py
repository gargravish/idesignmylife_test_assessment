"""Google Drive Service for fetching transcript files."""

import os
import io
import logging
from typing import Optional
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from .config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()


class DriveService:
    """Service for interacting with Google Drive API."""
    
    SUPPORTED_MIMETYPES = {
        'text/plain': '.txt',
        'application/pdf': '.pdf',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
        'application/vnd.google-apps.document': '.gdoc',  # Google Docs
    }
    
    EXPORT_MIMETYPES = {
        'application/vnd.google-apps.document': 'text/plain',
    }
    
    def __init__(self):
        """Initialize the Drive service."""
        self.service = None
        self._initialize_service()
    
    def _initialize_service(self):
        """Initialize the Google Drive API service."""
        try:
            credentials_path = settings.google_application_credentials
            if os.path.exists(credentials_path):
                credentials = service_account.Credentials.from_service_account_file(
                    credentials_path,
                    scopes=['https://www.googleapis.com/auth/drive.readonly']
                )
                self.service = build('drive', 'v3', credentials=credentials)
                logger.info("Google Drive service initialized successfully")
            else:
                logger.warning(f"Service account file not found: {credentials_path}")
                self.service = None
        except Exception as e:
            logger.error(f"Error initializing Drive service: {e}")
            self.service = None
    
    def list_files(self, folder_id: str, recursive: bool = True) -> list:
        """List all supported files in a folder."""
        if not self.service:
            logger.error("Drive service not initialized")
            return []
        
        files = []
        try:
            files.extend(self._list_folder_contents(folder_id, recursive))
        except Exception as e:
            logger.error(f"Error listing files: {e}")
        
        return files
    
    def _list_folder_contents(self, folder_id: str, recursive: bool) -> list:
        """Recursively list folder contents."""
        files = []
        
        # Query for files in the folder
        query = f"'{folder_id}' in parents and trashed = false"
        
        try:
            results = self.service.files().list(
                q=query,
                fields="files(id, name, mimeType, modifiedTime)",
                pageSize=100
            ).execute()
            
            items = results.get('files', [])
            
            for item in items:
                mime_type = item['mimeType']
                
                # Check if it's a folder
                if mime_type == 'application/vnd.google-apps.folder':
                    if recursive:
                        files.extend(self._list_folder_contents(item['id'], recursive))
                # Check if it's a supported file type
                elif mime_type in self.SUPPORTED_MIMETYPES or mime_type in self.EXPORT_MIMETYPES:
                    files.append({
                        'id': item['id'],
                        'name': item['name'],
                        'mimeType': mime_type,
                        'modifiedTime': item.get('modifiedTime')
                    })
                    logger.info(f"Found file: {item['name']}")
            
        except Exception as e:
            logger.error(f"Error listing folder {folder_id}: {e}")
        
        return files
    
    def download_file_content(self, file_id: str, mime_type: str) -> Optional[str]:
        """Download file content as text."""
        if not self.service:
            logger.error("Drive service not initialized")
            return None
        
        try:
            # For Google Docs, export as plain text
            if mime_type in self.EXPORT_MIMETYPES:
                request = self.service.files().export_media(
                    fileId=file_id,
                    mimeType=self.EXPORT_MIMETYPES[mime_type]
                )
            else:
                request = self.service.files().get_media(fileId=file_id)
            
            fh = io.BytesIO()
            downloader = MediaIoBaseDownload(fh, request)
            
            done = False
            while not done:
                status, done = downloader.next_chunk()
            
            content = fh.getvalue()
            
            # Handle different file types
            if mime_type == 'application/pdf':
                return self._extract_pdf_text(content)
            elif mime_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
                return self._extract_docx_text(content)
            else:
                # Assume text file
                return content.decode('utf-8', errors='ignore')
                
        except Exception as e:
            logger.error(f"Error downloading file {file_id}: {e}")
            return None
    
    def _extract_pdf_text(self, content: bytes) -> str:
        """Extract text from PDF content."""
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(io.BytesIO(content))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            return ""
    
    def _extract_docx_text(self, content: bytes) -> str:
        """Extract text from DOCX content."""
        try:
            from docx import Document
            doc = Document(io.BytesIO(content))
            text = ""
            for para in doc.paragraphs:
                text += para.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {e}")
            return ""


# Global service instance
_drive_service: Optional[DriveService] = None


def get_drive_service() -> DriveService:
    """Get or create the Drive service instance."""
    global _drive_service
    if _drive_service is None:
        _drive_service = DriveService()
    return _drive_service
