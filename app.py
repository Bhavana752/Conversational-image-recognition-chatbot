import os
import sys
from flask import Flask, render_template, redirect, url_for
from flask_login import LoginManager, login_required, current_user
from config import Config
from models import db, User
from auth import auth_bp
from api import api_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    @app.route('/')
    @login_required
    def index():
        return render_template('index.html', user=current_user)
    
    @app.route('/canvas')
    @login_required
    def canvas():
        return render_template('canvas.html', user=current_user)
    
    @app.cli.command('init-db')
    def init_db():
        with app.app_context():
            db.create_all()
            print('Database initialized!')
    
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs('static/generated', exist_ok=True)
    
    return app

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'init-db':
        app = create_app()
        with app.app_context():
            db.create_all()
            print('Database initialized!')
    else:
        app = create_app()
        
        if not app.config['GOOGLE_API_KEY']:
            print("Warning: GOOGLE_API_KEY not configured. Please set it in your .env file.")
        
        print("🚀 Advanced AI Chatbot Starting...")
        print("📱 Open your browser and go to: http://localhost:5000")
        print("\n✨ Features:")
        print("   • Authentication system")
        print("   • Multi-modal AI conversations")
        print("   • Code generation with canvas")
        print("   • Image generation")
        print("   • Modern responsive UI")
        
        port = int(os.environ.get('PORT', 5003))
        app.run(debug=False, host='0.0.0.0', port=port)
