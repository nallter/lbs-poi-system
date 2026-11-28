# LBS 地图与 POI 管理系统

Vue 3 地图交互与 Flask POI 服务组成的课程项目。整理了本地嵌套版本中的前后端源码，排除重复副本、地图密钥、原始数据库及外部景区数据包。

## 功能

- 地图图层切换、坐标处理与 POI 展示。
- 名称、分类、省份、矩形范围和圆形范围查询。
- 管理员登录及 POI 新增、修改、删除。
- 后端使用 SQLAlchemy、JWT、缓存和限流扩展。

## 运行

推荐 Python 3.11/3.12。旧版 Vue CLI 使用 Node.js 16 工具链；使用更新版本 Node 时可能需要兼容处理。

```powershell
cd poi_api
python -m pip install -r requirements.txt
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
$env:JWT_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python run.py
```

后端运行在 http://localhost:5000，启动时创建空数据库及演示管理员 `admin/admin123`。另开终端，在仓库根目录运行：

```powershell
npm install
npm run serve
```

默认没有景区数据，登录管理界面后可以创建测试 POI。`import_a_level_poi.py` 是历史外部数据导入脚本，需要自行提供符合字段要求的数据并调整路径；原外部数据包未随仓库分发。天地图图层使用自己的 `VUE_APP_TIANDITU_KEY` 环境变量。第三方地图服务的可用性和使用许可需单独确认。

## 代码入口

- `src/New.vue`：地图界面。
- `src/AdminPOI.vue`：登录和 POI 管理。
- `poi_api/app/routes.py`：查询和管理 API。
- `poi_api/app/auth.py`：用户身份处理。
- `poi_api/app/extensions.py`：缓存和限流配置。

## 展示边界

仓库以课程源码整理形式保存，不主张所有地图底层算法均为原创。缓存与限流扩展的存在不代表已有生产压测结果。依赖版本较旧，默认演示账号和 CORS 配置需要在实际部署前调整。验证范围见 `VERIFICATION.md`。
