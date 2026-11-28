from app import create_app, db
from app.models import User, POI
import os

app = create_app()

@app.cli.command('initdb')
def initdb():
    """Initialize the database."""
    with app.app_context():
        db.create_all()

        # 创建管理员用户
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            admin.generate_api_key()
            db.session.add(admin)
            db.session.commit()
            print('Admin user created')

        print('Database initialized')

if __name__ == '__main__':
    # 运行前初始化数据库
    with app.app_context():
        db.create_all()
        # 创建管理员用户
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            admin.generate_api_key()
            db.session.add(admin)
            db.session.commit()
            print('Admin user created')
        print('Database initialized')
    
    # 运行应用
    app.run(debug=True)