import os
import csv
from app import create_app, db
from sqlalchemy import text

CSV_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../中国A级景区数据/A级景区WGS84.csv'))

app = create_app()

def import_poi():
    if not os.path.exists(CSV_PATH):
        print(f"错误: 找不到CSV文件: {CSV_PATH}")
        print(f"当前工作目录: {os.getcwd()}")
        print("请确保中国A级景区数据文件夹与41115-master目录在同一级别")
        return

    try:
        with app.app_context():
            # 清空pois表
            db.session.execute(text("DELETE FROM pois"))
            db.session.commit()
            print("已清空pois表。");

            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('pois')]
            print(f"数据库中的POI表列: {columns}")

            count = 0
            with open(CSV_PATH, encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        # 检查是否已存在同名POI
                        exists = db.session.execute(
                            text("SELECT id FROM pois WHERE name = :name"),
                            {"name": row['景区名称']}
                        ).fetchone()
                        if exists:
                            continue

                        # 字段映射
                        poi_data = {
                            "name": row['景区名称'],
                            "province": row['地区'],
                            "category": row['景区等级'],
                            "longitude": float(row['经度BD_wgs84']) if row['经度BD_wgs84'] else None,
                            "latitude": float(row['纬度BD_wgs84']) if row['纬度BD_wgs84'] else None,
                            "address": None,
                            "city": None,
                            "description": None
                        }
                        # 只插入模型存在的字段
                        keys = [k for k in poi_data.keys() if k in columns and poi_data[k] is not None]
                        if not ("longitude" in keys and "latitude" in keys):
                            continue
                        columns_str = ', '.join(keys)
                        placeholders = ', '.join([f':{k}' for k in keys])
                        insert_query = text(f"INSERT INTO pois ({columns_str}) VALUES ({placeholders})")
                        db.session.execute(insert_query, {k: poi_data[k] for k in keys})
                        count += 1
                        if count % 100 == 0:
                            db.session.commit()
                            print(f"已导入 {count} 条记录...")
                    except Exception as e:
                        print(f"处理景区 {row.get('景区名称', '未知')} 时出错: {e}")
                db.session.commit()
                print(f'导入完成，共导入{count}条POI数据。')
    except Exception as e:
        print(f"导入过程中出错: {e}")

if __name__ == '__main__':
    import_poi() 