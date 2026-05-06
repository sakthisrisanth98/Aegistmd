"""
AegisMTD Incident Routes
API endpoints for incident management
"""

from flask import Blueprint, jsonify, request, current_app
from datetime import datetime

incident_bp = Blueprint('incidents', __name__)

@incident_bp.route('/', methods=['GET'])
def get_incidents():
    """Get list of incidents"""
    try:
        incident_manager = current_app.incident_manager
        incidents = incident_manager.get_active_incidents()
        
        return jsonify({
            'incidents': incidents,
            'count': len(incidents),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@incident_bp.route('/<incident_id>', methods=['GET'])
def get_incident(incident_id):
    """Get specific incident details"""
    try:
        incident_manager = current_app.incident_manager
        incident = incident_manager.get_incident(incident_id)
        
        if incident:
            return jsonify({
                'incident': incident,
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({'error': 'Incident not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@incident_bp.route('/stats', methods=['GET'])
def get_incident_stats():
    """Get incident statistics"""
    try:
        incident_manager = current_app.incident_manager
        stats = incident_manager.get_incident_stats()
        
        return jsonify({
            'stats': stats,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500