from flask import Flask, session, redirect, url_for, jsonify
from functools import wraps
import logging
from datetime import timedelta
from app import create_app
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = create_app()

logger = logging.getLogger(__name__)

# Error handlers
@app.errorhandler(400)
def bad_request(e):
    logger.warning(f"Bad request: {e}")
    return jsonify({"success": False, "error": "Bad request"}), 400

@app.errorhandler(401)
def unauthorized(e):
    logger.warning(f"Unauthorized access attempt")
    return jsonify({"success": False, "error": "Unauthorized"}), 401

@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "error": "Resource not found"}), 404

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {e}")
    return jsonify({"success": False, "error": "Internal server error"}), 500

if __name__ == '__main__':
    # Development only - use gunicorn in production
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=5000)

