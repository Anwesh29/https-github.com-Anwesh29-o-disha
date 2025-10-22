"""
Custom Validators for Input Sanitization and Validation

Provides utility functions for:
- HTML sanitization (XSS prevention)
- URL validation
- Filename sanitization (path traversal prevention)
- SQL injection pattern detection
- Common password checking
"""
import re
import os
from typing import List, Optional
from urllib.parse import urlparse
import bleach


# Top 100 most common passwords (subset of top 10,000 for MVP)
COMMON_PASSWORDS = {
    "password", "123456", "123456789", "12345678", "12345", "1234567",
    "password1", "1234567890", "abc123", "qwerty", "111111", "123123",
    "password123", "1234", "admin", "letmein", "welcome", "monkey",
    "dragon", "master", "sunshine", "princess", "login", "admin123",
    "solo", "1q2w3e4r", "passw0rd", "starwars", "qwertyuiop", "123321",
    "charlie", "aa123456", "donald", "password!", "qwerty123", "zxcvbnm",
    "121212", "bailey", "freedom", "shadow", "passw0rd!", "password1!",
    "trustno1", "jordan23", "baseball", "football", "superman", "batman",
    "iloveyou", "welcome1", "monkey123", "dragon123", "master123",
    "654321", "666666", "!@#$%^&*", "password12", "password@1", "admin1",
    "root", "toor", "pass", "test", "guest", "oracle", "mysql", "user",
    "changeme", "newpass", "secret", "default", "temp", "demo", "qweasd",
    "qweasdzxc", "asdfgh", "asdfghjkl", "zxcvbn", "1qaz2wsx", "mypass",
    "mypassword", "pass123", "pass1234", "administrator", "Administrator",
    "Password", "Password1", "Password123", "P@ssw0rd", "P@ssword",
    "welcome123", "password@123", "password#123", "admin@123", "root123"
}


# SQL injection patterns (defense in depth - SQLAlchemy ORM already prevents injection)
SQL_INJECTION_PATTERNS = [
    r"('|(\\'))",  # Single quotes
    r"(--)|(;)",   # SQL comments
    r"\b(union|select|insert|update|delete|drop|create|alter|exec|execute)\b",  # SQL keywords
    r"\b(or|and)\b.*=.*",  # Conditional injection patterns
]


def sanitize_html(text: str, allowed_tags: Optional[List[str]] = None) -> str:
    """
    Sanitize HTML to prevent XSS attacks.
    
    Args:
        text: Input text that may contain HTML
        allowed_tags: List of allowed HTML tags (default: safe formatting tags)
    
    Returns:
        Sanitized text with dangerous HTML removed
    
    Example:
        >>> sanitize_html('<script>alert("XSS")</script><b>Hello</b>')
        '<b>Hello</b>'
    """
    if not text:
        return text
    
    # Default allowed tags (safe formatting only)
    if allowed_tags is None:
        allowed_tags = ['b', 'i', 'em', 'strong', 'a', 'p', 'br', 'ul', 'ol', 'li']
    
    # Allowed attributes (only href for links)
    allowed_attributes = {
        'a': ['href', 'title'],
    }
    
    # Allowed protocols for links (no javascript:, data:, file:)
    allowed_protocols = ['http', 'https', 'mailto']
    
    # Clean HTML using bleach
    cleaned = bleach.clean(
        text,
        tags=allowed_tags,
        attributes=allowed_attributes,
        protocols=allowed_protocols,
        strip=True  # Strip disallowed tags instead of escaping
    )
    
    return cleaned


