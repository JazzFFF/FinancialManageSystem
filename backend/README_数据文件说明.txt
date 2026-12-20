本目录原包含开发期运行数据，不随源码分发
========================================

已移除的文件：
  backend/db.sqlite3                 —— 开发用 SQLite 库（含真实用户账号、密码哈希、账务记录、会话）
  backend/session_data/sessionid*    —— Django 文件会话（含会话密钥）

重建方式（首次运行会自动完成）：
  cd backend
  python manage.py migrate           # 重建数据库表结构
  python manage.py create_test_user  # 可选：创建演示账号

数据库选择：
  - 默认/开发：MySQL（见 backend/.env.example，用环境变量提供连接信息）
  - exe 形态：SQLite（见 config/settings/exe.py，DB 文件在运行时生成）

本包不含任何账号、密码、令牌或真实业务数据，可安全分发给他人。
