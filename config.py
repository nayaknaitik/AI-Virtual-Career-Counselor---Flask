import os
from datetime import timedelta
from dotenv import load_dotenv

# 🔴 THIS WAS MISSING
load_dotenv()

class Config:
    # Flask Configuration
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Session Configuration
    SESSION_COOKIE_SECURE = False  # True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    
    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'ap-south-1')
    DYNAMODB_REGION = AWS_REGION
    
    # DynamoDB Tables
    DYNAMODB_USER_TABLE = os.getenv('DYNAMODB_USER_TABLE', 'usertable')
    DYNAMODB_RECOMMENDATIONS_TABLE = os.getenv('DYNAMODB_RECOMMENDATIONS_TABLE', 'recommendations')
    
    # Groq API Configuration (THIS WILL NOW WORK)
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    GROQ_API_ENDPOINT = 'https://api.groq.com/openai/v1/chat/completions'
    GROQ_MODEL = 'llama-3.1-8b-instant'
    GROQ_TIMEOUT = 10
    
    # Application Configuration
    MAX_LOGIN_ATTEMPTS = 5
    LOGIN_LOCKOUT_TIME = 1800
    MAX_RECOMMENDATIONS_CACHE = 10
    
    # Logging
    LOG_LEVEL = 'INFO'
