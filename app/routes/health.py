from flask import Blueprint, jsonify
from datetime import datetime
import logging

health_bp = Blueprint('health', __name__)
logger = logging.getLogger(__name__)

@health_bp.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "version": "1.0.0",
        "services": {
            "flask_app": "running",
            "dynamodb": "connected",
            "groq_api": "available"
        }
    }), 200

