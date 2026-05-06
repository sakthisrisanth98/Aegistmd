"""
AegisMTD Dashboard Routes
API endpoints for dashboard data
"""

from flask import Blueprint, jsonify, current_app
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/summary', methods=['GET'])
@dashboard_bp.route('/dashboard/summary', methods=['GET'])
def get_dashboard_summary():
    """Get dashboard summary data"""
    try:
        db = current_app.db
        mode_controller = current_app.mode_controller
        
        # Get current mode stats
        stats = mode_controller.get_mode_statistics()
        
        summary = {
            'platform': 'AegisMTD',
            'mode': mode_controller.get_current_mode(),
            'active_threats': stats.get('total_attacks', 0),
            'blocked_ips': stats.get('blocked_ips', 0),
            'mutations': stats.get('mutations', 0),
            'honeypot_hits': stats.get('honeypot_sessions', 0),
            'risk_score': min(stats.get('total_attacks', 0) * 2, 100),
            'threat_level': 'HIGH' if stats.get('total_attacks', 0) > 50 else 'MEDIUM' if stats.get('total_attacks', 0) > 20 else 'LOW',
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(summary)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/stats', methods=['GET'])
def get_dashboard_stats():
    """Get detailed dashboard statistics"""
    try:
        db = current_app.db
        stats = db.get_dashboard_stats()
        
        return jsonify({
            'stats': stats,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/dashboard/honeypot-sessions', methods=['GET'])
@dashboard_bp.route('/honeypot/sessions', methods=['GET'])
def get_honeypot_sessions():
    """Get honeypot sessions"""
    try:
        db = current_app.db
        mode_controller = current_app.mode_controller
        current_mode = mode_controller.get_current_mode()
        sessions = db.get_honeypot_sessions(limit=20, mode=current_mode)
        return jsonify(sessions)
    except Exception as e:
        print(f"Error getting honeypot sessions: {e}")
        return jsonify([])

@dashboard_bp.route('/dashboard/top-attackers', methods=['GET'])
def get_top_attackers():
    """Get top attackers"""
    try:
        db = current_app.db
        stats = db.get_dashboard_stats()
        return jsonify({
            'top_threats': stats.get('top_attackers', []),
            'total_threats': stats.get('total_attacks', 0)
        })
    except Exception as e:
        print(f"Error getting top attackers: {e}")
        return jsonify({'top_threats': [], 'total_threats': 0})

@dashboard_bp.route('/firewall/blocked', methods=['GET'])
@dashboard_bp.route('/blocked-ips', methods=['GET'])
def get_blocked_ips():
    """Get blocked IPs"""
    try:
        db = current_app.db
        mode_controller = current_app.mode_controller
        current_mode = mode_controller.get_current_mode()
        blocked_ips = db.get_blocked_ips(active_only=True, mode=current_mode)
        return jsonify(blocked_ips)
    except Exception as e:
        print(f"Error getting blocked IPs: {e}")
        return jsonify([])
