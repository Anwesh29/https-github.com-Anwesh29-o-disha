"""
File Validation Service

Provides secure file upload validation with:
- Magic number checking (not trusting content-type header)
- File size limits
- Filename sanitization
- Structure validation for PDFs and images
"""
import io
import uuid
from typing import Tuple, Optional
try:
    import magic
    MAGIC_AVAILABLE = True
except ImportError:
    MAGIC_AVAILABLE = False
    print("WARNING: python-magic not available, using fallback magic number detection")
from PIL import Image
from PyPDF2 import PdfReader

from utils.validators import sanitize_filename as sanitize_filename_util


class FileValidationService:
    """Service for validating uploaded files securely."""
    
    # File size limits (in bytes)
    MAX_RESUME_SIZE = 5 * 1024 * 1024  # 5MB
    MAX_LOGO_SIZE = 2 * 1024 * 1024    # 2MB
    MAX_IMAGE_SIZE = 5 * 1024 * 1024   # 5MB
    
    # Maximum image dimensions (prevent decompression bombs)
    MAX_IMAGE_WIDTH = 10000
    MAX_IMAGE_HEIGHT = 10000
    
    # Allowed MIME types for each file category
    ALLOWED_RESUME_TYPES = {
        'application/pdf': [b'%PDF-'],
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': [
            b'PK\x03\x04'  # ZIP magic number (DOCX is a ZIP archive)
        ]
    }
    
    ALLOWED_IMAGE_TYPES = {
        'image/jpeg': [b'\xff\xd8\xff'],
        'image/png': [b'\x89PNG\r\n\x1a\n'],
        'image/webp': [b'RIFF', b'WEBP']
    }
    
    def __init__(self):
        """Initialize file validation service."""
        pass
    
    def _detect_mime_type_fallback(self, file_content: bytes) -> str:
        """
        Fallback MIME type detection using magic numbers when python-magic is unavailable.
        
        Args:
            file_content: Raw file bytes
            
        Returns:
            Detected MIME type string
        """
        # Check PDF
        if file_content.startswith(b'%PDF-'):
            return 'application/pdf'
        
        # Check DOCX (ZIP archive)
        if file_content.startswith(b'PK\x03\x04'):
            # Additional check for DOCX by looking for word/ in the ZIP
            if b'word/' in file_content[:1000]:
                return 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            return 'application/zip'
        
        # Check JPEG
        if file_content.startswith(b'\xff\xd8\xff'):
            return 'image/jpeg'
        
        # Check PNG
        if file_content.startswith(b'\x89PNG\r\n\x1a\n'):
            return 'image/png'
        
        # Check WebP
        if file_content.startswith(b'RIFF') and b'WEBP' in file_content[:20]:
            return 'image/webp'
        
        return 'application/octet-stream'
    
    def _get_mime_type(self, file_content: bytes) -> str:
        """
        Get MIME type using python-magic if available, otherwise use fallback.
        
        Args:
            file_content: Raw file bytes
            
        Returns:
            Detected MIME type string
        """
        if MAGIC_AVAILABLE:
            try:
                mime = magic.Magic(mime=True)
                return mime.from_buffer(file_content)
            except Exception as e:
                print(f"WARNING: python-magic failed ({e}), using fallback")
                return self._detect_mime_type_fallback(file_content)
        else:
            return self._detect_mime_type_fallback(file_content)
    
    def validate_file_type(
        self, 
        file_content: bytes, 
        expected_type: str, 
        claimed_content_type: str
    ) -> Tuple[bool, str]:
        """
        Validate file type using magic numbers (not trusting content-type header).
        
        Args:
            file_content: Raw file bytes
            expected_type: Expected file category ('resume', 'image', 'logo')
            claimed_content_type: Content-Type from upload header (not trusted)
        
        Returns:
            Tuple of (is_valid: bool, error_message: str)
        
        Raises:
            ValueError: If file type is invalid
        """
        try:
            # Detect actual MIME type
            actual_mime_type = self._get_mime_type(file_content)
            
            # Validate based on expected type
            if expected_type in ['resume', 'document']:
                if actual_mime_type not in self.ALLOWED_RESUME_TYPES:
                    raise ValueError(
                        f"Invalid resume file type: {actual_mime_type}. "
                        f"Only PDF and DOCX are allowed."
                    )
                
                # Verify magic number matches MIME type
                magic_numbers = self.ALLOWED_RESUME_TYPES[actual_mime_type]
                if not any(file_content.startswith(magic_num) for magic_num in magic_numbers):
                    raise ValueError(
                        f"File magic number doesn't match claimed type {actual_mime_type}"
                    )
            
            elif expected_type in ['image', 'logo']:
                if actual_mime_type not in self.ALLOWED_IMAGE_TYPES:
                    raise ValueError(
                        f"Invalid image file type: {actual_mime_type}. "
                        f"Only JPEG, PNG, and WebP are allowed."
                    )
                
                # Verify magic number matches MIME type
                magic_numbers = self.ALLOWED_IMAGE_TYPES[actual_mime_type]
                if not any(file_content.startswith(magic_num) for magic_num in magic_numbers):
                    raise ValueError(
                        f"File magic number doesn't match claimed type {actual_mime_type}"
                    )
            
            else:
                raise ValueError(f"Unknown expected file type: {expected_type}")
            
            return True, ""
        
        except Exception as e:
            raise ValueError(f"File type validation failed: {str(e)}")
    
    def validate_file_size(self, file_size: int, file_type: str) -> Tuple[bool, str]:
        """
        Validate file size against limits.
        
        Args:
            file_size: Size of file in bytes
            file_type: Type of file ('resume', 'logo', 'image')
        
        Returns:
            Tuple of (is_valid: bool, error_message: str)
        
        Raises:
            ValueError: If file size exceeds limit
        """
        # Determine max size based on file type
        if file_type in ['resume', 'document']:
            max_size = self.MAX_RESUME_SIZE
            max_size_mb = max_size / (1024 * 1024)
        elif file_type == 'logo':
            max_size = self.MAX_LOGO_SIZE
            max_size_mb = max_size / (1024 * 1024)
        elif file_type == 'image':
            max_size = self.MAX_IMAGE_SIZE
            max_size_mb = max_size / (1024 * 1024)
        else:
            raise ValueError(f"Unknown file type: {file_type}")
        
        # Check size
        if file_size > max_size:
            actual_size_mb = file_size / (1024 * 1024)
            raise ValueError(
                f"File size {actual_size_mb:.2f}MB exceeds maximum {max_size_mb:.0f}MB"
            )
        
        return True, ""
    
    def sanitize_filename(self, filename: str, add_uuid: bool = True) -> str:
        """
        Sanitize filename to prevent path traversal and special character attacks.
        
        Args:
            filename: Original filename
            add_uuid: Whether to add UUID prefix (default: True for uniqueness)
        
        Returns:
            Sanitized filename safe for filesystem operations
        """
        # Use utility function for basic sanitization
        sanitized = sanitize_filename_util(filename)
        
        # Add UUID prefix for uniqueness (prevents filename collisions)
        if add_uuid:
            unique_id = str(uuid.uuid4())[:8]
            sanitized = f"{unique_id}_{sanitized}"
        
        return sanitized
    
    def validate_pdf_structure(self, file_content: bytes, actual_mime_type: str) -> Tuple[bool, str]:
        """
        Validate PDF structure to ensure it's not corrupted or malicious.
        
        Args:
            file_content: Raw PDF bytes
            actual_mime_type: Detected MIME type from magic.from_buffer()
        
        Returns:
            Tuple of (is_valid: bool, error_message: str)
        
        Raises:
            ValueError: If PDF structure is invalid
        """
        # Only validate if actually a PDF based on detected MIME type
        if actual_mime_type != "application/pdf":
            raise ValueError(f"File is not a PDF. Detected type: {actual_mime_type}")
        
        try:
            # Create file-like object from bytes
            pdf_file = io.BytesIO(file_content)
            
            # Try to read PDF using PyPDF2
            reader = PdfReader(pdf_file)
            
            # Verify PDF has at least one page
            if len(reader.pages) == 0:
                raise ValueError("PDF has no pages")
            
            # Try to read first page (verify structure)
            first_page = reader.pages[0]
            _ = first_page.extract_text()  # Will raise error if corrupted
            
            return True, ""
        
        except Exception as e:
            raise ValueError(f"Invalid PDF structure: {str(e)}")
    
    def validate_image(self, file_content: bytes) -> Tuple[bool, str]:
        """
        Validate image to ensure it can be decoded and has reasonable dimensions.
        
        Args:
            file_content: Raw image bytes
        
        Returns:
            Tuple of (is_valid: bool, error_message: str)
        
        Raises:
            ValueError: If image is invalid
        """
        try:
            # Create file-like object from bytes
            image_file = io.BytesIO(file_content)
            
            # Try to open and verify image using Pillow
            with Image.open(image_file) as img:
                # Verify image can be loaded (will raise error if corrupted)
                img.verify()
                
                # Re-open for dimension check (verify() invalidates image)
                image_file.seek(0)
                with Image.open(image_file) as img2:
                    width, height = img2.size
                    
                    # Check dimensions (prevent decompression bombs)
                    if width > self.MAX_IMAGE_WIDTH or height > self.MAX_IMAGE_HEIGHT:
                        raise ValueError(
                            f"Image dimensions {width}x{height} exceed maximum "
                            f"{self.MAX_IMAGE_WIDTH}x{self.MAX_IMAGE_HEIGHT}"
                        )
            
            return True, ""
        
        except Exception as e:
            raise ValueError(f"Invalid image: {str(e)}")
    
    def validate_resume(
        self, 
        file_content: bytes, 
        filename: str, 
        content_type: str
    ) -> Tuple[str, str]:
        """
        Comprehensive resume validation.
        
        Args:
            file_content: Raw file bytes
            filename: Original filename
            content_type: Claimed content type
        
        Returns:
            Tuple of (sanitized_filename: str, actual_mime_type: str)
        
        Raises:
            ValueError: If validation fails
        """
        # Detect actual MIME type first (before any other validation)
        actual_mime_type = self._get_mime_type(file_content)
        
        # Validate file type based on actual MIME type
        self.validate_file_type(file_content, 'resume', content_type)
        
        # Validate file size
        self.validate_file_size(len(file_content), 'resume')
        
        # Sanitize filename
        sanitized_filename = self.sanitize_filename(filename)
        
        # Validate PDF structure (if actually a PDF based on detected MIME type)
        if actual_mime_type == 'application/pdf':
            self.validate_pdf_structure(file_content, actual_mime_type)
        
        return sanitized_filename, actual_mime_type
    
    def validate_logo(
        self, 
        file_content: bytes, 
        filename: str, 
        content_type: str
    ) -> Tuple[str, str]:
        """
        Comprehensive logo/image validation.
        
        Args:
            file_content: Raw file bytes
            filename: Original filename
            content_type: Claimed content type
        
        Returns:
            Tuple of (sanitized_filename: str, actual_mime_type: str)
        
        Raises:
            ValueError: If validation fails
        """
        # Validate file type
        self.validate_file_type(file_content, 'logo', content_type)
        
        # Validate file size
        self.validate_file_size(len(file_content), 'logo')
        
        # Sanitize filename
        sanitized_filename = self.sanitize_filename(filename)
        
        # Validate image structure
        self.validate_image(file_content)
        
        # Detect actual MIME type
        actual_mime_type = self._get_mime_type(file_content)
        
        return sanitized_filename, actual_mime_type
    
    async def scan_for_virus(self, file_path: str) -> Tuple[bool, str]:
        """
        Scan file for viruses using ClamAV (optional, defer to post-MVP).
        
        This requires ClamAV daemon to be running.
        Implementation deferred to post-MVP phase.
        
        Args:
            file_path: Path to file to scan
        
        Returns:
            Tuple of (is_clean: bool, scan_result: str)
        """
        # TODO: Implement ClamAV integration in post-MVP
        # This requires:
        # 1. ClamAV daemon running in Docker Compose
        # 2. pyclamd or clamd Python library
        # 3. Socket/TCP connection to ClamAV daemon
        
        # For now, return True (no virus scanning)
        return True, "Virus scanning not yet implemented"

