"""
AegisMTD Validators
Input validation and security check utilities
"""

import re
import ipaddress
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime
import json

class ValidationError(Exception):
    """Custom validation error"""
    pass

class SecurityValidator:
    """Security-focused input validation"""
    
    # Common attack patterns
    SQL_INJECTION_PATTERNS = [
        r"(\bunion\b.*\bselect\b)",
        r"(\bor\b.*=.*\bor\b)",
        r"('.*or.*'.*=.*')",
        r"(\bdrop\b.*\btable\b)",
        r"(\binsert\b.*\binto\b)",
        r"(\bdelete\b.*\bfrom\b)",
        r"(\bupdate\b.*\bset\b)",
        r"(--|\#|/\*)",
        r"(\bexec\b.*\()",
        r"(\bsp_\w+)",
        r"(\bxp_\w+)"
    ]
    
    XSS_PATTERNS = [
        r"<script[^>]*>",
        r"</script>",
        r"javascript:",
        r"on\w+\s*=",
        r"<iframe[^>]*>",
        r"document\.cookie",
        r"alert\s*\(",
        r"eval\s*\(",
        r"<object[^>]*>",
        r"<embed[^>]*>",
        r"<svg[^>]*onload"
    ]
    
    COMMAND_INJECTION_PATTERNS = [
        r";\s*(ls|dir|cat|type|rm|del)\b",
        r"\|\s*(ls|dir|cat|type|rm|del)\b",
        r"&&\s*(ls|dir|cat|type|rm|del)\b",
        r"`.*`",
        r"\$\(.*\)",
        r"nc\s+-",
        r"wget\s+",
        r"curl\s+",
        r"/bin/",
        r"cmd\.exe",
        r"powershell"
    ]
    
    PATH_TRAVERSAL_PATTERNS = [
        r"\.\.\/",
        r"\.\.\\",
        r"%2e%2e%2f",
        r"%2e%2e/",
        r"\/etc\/passwd",
        r"\/windows\/system32",
        r"\.\.%2f",
        r"..%5c"
    ]
    
    @classmethod
    def validate_ip_address(cls, ip: str, allow_private: bool = True) -> Dict[str, Any]:
        """Validate IP address"""
        result = {
            'valid': False,
            'ip': ip,
            'version': None,
            'is_private': False,
            'is_loopback': False,
            'errors': []
        }
        
        if not ip or not isinstance(ip, str):
            result['errors'].append('IP address is required and must be a string')
            return result
        
        try:
            ip_obj = ipaddress.ip_address(ip.strip())
            result['valid'] = True
            result['ip'] = str(ip_obj)
            result['version'] = ip_obj.version
            result['is_private'] = ip_obj.is_private
            result['is_loopback'] = ip_obj.is_loopback
            
            if not allow_private and ip_obj.is_private:
                result['valid'] = False
                result['errors'].append('Private IP addresses are not allowed')
            
        except ValueError as e:
            result['errors'].append(f'Invalid IP address format: {str(e)}')
        
        return result
    
    @classmethod
    def validate_port(cls, port: Union[int, str]) -> Dict[str, Any]:
        """Validate port number"""
        result = {
            'valid': False,
            'port': None,
            'errors': []
        }
        
        try:
            port_int = int(port)
            if 1 <= port_int <= 65535:
                result['valid'] = True
                result['port'] = port_int
            else:
                result['errors'].append('Port must be between 1 and 65535')
        except (ValueError, TypeError):
            result['errors'].append('Port must be a valid integer')
        
        return result
    
    @classmethod
    def validate_string_input(cls, text: str, max_length: int = 1000, 
                            allow_html: bool = False, 
                            check_injection: bool = True) -> Dict[str, Any]:
        """Validate string input for security issues"""
        result = {
            'valid': True,
            'sanitized': text,
            'threats_detected': [],
            'errors': []
        }
        
        if not isinstance(text, str):
            result['valid'] = False
            result['errors'].append('Input must be a string')
            return result
        
        # Length check
        if len(text) > max_length:
            result['valid'] = False
            result['errors'].append(f'Input exceeds maximum length of {max_length} characters')
        
        # Check for null bytes and control characters
        if '\x00' in text:
            result['valid'] = False
            result['errors'].append('Null bytes are not allowed')
            result['threats_detected'].append('null_byte_injection')
        
        # Remove or flag control characters
        control_chars = [char for char in text if ord(char) < 32 and char not in '\t\n\r']
        if control_chars:
            result['threats_detected'].append('control_characters')
            result['sanitized'] = ''.join(char for char in text if ord(char) >= 32 or char in '\t\n\r')
        
        if check_injection:
            # Check for SQL injection
            sql_threats = cls._check_sql_injection(text)
            if sql_threats:
                result['threats_detected'].extend(sql_threats)
                if not allow_html:  # More strict if HTML not allowed
                    result['valid'] = False
                    result['errors'].append('Potential SQL injection detected')
            
            # Check for XSS
            if not allow_html:
                xss_threats = cls._check_xss(text)
                if xss_threats:
                    result['threats_detected'].extend(xss_threats)
                    result['valid'] = False
                    result['errors'].append('HTML/JavaScript content not allowed')
            
            # Check for command injection
            cmd_threats = cls._check_command_injection(text)
            if cmd_threats:
                result['threats_detected'].extend(cmd_threats)
                result['valid'] = False
                result['errors'].append('Potential command injection detected')
            
            # Check for path traversal
            path_threats = cls._check_path_traversal(text)
            if path_threats:
                result['threats_detected'].extend(path_threats)
                result['valid'] = False
                result['errors'].append('Path traversal attempt detected')
        
        return result
    
    @classmethod
    def _check_sql_injection(cls, text: str) -> List[str]:
        """Check for SQL injection patterns"""
        threats = []
        text_lower = text.lower()
        
        for pattern in cls.SQL_INJECTION_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                threats.append(f'sql_injection_{pattern[:20]}')
        
        return threats
    
    @classmethod
    def _check_xss(cls, text: str) -> List[str]:
        """Check for XSS patterns"""
        threats = []
        text_lower = text.lower()
        
        for pattern in cls.XSS_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                threats.append(f'xss_{pattern[:20]}')
        
        return threats
    
    @classmethod
    def _check_command_injection(cls, text: str) -> List[str]:
        """Check for command injection patterns"""
        threats = []
        text_lower = text.lower()
        
        for pattern in cls.COMMAND_INJECTION_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                threats.append(f'command_injection_{pattern[:20]}')
        
        return threats
    
    @classmethod
    def _check_path_traversal(cls, text: str) -> List[str]:
        """Check for path traversal patterns"""
        threats = []
        text_lower = text.lower()
        
        for pattern in cls.PATH_TRAVERSAL_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                threats.append(f'path_traversal_{pattern[:20]}')
        
        return threats
    
    @classmethod
    def validate_json_input(cls, json_str: str, max_size: int = 10000) -> Dict[str, Any]:
        """Validate JSON input"""
        result = {
            'valid': False,
            'parsed': None,
            'errors': []
        }
        
        if not isinstance(json_str, str):
            result['errors'].append('JSON input must be a string')
            return result
        
        if len(json_str) > max_size:
            result['errors'].append(f'JSON input exceeds maximum size of {max_size} bytes')
            return result
        
        try:
            parsed = json.loads(json_str)
            result['valid'] = True
            result['parsed'] = parsed
        except json.JSONDecodeError as e:
            result['errors'].append(f'Invalid JSON format: {str(e)}')
        
        return result
    
    @classmethod
    def validate_filename(cls, filename: str) -> Dict[str, Any]:
        """Validate filename for security"""
        result = {
            'valid': True,
            'filename': filename,
            'errors': []
        }
        
        if not filename or not isinstance(filename, str):
            result['valid'] = False
            result['errors'].append('Filename is required and must be a string')
            return result
        
        # Check for path traversal
        if '..' in filename or '/' in filename or '\\' in filename:
            result['valid'] = False
            result['errors'].append('Path traversal characters not allowed in filename')
        
        # Check for null bytes
        if '\x00' in filename:
            result['valid'] = False
            result['errors'].append('Null bytes not allowed in filename')
        
        # Check for reserved characters
        reserved_chars = '<>:"|?*'
        if any(char in filename for char in reserved_chars):
            result['valid'] = False
            result['errors'].append('Reserved characters not allowed in filename')
        
        # Check length
        if len(filename) > 255:
            result['valid'] = False
            result['errors'].append('Filename too long (max 255 characters)')
        
        # Check for dangerous extensions
        dangerous_extensions = ['.exe', '.bat', '.cmd', '.com', '.pif', '.scr', '.vbs', '.js']
        if any(filename.lower().endswith(ext) for ext in dangerous_extensions):
            result['valid'] = False
            result['errors'].append('Potentially dangerous file extension')
        
        return result
    
    @classmethod
    def validate_email(cls, email: str) -> Dict[str, Any]:
        """Validate email address"""
        result = {
            'valid': False,
            'email': email,
            'errors': []
        }
        
        if not email or not isinstance(email, str):
            result['errors'].append('Email is required and must be a string')
            return result
        
        # Basic email regex
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if re.match(email_pattern, email):
            result['valid'] = True
            result['email'] = email.lower().strip()
        else:
            result['errors'].append('Invalid email format')
        
        # Additional security checks
        if len(email) > 254:  # RFC 5321 limit
            result['valid'] = False
            result['errors'].append('Email address too long')
        
        return result
    
    @classmethod
    def validate_url(cls, url: str, allowed_schemes: List[str] = None) -> Dict[str, Any]:
        """Validate URL"""
        result = {
            'valid': False,
            'url': url,
            'scheme': None,
            'errors': []
        }
        
        if not url or not isinstance(url, str):
            result['errors'].append('URL is required and must be a string')
            return result
        
        if allowed_schemes is None:
            allowed_schemes = ['http', 'https']
        
        # Basic URL validation
        url_pattern = r'^(https?|ftp)://[^\s/$.?#].[^\s]*$'
        
        if re.match(url_pattern, url, re.IGNORECASE):
            result['valid'] = True
            result['url'] = url.strip()
            
            # Extract scheme
            scheme = url.split('://')[0].lower()
            result['scheme'] = scheme
            
            if scheme not in allowed_schemes:
                result['valid'] = False
                result['errors'].append(f'URL scheme "{scheme}" not allowed')
        else:
            result['errors'].append('Invalid URL format')
        
        # Check for suspicious patterns
        suspicious_patterns = ['javascript:', 'data:', 'vbscript:', 'file:']
        if any(pattern in url.lower() for pattern in suspicious_patterns):
            result['valid'] = False
            result['errors'].append('Suspicious URL scheme detected')
        
        return result
    
    @classmethod
    def validate_datetime(cls, dt_str: str, format_str: str = None) -> Dict[str, Any]:
        """Validate datetime string"""
        result = {
            'valid': False,
            'datetime': None,
            'errors': []
        }
        
        if not dt_str or not isinstance(dt_str, str):
            result['errors'].append('Datetime is required and must be a string')
            return result
        
        formats_to_try = [
            format_str,
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%SZ',
            '%Y-%m-%d',
            '%d/%m/%Y',
            '%m/%d/%Y'
        ] if format_str else [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%SZ',
            '%Y-%m-%d',
            '%d/%m/%Y',
            '%m/%d/%Y'
        ]
        
        for fmt in formats_to_try:
            if fmt is None:
                continue
            try:
                parsed_dt = datetime.strptime(dt_str, fmt)
                result['valid'] = True
                result['datetime'] = parsed_dt
                break
            except ValueError:
                continue
        
        if not result['valid']:
            result['errors'].append('Invalid datetime format')
        
        return result

