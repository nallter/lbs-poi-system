"""Local smoke check using temporary data; no external model requests."""
import os, sys, secrets, tempfile, contextlib
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.environ['SECRET_KEY'] = secrets.token_hex(32)
os.environ['JWT_SECRET_KEY'] = secrets.token_hex(32)
with tempfile.TemporaryDirectory(prefix='project-smoke-') as tmp, contextlib.chdir(tmp):
    sys.path.insert(0,str(root/'poi_api'))
    os.environ['DATABASE_URL']='sqlite:///'+str(Path(tmp)/'test.db').replace('\\','/')
    from app import create_app,db
    app=create_app()
    with app.app_context():
        db.create_all()
        c=app.test_client()
        assert c.get('/api/').status_code==200
        r=c.get('/api/pois')
        assert r.status_code==200,r.data
        assert c.post('/api/pois',json={}).status_code==401
        db.session.remove();db.engine.dispose()
    print('PASS: app startup, schema creation, empty POI query, unauthenticated write rejection')