def validate_url(url: str, allowed_domains: Optional[List[str]] = None) -> str:
    """
    Validate URL format and check against allowed domains.
    
    Args:
        url: URL to validate
        allowed_domains: Optional whitelist of allowed domains
    
    Returns:
        Validated URL
    
    Raises:
        ValueError: If URL is invalid or not in allowed domains
    
    Example:
        >>> validate_url('https://github.com/user', ['github.com', 'linkedin.com'])
        'https://github.com/user'
    """
    if not url:
        raise ValueError("URL cannot be empty")
    
    try:
        parsed = urlparse(url)
        
        # Check scheme (only http, https allowed)
        if parsed.scheme not in ['http', 'https']:
            raise ValueError(
                f"Invalid URL scheme: {parsed.scheme}. Only http and https are allowed."
            )
        
        # Check if domain is in whitelist (if provided)
        if allowed_domains:
            domain = parsed.netloc.lower()
            # Remove www. prefix for comparison
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # Check if domain matches any allowed domain
            if not any(domain == allowed_domain.lower() or 
                      domain.endswith('.' + allowed_domain.lower()) 
                      for allowed_domain in allowed_domains):
                raise ValueError(
                    f"Domain {parsed.netloc} not in allowed domains: {allowed_domains}"
                )
        
        return url
    except Exception as e:
        raise ValueError(f"Invalid URL: {str(e)}")


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and special character attacks.
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename safe for filesystem operations
    
    Example:
        >>> sanitize_filename('../../etc/passwd')
        'etc_passwd'
        >>> sanitize_filename('test<script>.pdf')
        'testscript.pdf'
    """
    if not filename:
        raise ValueError("Filename cannot be empty")
    
    # Remove path separators (prevent path traversal)
    filename = filename.replace('/', '_').replace('\\', '_')
    
    # Remove path traversal patterns
    filename = filename.replace('..', '')
    
    # Remove null bytes and control characters
    filename = ''.join(char for char in filename if ord(char) >= 32)
    
    # Remove special characters except: - _ . (and alphanumeric)
    filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
    
    # Limit length to 255 characters (filesystem limit)
    if len(filename) > 255:
        # Preserve extension
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext
    
    # Ensure filename is not empty after sanitization
    if not filename or filename == '.':
        raise ValueError("Filename is invalid after sanitization")
    
    return filename


def validate_no_sql_injection(text: str) -> str:
    """
    Check for SQL injection patterns (defense in depth).
    
    Note: SQLAlchemy ORM already prevents SQL injection through parameterized queries.
    This is an additional layer of defense for extra security.
    
    Args:
        text: Input text to validate
    
    Returns:
        Input text if no suspicious patterns detected
    
    Raises:
        ValueError: If SQL injection patterns detected
    """
    if not text:
        return text
    
    # Check against SQL injection patterns (case-insensitive)
    text_lower = text.lower()
    
    for pattern in SQL_INJECTION_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            raise ValueError(
                "Input contains suspicious SQL patterns. Please use only alphanumeric characters."
            )
    
    return text


def check_common_password(password: str) -> bool:
    """
    Check if password is in the list of common passwords.
    
    Args:
        password: Password to check
    
    Returns:
        True if password is common (weak), False if unique (strong)
    
    Example:
        >>> check_common_password('password123')
        True
        >>> check_common_password('Xk9$mP2@vL5!')
        False
    """
    if not password:
        return True  # Empty password is considered common/weak
    
    # Check against common passwords (case-insensitive)
    return password.lower() in COMMON_PASSWORDS


def has_sequential_characters(password: str, min_sequence_length: int = 3) -> bool:
    """
    Check if password contains sequential characters (abc, 123, etc.).
    
    Args:
        password: Password to check
        min_sequence_length: Minimum length of sequence to detect (default: 3)
    
    Returns:
        True if sequential characters found, False otherwise
    """
    if len(password) < min_sequence_length:
        return False
    
    # Check for alphabetic sequences (abc, xyz)
    for i in range(len(password) - min_sequence_length + 1):
        substring = password[i:i + min_sequence_length].lower()
        if substring.isalpha():
            # Check if characters are sequential
            if all(ord(substring[j+1]) - ord(substring[j]) == 1 
                   for j in range(len(substring) - 1)):
                return True
    
    # Check for numeric sequences (123, 789)
    for i in range(len(password) - min_sequence_length + 1):
        substring = password[i:i + min_sequence_length]
        if substring.isdigit():
            # Check if digits are sequential
            if all(int(substring[j+1]) - int(substring[j]) == 1 
                   for j in range(len(substring) - 1)):
                return True
    
    return False


def has_repeated_characters(password: str, min_repeat_length: int = 3) -> bool:
    """
    Check if password contains repeated characters (aaa, 111, etc.).
    
    Args:
        password: Password to check
        min_repeat_length: Minimum length of repetition to detect (default: 3)
    
    Returns:
        True if repeated characters found, False otherwise
    """
    if len(password) < min_repeat_length:
        return False
    
    for i in range(len(password) - min_repeat_length + 1):
        substring = password[i:i + min_repeat_length]
        if len(set(substring)) == 1:  # All characters are the same
            return True
    
    return False