class InputSanitizer:
    """Input sanitization utilities"""
    
    @staticmethod
    def sanitize_string(text: str, max_length: int = 1000, 
                       remove_html: bool = True, 
                       remove_sql: bool = True) -> str:
        """Sanitize string input"""
        if not isinstance(text, str):
            return str(text)
        
        # Remove null bytes and control characters
        text = ''.join(char for char in text if ord(char) >= 32 or char in '\t\n\r')
        
        # Remove HTML tags if requested
        if remove_html:
            text = re.sub(r'<[^>]+>', '', text)
        
        # Remove common SQL injection patterns if requested
        if remove_sql:
            sql_patterns = [
                r'--.*$',  # SQL comments
                r'/\*.*?\*/',  # SQL block comments
                r'\bunion\b.*\bselect\b',  # UNION SELECT
                r'\bdrop\b.*\btable\b',  # DROP TABLE
            ]
            for pattern in sql_patterns:
                text = re.sub(pattern, '', text, flags=re.IGNORECASE | re.MULTILINE)
        
        # Truncate if too long
        if len(text) > max_length:
            text = text[:max_length]
        
        return text.strip()
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename"""
        if not isinstance(filename, str):
            filename = str(filename)
        
        # Remove path separators and dangerous characters
        filename = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', filename)
        
        # Remove leading/trailing dots and spaces
        filename = filename.strip('. ')
        
        # Ensure it's not empty
        if not filename:
            filename = 'unnamed_file'
        
        # Truncate if too long
        if len(filename) > 255:
            name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
            max_name_length = 255 - len(ext) - 1 if ext else 255
            filename = name[:max_name_length] + ('.' + ext if ext else '')
        
        return filename
    
    @staticmethod
    def escape_html(text: str) -> str:
        """Escape HTML characters"""
        if not isinstance(text, str):
            text = str(text)
        
        html_escape_table = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#x27;',
            '/': '&#x2F;',
        }
        
        return ''.join(html_escape_table.get(c, c) for c in text)
    
    @staticmethod
    def escape_sql(text: str) -> str:
        """Escape SQL characters"""
        if not isinstance(text, str):
            text = str(text)
        
        # Escape single quotes
        text = text.replace("'", "''")
        
        # Remove or escape other dangerous characters
        text = text.replace('\x00', '')  # Remove null bytes
        text = text.replace('\\', '\\\\')  # Escape backslashes
        
        return text

def validate_request_data(data: Dict[str, Any], schema: Dict[str, Dict]) -> Tuple[bool, Dict[str, Any], List[str]]:
    """Validate request data against schema"""
    errors = []
    validated_data = {}
    
    for field, rules in schema.items():
        value = data.get(field)
        
        # Check if required
        if rules.get('required', False) and (value is None or value == ''):
            errors.append(f'{field} is required')
            continue
        
        # Skip validation if field is not required and not provided
        if value is None or value == '':
            if 'default' in rules:
                validated_data[field] = rules['default']
            continue
        
        # Type validation
        expected_type = rules.get('type')
        if expected_type:
            if expected_type == 'string' and not isinstance(value, str):
                errors.append(f'{field} must be a string')
                continue
            elif expected_type == 'integer' and not isinstance(value, int):
                try:
                    value = int(value)
                except (ValueError, TypeError):
                    errors.append(f'{field} must be an integer')
                    continue
            elif expected_type == 'float' and not isinstance(value, (int, float)):
                try:
                    value = float(value)
                except (ValueError, TypeError):
                    errors.append(f'{field} must be a number')
                    continue
            elif expected_type == 'boolean' and not isinstance(value, bool):
                if isinstance(value, str):
                    value = value.lower() in ('true', '1', 'yes', 'on')
                else:
                    errors.append(f'{field} must be a boolean')
                    continue
        
        # Length validation for strings
        if isinstance(value, str):
            min_length = rules.get('min_length', 0)
            max_length = rules.get('max_length', 10000)
            
            if len(value) < min_length:
                errors.append(f'{field} must be at least {min_length} characters long')
                continue
            
            if len(value) > max_length:
                errors.append(f'{field} must be no more than {max_length} characters long')
                continue
        
        # Range validation for numbers
        if isinstance(value, (int, float)):
            min_value = rules.get('min_value')
            max_value = rules.get('max_value')
            
            if min_value is not None and value < min_value:
                errors.append(f'{field} must be at least {min_value}')
                continue
            
            if max_value is not None and value > max_value:
                errors.append(f'{field} must be no more than {max_value}')
                continue
        
        # Pattern validation for strings
        if isinstance(value, str) and 'pattern' in rules:
            if not re.match(rules['pattern'], value):
                errors.append(f'{field} format is invalid')
                continue
        
        # Custom validation
        if 'validator' in rules:
            validator_result = rules['validator'](value)
            if not validator_result.get('valid', True):
                errors.extend([f'{field}: {error}' for error in validator_result.get('errors', [])])
                continue
        
        validated_data[field] = value
    
    return len(errors) == 0, validated_data, errors