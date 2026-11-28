from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='user')  # 'admin' or 'user'
    api_key = db.Column(db.String(64), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def generate_api_key(self):
        self.api_key = generate_password_hash(self.username + str(datetime.utcnow()))
        return self.api_key

    def get_token(self):
        return create_access_token(identity=str(self.id), additional_claims={'role': self.role})

class POI(db.Model):
    __tablename__ = 'pois'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    category = db.Column(db.String(64))
    address = db.Column(db.String(256))
    province = db.Column(db.String(64))
    city = db.Column(db.String(64))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))

    # 扩展信息可以存储在关联表中或使用JSON字段
    extensions = db.Column(db.JSON)

    # 这些字段可能在旧数据库中不存在
    image_url = db.Column(db.String(256))
    homepage_url = db.Column(db.String(256))

    def to_dict(self):
        result = {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'address': self.address,
            'province': self.province,
            'city': self.city,
            'coordinates': {
                'latitude': self.latitude,
                'longitude': self.longitude
            },
            'description': self.description,
            'extensions': self.extensions,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        
        # 安全地添加可能不存在的字段
        if hasattr(self, 'image_url') and self.image_url is not None:
            result['image_url'] = self.image_url
        
        if hasattr(self, 'homepage_url') and self.homepage_url is not None:
            result['homepage_url'] = self.homepage_url
            
        return result