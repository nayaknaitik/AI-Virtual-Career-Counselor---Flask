import uuid
from datetime import datetime

class User:
    """User model for DynamoDB"""
    
    @staticmethod
    def create_user_data(name, email, password_hash):
        """Create user data structure for DynamoDB"""
        return {
            'user_id': str(uuid.uuid4()),
            'email': email,
            'name': name,
            'password_hash': password_hash,
            'created_at': int(datetime.utcnow().timestamp()),
            'updated_at': int(datetime.utcnow().timestamp()),
            'preferences': {
                'interests': [],
                'learning_style': 'Hands-on',
                'budget': 'Mixed'
            },
            'saved_recommendations': []
        }
    
    @staticmethod
    def create_recommendation_data(user_id, recommendation_type, career_name, content):
        """Create recommendation data structure for DynamoDB"""
        return {
            'user_id': user_id,
            'recommendation_id': str(uuid.uuid4()),
            'recommendation_type': recommendation_type,
            'career_name': career_name,
            'content': content,
            'is_saved': False,
            'created_at': int(datetime.utcnow().timestamp())
        }

