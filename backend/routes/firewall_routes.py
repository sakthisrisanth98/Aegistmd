"""
AegisMTD Firewall Routes
API endpoints for firewall management
"""

from flask import Blueprint, jsonify, request, current_app
from datetime import datetime

firewall_bp = Blueprint('firewall', __name__)

@firewall_bp.route('/blocked-ips', methods=['GET'])
def get_blocked_ips():
    """Get list of blocked IP addresses"""
    try:
        firewall_manager = current_app.firewall_manager
        blocked_ips = firewall_manager.get_blocked_ips()
        
        return jsonify({
            'blocked_ips': blocked_ips,
            'count': len(blocked_ips),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@firewall_bp.route('/block', methods=['POST'])
def block_ip():
    """Block an IP address"""
    try:
        data = request.get_json()
        if not data or 'ip' not in data:
            return jsonify({'error': 'IP address required'}), 400
        
        ip = data['ip']
        reason = data.get('reason', 'Manual block')
        block_type = data.get('type', 'temporary')
        
        firewall_manager = current_app.firewall_manager
        success = firewall_manager.block_ip(ip, block_type, reason)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'IP {ip} blocked successfully',
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({'error': 'Failed to block IP'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@firewall_bp.route('/unblock', methods=['POST'])
def unblock_ip():
    """Unblock an IP address"""
    try:
        data = request.get_json()
        if not data or 'ip' not in data:
            return jsonify({'error': 'IP address required'}), 400
        
        ip = data['ip']
        firewall_manager = current_app.firewall_manager
        success = firewall_manager.unblock_ip(ip)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'IP {ip} unblocked successfully',
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({'error': 'Failed to unblock IP'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@firewall_bp.route('/stats', methods=['GET'])
def get_firewall_stats():
    """Get firewall statistics"""
    try:
        firewall_manager = current_app.firewall_manager
        stats = firewall_manager.get_firewall_stats()
        
        return jsonify({
            'stats': stats,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500