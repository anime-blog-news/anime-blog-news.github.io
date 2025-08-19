from flask import Blueprint, jsonify, current_app
from src.services.autoposter import AutoPoster

autoposter_bp = Blueprint('autoposter', __name__)

# Global autoposter instance
autoposter = AutoPoster()

@autoposter_bp.route('/autoposter/run', methods=['POST'])
def run_autoposter():
    """Manually trigger the autoposter"""
    try:
        autoposter.init_app(current_app)
        result = autoposter.run_autoposter()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@autoposter_bp.route('/autoposter/status', methods=['GET'])
def get_autoposter_status():
    """Get autoposter status"""
    try:
        status = autoposter.get_status()
        return jsonify(status)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@autoposter_bp.route('/autoposter/sample', methods=['POST'])
def create_sample_posts():
    """Create sample posts for testing"""
    try:
        autoposter.init_app(current_app)
        result = autoposter.create_sample_posts()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def init_autoposter(app):
    """Initialize autoposter with app"""
    autoposter.init_app(app)
    return autoposter

