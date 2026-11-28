from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from app.models import User, db
from werkzeug.security import generate_password_hash
from datetime import datetime
import uuid

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if User.query.filter_by(username=data['username']).first():
        return {'message': 'Username already exists'}, 400

    if User.query.filter_by(email=data['email']).first():
        return {'message': 'Email already exists'}, 400

    user = User(
        username=data['username'],
        email=data['email'],
        role='user'  # 默认普通用户
    )
    user.set_password(data['password'])
    user.generate_api_key()

    db.session.add(user)
    db.session.commit()

    return {
        'message': 'User created successfully',
        'user': {
            'username': user.username,
            'email': user.email,
            'api_key': user.api_key
        }
    }, 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()

    if not user or not user.check_password(data['password']):
        return {'message': 'Invalid username or password'}, 401

    access_token = user.get_token()
    return {
        'access_token': access_token,
        'user': {
            'username': user.username,
            'role': user.role
        }
    }, 200

@auth_bp.route('/apikey', methods=['GET'])
@jwt_required()
def get_api_key():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user.api_key:
        user.generate_api_key()
        db.session.commit()

    return {
        'api_key': user.api_key
    }, 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    return {
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'created_at': user.created_at.isoformat()
    }, 200