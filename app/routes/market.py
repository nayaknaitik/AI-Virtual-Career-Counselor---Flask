from flask import Blueprint, request, session, jsonify
from app.services.groq_service import GroqService
from app.services.dynamodb_service import DynamoDBService
from app.models.user import User
from functools import wraps
import logging

market_bp = Blueprint('market', __name__)
logger = logging.getLogger(__name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"success": False, "error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function

@market_bp.route('/job_market_trends', methods=['POST'])
@login_required
def job_market_trends():
    """Get job market insights & analysis"""
    try:
        data = request.get_json()
        role = data.get('role', '').strip()
        region = data.get('region', 'India')
        experience_level = data.get('experience_level', 'Mid-level')
        
        if not role:
            return jsonify({"success": False, "error": "Role parameter is required"}), 400
        
        if experience_level not in ['Entry-level', 'Mid-level', 'Senior']:
            return jsonify({"success": False, "error": "Invalid experience level"}), 400
        
        # Call Groq API
        groq = GroqService()
        result = groq.generate_job_market_insights(role, region, experience_level)
        
        if not result['success']:
            return jsonify(result), 503
        
        # Save recommendation to DynamoDB
        recommendation_data = User.create_recommendation_data(
            session['user_id'],
            'market_trends',
            role,
            result['data']
        )
        
        db = DynamoDBService()
        db.save_recommendation(recommendation_data)
        
        response_data = {
            "success": True,
            "role": role,
            "region": region,
            "experience_level": experience_level,
            "report_id": recommendation_data['recommendation_id']
        }
        response_data.update(result['data'])
        
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"Job market trends error: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

