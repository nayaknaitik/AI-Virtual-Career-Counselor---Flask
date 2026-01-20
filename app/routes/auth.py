from flask import Blueprint, request, render_template, session, redirect, url_for, jsonify
from app.services.validation import validate_email, validate_password
from app.services.dynamodb_service import DynamoDBService
from app.models.user import User
from werkzeug.security import generate_password_hash, check_password_hash
import logging

auth_bp = Blueprint('auth', __name__)
logger = logging.getLogger(__name__)

@auth_bp.route('/', methods=['GET'])
def index():
    """Landing page"""
    return render_template('index.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration endpoint"""
    if request.method == 'GET':
        return render_template('register.html')
    
    try:
        data = request.get_json()
        
        # Validation
        if not data.get('name') or not data.get('email') or not data.get('password'):
            return jsonify({"success": False, "error": "Missing required fields"}), 400
        
        if not validate_email(data['email']):
            return jsonify({"success": False, "error": "Invalid email format"}), 400
        
        if not validate_password(data['password']):
            return jsonify({
                "success": False, 
                "error": "Password must be 8+ chars with uppercase, lowercase, number, and special char"
            }), 400
        
        if data['password'] != data.get('confirm_password'):
            return jsonify({"success": False, "error": "Passwords do not match"}), 400
        
        # Check if email already exists
        db = DynamoDBService()
        existing_user = db.get_user_by_email(data['email'])
        if existing_user:
            return jsonify({"success": False, "error": "Email already registered"}), 400
        
        # Create new user
        password_hash = generate_password_hash(data['password'])
        user_data = User.create_user_data(data['name'], data['email'], password_hash)
        
        db.create_user(user_data)
        logger.info(f"User registered: {data['email']}")
        
        return jsonify({
            "success": True,
            "message": "Account created successfully",
            "user_id": user_data['user_id'],
            "email": user_data['email']
        }), 201
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login endpoint"""
    if request.method == 'GET':
        return render_template('login.html')
    
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({"success": False, "error": "Email and password required"}), 400
        
        # Get user from DynamoDB
        db = DynamoDBService()
        user = db.get_user_by_email(email)
        
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({"success": False, "error": "Invalid email or password"}), 401
        
        # Create session
        session['user_id'] = user['user_id']
        session['email'] = user['email']
        session['name'] = user['name']
        session.permanent = True
        
        logger.info(f"User logged in: {email}")
        
        return jsonify({
            "success": True,
            "message": "Login successful",
            "redirect_url": "/dashboard"
        }), 200
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({"success": False, "error": "Internal server error"}), 500

@auth_bp.route('/logout', methods=['GET'])
def logout():
    """User logout endpoint"""
    session.clear()
    logger.info("User logged out")
    return redirect(url_for('auth.index'))

@auth_bp.route('/dashboard', methods=['GET'])
def dashboard():
    """Main dashboard (requires authentication)"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    user_name = session.get('name', 'User')
    return render_template('dashboard.html', user_name=user_name)

