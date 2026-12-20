# FinancialManageSystem · 财务收支记账与报表管理平台

> 基于 Django + MySQL + Redis 的财务收支记账与报表管理平台，支持收支记录、分类统计、报表生成，可打包为 Windows 可执行程序。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

---

## 一、项目简介

**FinancialManageSystem** 是一个财务收支记账与报表管理平台。基于 Django + MySQL + Redis 的财务收支记账与报表管理平台，支持收支记录、分类统计、报表生成，可打包为 Windows 可执行程序。

关键词：财务记账, 收支管理, 报表平台, Django, MySQL、开源、源码、huazesec。

## 二、功能与特性

**一、这个项目是做什么的**

一套面向**个人记账与小微企业财务**的 Web 管理系统，覆盖「账户 → 流水 → 预算 → 报表」的完整闭环，并附带发票管理与站内通知。

它解决的核心问题：把钱分散在银行卡、支付宝、微信、现金等多个账户时，如何统一记录、按分类统计、按预算控制、按月出报表。

**主要能力**

| 模块 | 能力 |
|---|---|
| 用户与权限 | 邮箱注册/登录/登出、Session 认证、三种角色（管理员 / 财务 / 只读）、资料修改、改密 |
| 账户管理 | 账户增删改查、账户类型、实时余额、启用/停用、账户间转账 |
| 分类管理 | 收入/支出两类分类、自定义分类、预设分类一键初始化 |
| 收支流水 | 记一笔、列表分页与多条件筛选、标签、附件上传、金额与日期校验 |
| 预算 | 按月设预算、自动计算已花金额与执行率、超支预警 |
| 报表 | 月度/年度汇总、分类占比、导出 Excel 与 PDF |
| 发票 | 上传与存储、关联到具体账务流水 |
| 通知 | 站内消息列表、已读标记 |
| 仪表盘 | 本月收支概览、近期流水、预算执行情况 |

**技术栈**

- 后端：Python 3.12 + Django 5 + Django REST Framework
- 数据库：MySQL 8（开发/部署）或 SQLite（exe 形态）；Redis 用于 Session 与缓存
- 前端：Vue 3 + Vue Router + Pinia + Element Plus + Vite
- 导出：openpyxl（Excel）、reportlab（PDF）
- 部署：Waitress（生产 WSGI）+ PyInstaller（打包为 Windows exe）

---

## 三、技术栈

- `frontend/package.json: vue, vue-router, pinia, element-plus, @element-plus/icons-vue, axios`

## 四、目录结构

```text
├─ backend/
├─ docs/
├─ frontend/
├─ scripts/
├─ PROGRESS.md
├─ README.md
├─ 源码包说明与使用指南.md
├─ 自动化开发指导.md
└─ README.md
```

## 五、安装与运行

## 三、三种启动方式

### 方式一：一键脚本（Windows 最省事）

双击 `scripts/start.bat`。脚本会依次安装依赖、执行迁移、启动服务并打开浏览器（`http://127.0.0.1:8000`）。

### 方式二：手动启后端（推荐，可控）

```bash
cd backend
pip install -r requirements.txt

> 若项目包含 `.env`，请参考仓库内的 `*.env.example` 模板配置；不要把真实密钥提交到仓库。

## 六、常见问题（FAQ）

**Q：需要商业授权或付费 API 吗？**
A：本项目以 MIT 许可证开源，可自由使用与修改。部分项目若接入第三方服务（如大模型、云服务），相关密钥与费用由对应服务商提供，需自行配置。

**Q：文档在哪里？**
A：仓库内 `docs/` 或 `all_docs/` 目录包含设计、计划、QA 与变更记录；根目录的 `AGENTS.md`、`QUICKSTART.md` 等提供快速指引。

**Q：如何参与开发？**
A：见 [CONTRIBUTING.md](./CONTRIBUTING.md)，可通过 Gitee Issue 反馈问题或提交 Pull Request。

## 七、贡献与许可证

欢迎贡献，规范见 [CONTRIBUTING.md](./CONTRIBUTING.md)。本项目基于 [MIT License](./LICENSE) 开源。

## 八、相关链接

- 作者主页：<https://gitee.com/huazesec>


---

## 九、原始项目文档（附）

# 财务管理系统（Financial Management System）

基于《自动化开发指导.md》从 0 到 1 全自动开发。技术栈：Python 3.12 + Django 5 + MySQL 8.0 + Redis；最终可打包为 Windows exe。

## 环境要求

- Python 3.12.10
- MySQL 8.0（开发环境）
- Redis（Session 与缓存）
- 数据库：`finanacial_db`，账号 root，密码见 `自动化开发指导.md` 前置条件

## 安装与运行

### 1. 安装依赖

```bash
pip install -r backend/requirements.txt
```

### 2. 数据库

若未创建库，请在 MySQL 中执行：

```sql
CREATE DATABASE IF NOT EXISTS finanacial_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. 迁移

```bash
cd backend
python manage.py migrate
```

（使用 MySQL 时请确保 `config/settings/development.py` 或环境变量已配置数据库连接。）

### 4. 创建测试账号（可选）

```bash
cd backend
python manage.py create_test_user
```

账号：test@example.com / test123456、admin@example.com / test123456

### 5. 启动后端

```bash
cd backend
python manage.py runserver
```

API 前缀：`/api/v1/`。前端在 `frontend/` 目录，按 `docs/前端详细设计.md` 与 `docs/详细设计文档.md` §4.3 启动（`cd frontend` → `npm install` → `npm run dev`）。

### 6. 测试

```bash
cd backend
python manage.py test
# 或使用 test 配置：set DJANGO_SETTINGS_MODULE=config.settings.test 后 migrate 再 test
```

## 文档

- 需求：`docs/requirements.md`
- 详细设计：`docs/详细设计文档.md`
- 开发约束：`docs/开发约束与规范.md`
- 安全规范：`docs/安全开发规范.md`
- 测试功能点：`docs/test_requirements.md`
- 进度：根目录 `PROGRESS.md`

## 交付物

- 源码启动：运行 `scripts/start.bat`（阶段八生成）或按上述步骤手动启动。
- exe 形态：阶段九打包后，直接双击 exe，浏览器访问提示地址。

