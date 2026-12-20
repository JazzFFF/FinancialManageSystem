# Windows exe 打包说明（阶段九）

**交付后两种使用方式**：① **源码启动**：运行 `scripts/start.bat`；② **运行 exe**：直接双击 `dist/FinancialManageSystem/` 下生成的 exe。**数据库统一使用 MySQL**（用户本机需安装并创建 `finanacial_db`）。

## 一键打包脚本

- **双击运行 `scripts/build_exe.bat`**（或项目根目录执行 `scripts\build_exe.bat`），自动完成：安装 PyInstaller → exe 配置迁移（MySQL）→ PyInstaller 打包。
- 或执行：`python scripts/build_exe.py`
- 输出目录：`dist/FinancialManageSystem/`，将整个文件夹交付给用户即可。

## 思路

- 使用 **PyInstaller** 将 Python 解释器、依赖与项目代码打成单目录 exe。
- 启动 exe 后运行 **Waitress** 提供 HTTP 服务（默认 `http://127.0.0.1:8000`），用户通过浏览器访问。
- **数据库**：exe 使用 **MySQL**（与开发环境一致，可通过环境变量 `DB_NAME`、`DB_USER`、`DB_PASSWORD`、`DB_HOST`、`DB_PORT` 覆盖）。

## 前置

- Python 3.12.10、已安装 `backend/requirements.txt` 中的依赖。
- 打包前本机需能连接 MySQL（用于 migrate），用户运行 exe 时本机也需 MySQL 与数据库 `finanacial_db`。

## 启动器与配置

- 后端代码在 **backend/** 目录下；入口脚本：`backend/launcher/main.py`。
- 使用配置：`config.settings.exe`（**MySQL**、文件 Session、本地静态/媒体路径）。

## 手动打包步骤（可选）

1. 在项目根目录设置环境变量后，进入 **backend** 执行迁移（exe 配置，MySQL）：  
   `set DJANGO_SETTINGS_MODULE=config.settings.exe`，然后  
   `cd backend`，再执行 `python manage.py migrate --noinput`。

2. 返回项目根目录执行打包：  
   `pyinstaller --clean --noconfirm scripts/pyinstaller.spec`  
   （spec 会从 backend/ 打包 config、apps、templates 等。）

3. 输出在 `dist/FinancialManageSystem/`，运行其中 exe，浏览器访问 http://127.0.0.1:8000/

## 注意

- 打包时 spec 会将 **backend/** 下的 `config`、`apps`、`templates` 等一并包含。
- **数据库为 MySQL**，用户运行 exe 前需安装 MySQL 并创建数据库 `finanacial_db`。
- Session 使用文件后端，不依赖 Redis。
- 生产部署建议使用 Nginx 反向代理并配置 HTTPS。
