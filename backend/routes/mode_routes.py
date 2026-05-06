"""
AegisMTD Mode Management Routes
"""

from flask import Blueprint, jsonify, request, current_app
from datetime import datetime

mode_bp = Blueprint('mode', __name__)

@mode_bp.route('/', methods=['GET'])
def get_mode():
    """Get current mode information"""
    try:
        mode_controller = current_app.mode_controller
        
        return jsonify({
            'current_mode': mode_controller.get_current_mode(),
            'mode_info': mode_controller.get_mode_info(),
            'available_modes': ['demo', 'real'],
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@mode_bp.route('/', methods=['POST'])
def switch_mode():
    """Switch between demo and real modes"""
    try:
        data = request.get_json()
        if not data or 'mode' not in data:
            return jsonify({'error': 'Mode parameter required'}), 400
        
        new_mode = data['mode']
        mode_controller = current_app.mode_controller
        
        result = mode_controller.switch_mode(new_mode)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@mode_bp.route('/settings', methods=['GET'])
def get_settings():
    """Get platform settings"""
    try:
        db = current_app.db
        settings = db.get_settings()
        
        return jsonify({
            'settings': settings,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@mode_bp.route('/settings', methods=['POST'])
def update_settings():
    """Update platform settings"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Settings data required'}), 400
        
        db = current_app.db
        success = db.update_settings(**data)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Settings updated',
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({'error': 'Failed to update settings'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@mode_bp.route('/demo/initialize', methods=['POST'])
def initialize_demo():
    """Initialize demo mode with sample data"""
    try:
        mode_controller = current_app.mode_controller
        
        if not mode_controller.is_demo_mode():
            return jsonify({
                'error': 'Demo initialization only available in demo mode'
            }), 400
        
        demo_simulator = current_app.demo_simulator
        counts = demo_simulator.initialize_demo_data()
        
        return jsonify({
            'success': True,
            'message': 'Demo mode initialized with sample data',
            'data': counts,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500