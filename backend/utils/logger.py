"""
AegisMTD Logger Utility
Centralized logging configuration and utilities
"""

import logging
import logging.handlers
import os
import json
from datetime import datetime
from typing import Dict, Any, Optional

class AegisLogger:
    """Centralized logger for AegisMTD platform"""
    
    def __init__(self, name: str = 'aegis', log_level: str = 'INFO'):
        self.name = name
        self.log_level = getattr(logging, log_level.upper(), logging.INFO)
        self.logger = self._setup_logger()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logger with file and console handlers"""
        
        # Create logger
        logger = logging.getLogger(self.name)
        logger.setLevel(self.log_level)
        
        # Prevent duplicate handlers
        if logger.handlers:
            return logger
        
        # Create logs directory
        log_dir = 'logs'
        os.makedirs(log_dir, exist_ok=True)
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
        )
        
        simple_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        
        # File handler for all logs
        file_handler = logging.handlers.RotatingFileHandler(
            os.path.join(log_dir, f'{self.name}.log'),
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        
        # File handler for errors only
        error_handler = logging.handlers.RotatingFileHandler(
            os.path.join(log_dir, f'{self.name}_errors.log'),
            maxBytes=5*1024*1024,  # 5MB
            backupCount=3
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(self.log_level)
        console_handler.setFormatter(simple_formatter)
        
        # Add handlers to logger
        logger.addHandler(file_handler)
        logger.addHandler(error_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    def debug(self, message: str, extra: Dict[str, Any] = None):
        """Log debug message"""
        self._log_with_extra(logging.DEBUG, message, extra)
    
    def info(self, message: str, extra: Dict[str, Any] = None):
        """Log info message"""
        self._log_with_extra(logging.INFO, message, extra)
    
    def warning(self, message: str, extra: Dict[str, Any] = None):
        """Log warning message"""
        self._log_with_extra(logging.WARNING, message, extra)
    
    def error(self, message: str, extra: Dict[str, Any] = None, exc_info: bool = False):
        """Log error message"""
        self._log_with_extra(logging.ERROR, message, extra, exc_info)
    
    def critical(self, message: str, extra: Dict[str, Any] = None, exc_info: bool = False):
        """Log critical message"""
        self._log_with_extra(logging.CRITICAL, message, extra, exc_info)
    
    def _log_with_extra(self, level: int, message: str, extra: Dict[str, Any] = None, exc_info: bool = False):
        """Log message with extra context"""
        if extra:
            # Add extra context to message
            extra_str = json.dumps(extra, default=str)
            message = f"{message} | Extra: {extra_str}"
        
        self.logger.log(level, message, exc_info=exc_info)
    
    def log_security_event(self, event_type: str, source_ip: str, details: Dict[str, Any]):
        """Log security-specific events"""
        security_message = f"SECURITY_EVENT: {event_type} from {source_ip}"
        self.info(security_message, {
            'event_type': event_type,
            'source_ip': source_ip,
            'timestamp': datetime.now().isoformat(),
            'details': details
        })
    
    def log_attack(self, attack_type: str, source_ip: str, severity: str, details: Dict[str, Any]):
        """Log attack events"""
        attack_message = f"ATTACK: {attack_type} from {source_ip} - Severity: {severity}"
        
        if severity in ['HIGH', 'CRITICAL']:
            self.error(attack_message, {
                'attack_type': attack_type,
                'source_ip': source_ip,
                'severity': severity,
                'timestamp': datetime.now().isoformat(),
                'details': details
            })
        else:
            self.warning(attack_message, {
                'attack_type': attack_type,
                'source_ip': source_ip,
                'severity': severity,
                'timestamp': datetime.now().isoformat(),
                'details': details
            })
    
    def log_honeypot_interaction(self, honeypot_type: str, source_ip: str, interaction_data: Dict[str, Any]):
        """Log honeypot interactions"""
        honeypot_message = f"HONEYPOT: {honeypot_type} interaction from {source_ip}"
        self.info(honeypot_message, {
            'honeypot_type': honeypot_type,
            'source_ip': source_ip,
            'timestamp': datetime.now().isoformat(),
            'interaction_data': interaction_data
        })
    
    def log_incident(self, incident_id: str, action: str, details: Dict[str, Any]):
        """Log incident-related events"""
        incident_message = f"INCIDENT: {action} for incident {incident_id}"
        self.info(incident_message, {
            'incident_id': incident_id,
            'action': action,
            'timestamp': datetime.now().isoformat(),
            'details': details
        })
    
    def log_system_event(self, component: str, event: str, details: Dict[str, Any]):
        """Log system events"""
        system_message = f"SYSTEM: {component} - {event}"
        self.info(system_message, {
            'component': component,
            'event': event,
            'timestamp': datetime.now().isoformat(),
            'details': details
        })
    
    def log_api_request(self, method: str, endpoint: str, source_ip: str, status_code: int, response_time: float):
        """Log API requests"""
        api_message = f"API: {method} {endpoint} from {source_ip} - {status_code} ({response_time:.3f}s)"
        
        if status_code >= 400:
            self.warning(api_message, {
                'method': method,
                'endpoint': endpoint,
                'source_ip': source_ip,
                'status_code': status_code,
                'response_time': response_time,
                'timestamp': datetime.now().isoformat()
            })
        else:
            self.debug(api_message, {
                'method': method,
                'endpoint': endpoint,
                'source_ip': source_ip,
                'status_code': status_code,
                'response_time': response_time,
                'timestamp': datetime.now().isoformat()
            })

class SecurityLogger(AegisLogger):
    """Specialized logger for security events"""
    
    def __init__(self):
        super().__init__('aegis_security', 'INFO')
        self._setup_security_handler()
    
    def _setup_security_handler(self):
        """Setup additional security-specific log handler"""
        log_dir = 'logs'
        os.makedirs(log_dir, exist_ok=True)
        
        # Security events handler
        security_handler = logging.handlers.RotatingFileHandler(
            os.path.join(log_dir, 'security_events.log'),
            maxBytes=20*1024*1024,  # 20MB
            backupCount=10
        )
        security_handler.setLevel(logging.INFO)
        
        # JSON formatter for security events
        security_formatter = logging.Formatter(
            '%(asctime)s - SECURITY - %(message)s'
        )
        security_handler.setFormatter(security_formatter)
        
        self.logger.addHandler(security_handler)

class AuditLogger(AegisLogger):
    """Specialized logger for audit events"""
    
    def __init__(self):
        super().__init__('aegis_audit', 'INFO')
        self._setup_audit_handler()
    
    def _setup_audit_handler(self):
        """Setup audit-specific log handler"""
        log_dir = 'logs'
        os.makedirs(log_dir, exist_ok=True)
        
        # Audit events handler (never rotated for compliance)
        audit_handler = logging.FileHandler(
            os.path.join(log_dir, 'audit.log')
        )
        audit_handler.setLevel(logging.INFO)
        
        # Detailed formatter for audit events
        audit_formatter = logging.Formatter(
            '%(asctime)s - AUDIT - %(message)s'
        )
        audit_handler.setFormatter(audit_formatter)
        
        self.logger.addHandler(audit_handler)
    
    def log_user_action(self, user: str, action: str, resource: str, result: str, details: Dict[str, Any] = None):
        """Log user actions for audit purposes"""
        audit_message = f"USER_ACTION: {user} {action} {resource} - {result}"
        self.info(audit_message, {
            'user': user,
            'action': action,
            'resource': resource,
            'result': result,
            'timestamp': datetime.now().isoformat(),
            'details': details or {}
        })
    
    def log_configuration_change(self, user: str, component: str, old_value: Any, new_value: Any):
        """Log configuration changes"""
        config_message = f"CONFIG_CHANGE: {user} changed {component}"
        self.info(config_message, {
            'user': user,
            'component': component,
            'old_value': str(old_value),
            'new_value': str(new_value),
            'timestamp': datetime.now().isoformat()
        })
    
    def log_access_attempt(self, user: str, resource: str, success: bool, source_ip: str):
        """Log access attempts"""
        access_message = f"ACCESS_ATTEMPT: {user} -> {resource} from {source_ip} - {'SUCCESS' if success else 'FAILED'}"
        self.info(access_message, {
            'user': user,
            'resource': resource,
            'success': success,
            'source_ip': source_ip,
            'timestamp': datetime.now().isoformat()
        })

# Global logger instances
main_logger = AegisLogger('aegis_main')
security_logger = SecurityLogger()
audit_logger = AuditLogger()

def get_logger(name: str = 'aegis') -> AegisLogger:
    """Get logger instance"""
    return AegisLogger(name)

def setup_request_logging(app):
    """Setup Flask request logging"""
    
    @app.before_request
    def log_request_info():
        from flask import request
        import time
        request.start_time = time.time()
    
    @app.after_request
    def log_request_result(response):
        from flask import request
        import time
        
        if hasattr(request, 'start_time'):
            response_time = time.time() - request.start_time
            
            main_logger.log_api_request(
                method=request.method,
                endpoint=request.endpoint or request.path,
                source_ip=request.remote_addr,
                status_code=response.status_code,
                response_time=response_time
            )
        
        return response
    
    return app