"""
AegisMTD Attack Routes
API endpoints for attack data
"""

from flask import Blueprint, jsonify, current_app
from datetime import datetime

attack_bp = Blueprint('attacks', __name__)

@attack_bp.route('/', methods=['GET'])
def get_attacks():
    """Get list of attacks"""
    try:
        db = current_app.db
        mode_controller = current_app.mode_controller
        
        current_mode = mode_controller.get_current_mode()
        
        if current_mode == 'demo':
            attacks = db.get_attacks(mode='demo', limit=100)
        else:
            attacks = db.get_attacks(limit=100)
            attacks = [a for a in attacks if a.get('mode') != 'demo']
        
        return jsonify({
            'attacks': attacks,
            'count': len(attacks),
            'mode': current_mode,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@attack_bp.route('/recent', methods=['GET'])
def get_recent_attacks():
    """Get recent attacks"""
    try:
        db = current_app.db
        mode_controller = current_app.mode_controller
        
        current_mode = mode_controller.get_current_mode()
        
        if current_mode == 'demo':
            attacks = db.get_attacks(mode='demo', limit=20)
        else:
            attacks = db.get_attacks(limit=20)
            attacks = [a for a in attacks if a.get('mode') != 'demo']
        
        return jsonify({
            'recent_attacks': attacks,
            'count': len(attacks),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500