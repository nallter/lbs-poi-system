from flask import Blueprint, request
from flask_restful import Resource, Api, reqparse
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from app.models import POI, db, User
from app.extensions import cache, limiter
import math
import sqlalchemy as sa

main_bp = Blueprint('main', __name__)
api = Api(main_bp)

@main_bp.route('/')
def home():
    return {
        "message": "POI API Service",
        "endpoints": {
            "auth": "/auth",
            "pois": "/pois"
        }
    }

def admin_required():
    def wrapper(fn):
        @jwt_required()
        def decorator(*args, **kwargs):
            claims = get_jwt()
            if claims['role'] != 'admin':
                return {'message': 'Admins only!'}, 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper

class POIResource(Resource):
    parser = reqparse.RequestParser()
    parser.add_argument('name', type=str, required=True)
    parser.add_argument('category', type=str)
    parser.add_argument('address', type=str)
    parser.add_argument('province', type=str)
    parser.add_argument('city', type=str)
    parser.add_argument('latitude', type=float, required=True)
    parser.add_argument('longitude', type=float, required=True)
    parser.add_argument('description', type=str)
    parser.add_argument('extensions', type=dict)
    parser.add_argument('image_url', type=str)
    parser.add_argument('homepage_url', type=str)

    @jwt_required()
    def put(self, poi_id):
        """更新POI (管理员)"""
        if get_jwt()['role'] != 'admin':
            return {'message': 'Admins only!'}, 403

        poi = POI.query.get_or_404(poi_id)
        data = POIResource.parser.parse_args()

        for key, value in data.items():
            if hasattr(poi, key) and value is not None:
                setattr(poi, key, value)

        db.session.commit()
        return poi.to_dict(), 200

    @jwt_required()
    def delete(self, poi_id):
        """删除POI (管理员)"""
        if get_jwt()['role'] != 'admin':
            return {'message': 'Admins only!'}, 403

        poi = POI.query.get_or_404(poi_id)
        db.session.delete(poi)
        db.session.commit()
        return {'message': 'POI deleted'}, 204

class POIListResource(Resource):

    @jwt_required()
    def post(self):
        """创建新POI (管理员)"""
        if get_jwt()['role'] != 'admin':
            return {'message': 'Admins only!'}, 403

        data = POIResource.parser.parse_args()
        current_user_id = get_jwt_identity()

        # 检查数据库中实际存在的列
        inspector = sa.inspect(db.engine)
        existing_columns = [col['name'] for col in inspector.get_columns('pois')]

        # 创建一个只包含数据库中存在列的字典
        poi_data = {
            'name': data['name'],
            'category': data['category'],
            'address': data['address'],
            'province': data['province'],
            'city': data['city'],
            'latitude': data['latitude'],
            'longitude': data['longitude'],
            'description': data['description'],
            'created_by': current_user_id
        }
        
        # 只有当数据库中存在这些列时才添加
        if 'extensions' in existing_columns and data['extensions'] is not None:
            poi_data['extensions'] = data['extensions']
            
        if 'image_url' in existing_columns and data['image_url'] is not None:
            poi_data['image_url'] = data['image_url']
            
        if 'homepage_url' in existing_columns and data['homepage_url'] is not None:
            poi_data['homepage_url'] = data['homepage_url']

        poi = POI(**poi_data)
        db.session.add(poi)
        db.session.commit()

        return poi.to_dict(), 201

    @limiter.limit("100 per second")  # 限速：每秒最多100次请求
    def get(self):
        """获取POI列表 (公共API)"""
        # 解析查询参数
        name = request.args.get('name')
        category = request.args.get('category')
        province = request.args.get('province')
        bbox = request.args.get('bbox')
        radius = request.args.get('radius')
        has_extension = request.args.get('has_extension')
        
        # 移除分页参数，不再需要

        # 使用SQLAlchemy Core查询而不是ORM来避免不存在的列
        inspector = sa.inspect(db.engine)
        existing_columns = [col['name'] for col in inspector.get_columns('pois')]
        
        # 基本查询，只选择存在的列
        query = POI.query.with_entities(
            POI.id,
            POI.name,
            POI.category,
            POI.address,
            POI.province,
            POI.city,
            POI.latitude,
            POI.longitude,
            POI.description,
            POI.created_at,
            POI.updated_at,
            POI.created_by,
            POI.extensions
        )

        if name:
            query = query.filter(POI.name.ilike(f'%{name}%'))
        if category:
            query = query.filter_by(category=category)
        if province:
            query = query.filter_by(province=province)
        if has_extension and 'extensions' in existing_columns:
            query = query.filter(POI.extensions.isnot(None))

        # 处理地理空间查询
        if bbox:
            try:
                xmin, ymin, xmax, ymax = map(float, bbox.split(','))
                query = query.filter(
                    POI.longitude.between(xmin, xmax),
                    POI.latitude.between(ymin, ymax)
                    )
            except:
                return {'message': 'Invalid bbox format. Use xmin,ymin,xmax,ymax'}, 400

        if radius:
            try:
                lng, lat, rad = map(float, radius.split(','))
                # 简化的距离计算 (实际项目中应使用PostGIS等空间数据库)
                query = query.filter(
                    db.func.sqrt(
                        db.func.pow(POI.longitude - lng, 2) +
                        db.func.pow(POI.latitude - lat, 2)
                    ) * 111 <= rad  # 111km per degree approx
                )
            except:
                return {'message': 'Invalid radius format. Use lng,lat,radius_km'}, 400

        # 执行查询 - 不应用分页，返回所有结果
        results = query.all()
        
        # 将结果处理成所需的格式
        data = []
        for row in results:
            poi_dict = {
                'id': row.id,
                'name': row.name,
                'category': row.category,
                'address': row.address,
                'province': row.province,
                'city': row.city,
                'coordinates': {
                    'latitude': row.latitude,
                    'longitude': row.longitude
                },
                'description': row.description,
                'extensions': row.extensions,
                'created_at': row.created_at.isoformat() if row.created_at else None,
                'updated_at': row.updated_at.isoformat() if row.updated_at else None
            }
            data.append(poi_dict)
        
        # 不包含分页信息，直接返回数据
        return {'data': data}, 200

# 注册API资源
api.add_resource(POIListResource, '/pois')
api.add_resource(POIResource, '/pois/<int:poi_id>')