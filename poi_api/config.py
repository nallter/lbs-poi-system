import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Let Flask-JWT-Extended handle authentication errors from Flask-RESTful.
    PROPAGATE_EXCEPTIONS = True
    SECRET_KEY = os.environ['SECRET_KEY']
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///poi.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ['JWT_SECRET_KEY']
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1小时过期
    RATE_LIMIT = "5 per 60 seconds"  # 限速配置
