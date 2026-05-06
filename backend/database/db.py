"""
Database connection and initialization
"""
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine, text
import os

# Initialize SQLAlchemy
db = SQLAlchemy()

def init_database(app):
    """Initialize database with Flask app"""
    db.init_app(app)
    
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        
        # Initialize default settings if needed
        from .models import Settings
        
        settings = Settings.query.first()
        if not settings:
            default_settings = Settings(
                current_mode='demo',
                demo_enabled=True,
                real_mode_enabled=True,
                live_updates_enabled=True,
                deception_enabled=True,
                firewall_enabled=True,
                mtd_enabled=True
            )
            db.session.add(default_settings)
            db.session.commit()
            
def get_db_connection():
    """Get database connection"""
    return db

def execute_query(query, params=None):
    """Execute raw SQL query"""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result
    except Exception as e:
        db.session.rollback()
        raise e

def close_db_connection():
    """Close database connection"""
    db.session.close()