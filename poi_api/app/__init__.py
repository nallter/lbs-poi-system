from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_restful import Api
from flask_cors import CORS

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
api = Api()
cache = None
limiter = None

def create_app(config_class='config.Config'):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    api.init_app(app)
    CORS(app)

    # 初始化缓存和限速器
    from app.extensions import init_extensions
    init_extensions(app)

    # 注册蓝图
    from app.auth import auth_bp
    from app.routes import main_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(main_bp, url_prefix="/api")

    return app

# 注意：这里不再导入 models，改为在 create_app 之后导入