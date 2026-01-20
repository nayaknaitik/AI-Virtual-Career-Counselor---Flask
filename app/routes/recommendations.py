from flask import Blueprint, request, session, jsonify
from app.services.groq_service import GroqService
from app.services.dynamodb_service import DynamoDBService
from app.services.validation import validate_learning_style, validate_budget_preference
from app.models.user import User
from functools import wraps
import logging

recommendations_bp = Blueprint('recommendations', __name__)
logger = logging.getLogger(__name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"success": False, "error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function

@recommendations_bp.route('/generate_recommendations', methods=['POST'])
@login_required
def generate_recommendations():
    """Generate course recommendations via AI"""
    try:
        data = request.get_json()
        current_skills = data.get('current_skills', [])
        target_role = data.get('target_role', '').strip()
        learning_style = data.get('learning_style', 'Hands-on')
        time_availability = data.get('time_availability_hours_per_week', 10)
        budget_preference = data.get('budget_preference', 'Mixed')
        
        if not target_role:
            return jsonify({"success": False, "error": "Target role is required"}), 400
        
        if not validate_learning_style(learning_style):
            return jsonify({"success": False, "error": "Invalid learning style"}), 400
        
        if not validate_budget_preference(budget_preference):
            return jsonify({"success": False, "error": "Budget preference must be one of: Free, Paid, Mixed"}), 400
        
        # Call Groq API
        groq = GroqService()
        result = groq.generate_course_recommendations(
            current_skills,
            target_role,
            learning_style,
            time_availability,
            budget_preference
        )
        
        if not result['success']:
            return jsonify(result), 503
        
        # Save recommendation to DynamoDB
        recommendation_data = User.create_recommendation_data(
            session['user_id'],
            'courses',
            target_role,
            result['data']
        )
        
        db = DynamoDBService()
        db.save_recommendation(recommendation_data)
        
        response_data = {
            "success": True,
            "target_role": target_role,
            "recommendation_id": recommendation_data['recommendation_id']
        }
        response_data.update(result['data'])
        
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"Course recommendations error: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

@recommendations_bp.route('/save_recommendation', methods=['POST'])
@login_required
def save_recommendation():
    """Save recommendation to user profile"""
    try:
        data = request.get_json()
        recommendation_id = data.get('recommendation_id')
        
        if not recommendation_id:
            return jsonify({"success": False, "error": "Recommendation ID required"}), 400
        
        db = DynamoDBService()
        
        # Verify ownership
        recommendation = db.get_recommendation_by_id(session['user_id'], recommendation_id)
        if not recommendation:
            return jsonify({"success": False, "error": "Recommendation not found"}), 404
        
        # Update saved status
        db.update_recommendation_saved_status(session['user_id'], recommendation_id, True)
        
        # Get count of saved items
        saved_items = db.get_saved_recommendations(session['user_id'])
        saved_count = len([item for item in saved_items if item.get('is_saved', False)])
        
        return jsonify({
            "success": True,
            "message": "Recommendation saved successfully",
            "saved_count": saved_count
        }), 200
        
    except Exception as e:
        logger.error(f"Save recommendation error: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

@recommendations_bp.route('/get_saved_items', methods=['GET'])
@login_required
def get_saved_items():
    """Retrieve saved recommendations"""
    try:
        recommendation_type = request.args.get('type')
        limit = int(request.args.get('limit', 10))
        
        if limit > 50:
            limit = 50
        
        db = DynamoDBService()
        saved_items = db.get_saved_recommendations(session['user_id'], limit)
        
        # Filter by type if specified
        if recommendation_type:
            saved_items = [item for item in saved_items if item.get('recommendation_type') == recommendation_type]
        
        # Format response
        formatted_items = []
        for item in saved_items:
            formatted_items.append({
                "recommendation_id": item['recommendation_id'],
                "type": item.get('recommendation_type'),
                "career_name": item.get('career_name'),
                "saved_at": item.get('created_at'),
                "created_at": item.get('created_at'),
                "is_saved": item.get('is_saved', False),
                "summary": f"Recommendation for {item.get('career_name', 'N/A')}"
            })
        
        return jsonify({
            "success": True,
            "saved_items": formatted_items,
            "total_count": len(saved_items),
            "filtered_count": len(formatted_items)
        }), 200
        
    except Exception as e:
        logger.error(f"Get saved items error: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

