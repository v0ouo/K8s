from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from .config import Config

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # 開放跨域請求，讓 Vue (通常在 localhost:5173) 可以呼叫 API
    CORS(app)
    
    db.init_app(app)
    jwt.init_app(app)
    
    # 註冊 API 路由
    from .routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')
    
    # 自動建立資料表 (開發階段非常方便，不用手動下 SQL 建立 Table)
    with app.app_context():
        db.create_all()
        
    return app