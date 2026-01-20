from flask import Blueprint, request, render_template, session, jsonify
from app.services.groq_service import GroqService
from app.services.dynamodb_service import DynamoDBService
from app.services.validation import validate_career_name, validate_experience_level
from app.models.user import User
from functools import wraps
import logging

counsel_bp = Blueprint('counsel', __name__)
logger = logging.getLogger(__name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"success": False, "error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function

@counsel_bp.route('/counsel', methods=['GET'])
@login_required
def counsel_page():
    """Career counseling interface page"""
    return render_template('counsel.html')

@counsel_bp.route('/generate_career_path', methods=['POST'])
@login_required
def generate_career_path():
    """Generate career path using AI"""
    try:
        data = request.get_json()
        career_name = data.get('career_name', '').strip()
        experience_level = data.get('experience_level', 'Beginner')
        time_horizon = data.get('time_horizon', '6 months')
        
        if not validate_career_name(career_name):
            return jsonify({"success": False, "error": "Invalid career name"}), 400
        
        if not validate_experience_level(experience_level):
            return jsonify({"success": False, "error": "Invalid experience level"}), 400
        
        # Call Groq API
        groq = GroqService()
        result = groq.generate_career_path(career_name, experience_level, time_horizon)
        
        if not result['success']:
            return jsonify(result), 503
        
        # Save recommendation to DynamoDB
        recommendation_data = User.create_recommendation_data(
            session['user_id'],
            'career_path',
            career_name,
            result['data']
        )
        
        db = DynamoDBService()
        db.save_recommendation(recommendation_data)
        
        response_data = {
            "success": True,
            "career_name": career_name,
            "recommendation_id": recommendation_data['recommendation_id']
        }
        response_data.update(result['data'])
        
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"Career path generation error: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

