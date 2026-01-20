import boto3
from flask import current_app
import logging
from datetime import datetime
from app.utils.dynamodb_utils import convert_floats_to_decimal

from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)

class DynamoDBService:
    def __init__(self):
        self.dynamodb = boto3.resource(
            'dynamodb',
            region_name=current_app.config['AWS_REGION']
        )
        self.user_table = self.dynamodb.Table(current_app.config['DYNAMODB_USER_TABLE'])
        self.recommendations_table = self.dynamodb.Table(current_app.config['DYNAMODB_RECOMMENDATIONS_TABLE'])
    
    def create_user(self, user_data):
        """Create new user in DynamoDB"""
        try:
            clean_user = convert_floats_to_decimal(user_data)
            self.user_table.put_item(Item=clean_user)

            logger.info(f"User created: {user_data['email']}")
            return True
        except ClientError as e:
            logger.error(f"DynamoDB error creating user: {e}")
            return False
    
    def get_user_by_id(self, user_id):
        """Get user by user_id"""
        try:
            response = self.user_table.get_item(Key={'user_id': user_id})
            return response.get('Item')
        except ClientError as e:
            logger.error(f"DynamoDB error getting user: {e}")
            return None
    
    def get_user_by_email(self, email):
        """Get user by email using GSI"""
        try:
            response = self.user_table.query(
                IndexName='email-index',
                KeyConditionExpression='email = :email',
                ExpressionAttributeValues={':email': email}
            )
            items = response.get('Items', [])
            return items[0] if items else None
        except ClientError as e:
            logger.error(f"DynamoDB error querying by email: {e}")
            return None
    
    def save_recommendation(self, recommendation_data):
        """Save recommendation for user"""
        try:
            clean_data = convert_floats_to_decimal(recommendation_data)
            self.recommendations_table.put_item(Item=clean_data)

            logger.info(f"Recommendation saved: {recommendation_data['recommendation_id']}")
            return True
        except ClientError as e:
            logger.error(f"DynamoDB error saving recommendation: {e}")
            return False
    
    def get_saved_recommendations(self, user_id, limit=10):
        """Get user's saved recommendations"""
        try:
            response = self.recommendations_table.query(
                KeyConditionExpression='user_id = :user_id',
                ExpressionAttributeValues={':user_id': user_id},
                Limit=limit,
                ScanIndexForward=False  # Most recent first
            )
            return response.get('Items', [])
        except ClientError as e:
            logger.error(f"DynamoDB error getting recommendations: {e}")
            return []
    
    def get_recommendation_by_id(self, user_id, recommendation_id):
        """Get specific recommendation"""
        try:
            response = self.recommendations_table.get_item(
                Key={
                    'user_id': user_id,
                    'recommendation_id': recommendation_id
                }
            )
            return response.get('Item')
        except ClientError as e:
            logger.error(f"DynamoDB error getting recommendation: {e}")
            return None
    
    def update_recommendation_saved_status(self, user_id, recommendation_id, is_saved):
        """Update saved status of recommendation"""
        try:
            self.recommendations_table.update_item(
                Key={
                    'user_id': user_id,
                    'recommendation_id': recommendation_id
                },
                UpdateExpression='SET is_saved = :is_saved',
                ExpressionAttributeValues={':is_saved': is_saved}
            )
            logger.info(f"Recommendation saved status updated: {recommendation_id}")
            return True
        except ClientError as e:
            logger.error(f"DynamoDB error updating recommendation: {e}")
            return False

