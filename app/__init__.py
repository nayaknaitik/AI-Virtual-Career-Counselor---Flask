from flask import Flask
from config import Config
import logging
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Create logs directory if it doesn't exist
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/vcc.log'),
            logging.StreamHandler()
        ]
    )
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.counsel import counsel_bp
    from app.routes.recommendations import recommendations_bp
    from app.routes.market import market_bp
    from app.routes.health import health_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(counsel_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(market_bp)
    app.register_blueprint(health_bp)
    
    logging.info("Flask app initialized")
    
    return app

