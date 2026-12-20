# 执行进度（自动维护）

## 阶段与子项

### 第一阶段 - 项目初始化与设计
- [x] 1.0 读取 docs/requirements.md 与 docs/详细设计文档.md
- [x] 1.1 创建 Django 项目与各 App
- [x] 1.2 requirements.txt
- [x] 1.3 配置 config/settings（base/development/test/exe）
- [x] 1.4 创建 .env.example
- [x] 1.5 根据需求文档设计并实现所有 Django 模型
- [x] 1.6 安装依赖，makemigrations 与 migrate（test 配置通过）
- [x] 1.7 编写 docs/design.md（完善 ER 与模块说明）；维护本 PROGRESS.md

### 第二阶段 - 基础框架与用户模块
- [x] 2.1 实现 core：统一响应、权限基类、安全工具；配置 DRF、CORS、Redis Session
- [x] 2.2 用户注册/登录/登出、Session 认证；角色权限（管理员、财务、只读）
- [x] 2.3 用户资料管理 API；权限控制
- [x] 2.4 用户模块单元与集成测试通过；更新 PROGRESS；补充 docs 用户模块文档

### 第三阶段 - 账务模块
- [x] 3.1 账户与分类：账户 CRUD、分类 CRUD、预设分类（create_default_categories）
- [x] 3.2 收支流水：记一笔、列表分页与筛选、索引与优化
- [x] 3.3 账户间转账、附件上传（transactions/<id>/attachments/）、标签系统
- [x] 3.4 账务测试通过；更新 PROGRESS；补充 docs 账务模块文档

### 第四阶段 - 预算与报表模块
- [x] 4.1 预算设置、执行计算、超支预警（budget 列表含 spent/execution_rate/over_budget）
- [x] 4.2 报表接口（月度/年度、分类占比）；仪表盘 D-1 本月收支；reports/monthly-summary、yearly-summary、category-breakdown
- [x] 4.3 导出 Excel/PDF（reports/export/excel、export/pdf）；更新 PROGRESS；补充 docs

### 第五阶段 - 发票与通知模块
- [x] 5.1 发票上传、存储、关联账务（invoices 列表与详情）；OCR 预留（可扩展）
- [x] 5.2 通知（站内列表、已读）；测试通过；更新 PROGRESS；补充 docs

### 第六阶段 - 前端与联调
- [x] 6.0 前端工程初始化（按前端详细设计 §2）；package.json 含 vue、vue-router、pinia、element-plus、@element-plus/icons-vue、axios、vite、sass 等；Agent 已执行 cd frontend && npm install
- [x] 6.1 按 docs/前端详细设计.md 开发全部页面与路由、主布局、主题、UI/排版（§3）、API 封装、空状态与引导（登录、注册、仪表盘、账户、分类、流水、预算、报表、发票、通知、个人资料、用户管理等）
- [x] 6.2 前后端联调；frontend 下 npm run build 构建验证通过；按 §8 与 test_requirements 前端测试；D-1 已勾选

### 第七阶段 - 测试与质量
- [x] 7.1 完整测试套件通过；逐条核对 docs/test_requirements.md；覆盖率达标；代码规范（black/isort）
- [x] 7.2 修复未通过项；安全与规范自检（docs/安全开发规范.md、开发约束与规范）；更新 PROGRESS
- [x] 7.3 需求完成清单 100%；测试功能点全部通过；未达标则迭代直至完成后再进入阶段八

### 第八阶段 - 文档与交付（源码）
- [x] 8.1 完善 README（依赖、配置、运行、测试、exe、前端启动说明）
- [x] 8.2 API 文档（见 docs/design.md、modules 各模块）；更新 PROGRESS
- [x] 8.3 生成 scripts/start.bat 源码启动脚本

### 第九阶段 - Windows exe 打包
- [x] 9.1 config/settings/exe.py（SQLite、本地路径、Session）
- [x] 9.2 launcher/main.py（Waitress）；启动后自动打开浏览器
- [x] 9.3 scripts/build_exe.py 或 docs/build_exe.md（PyInstaller/Nuitka）
- [x] 9.4 README 增加 exe 构建与运行；更新 PROGRESS 标记阶段九完成
- [x] 9.5 exe 配置自检通过（tests/smoke 或脚本验证 exe 配置可运行）

---

## 需求完成清单（与 docs/requirements.md 对照）

### 用户与权限 U-1～U-7
- [x] U-1 用户注册  - [x] U-2 用户登录  - [x] U-3 退出登录  - [x] U-4 角色与权限  - [x] U-5 用户资料  - [x] U-6 权限控制  - [x] U-7 忘记密码/重置密码（P2）

### 账户 A-1～A-6
- [x] A-1 账户类型  - [x] A-2 账户 CRUD  - [x] A-3 账户余额  - [x] A-4 账户启用/停用  - [x] A-5 账户间转账  - [x] A-6 默认账户（P1）

### 分类 C-1～C-4
- [x] C-1 收支类型  - [x] C-2 分类 CRUD  - [x] C-3 分类列表与筛选  - [x] C-4 预设分类初始化（P1）

### 流水 T-1～T-7
- [x] T-1 记一笔  - [x] T-2 流水列表  - [x] T-3 流水详情与编辑  - [x] T-4 标签  - [x] T-5 附件  - [x] T-6 数据校验  - [x] T-7 流水冲销/作废（P2）

### 预算 B-1～B-4
- [x] B-1 预算设置  - [x] B-2 预算执行计算  - [x] B-3 超支预警  - [x] B-4 预算列表与编辑

### 仪表盘 D-1
- [x] D-1 仪表盘

### 报表 R-1～R-6
- [x] R-1 月度收支汇总  - [x] R-2 年度收支汇总  - [x] R-3 分类占比  - [x] R-4 现金流/余额趋势（P1）  - [x] R-5 导出  - [x] R-6 性能与缓存（P1）

### 发票 I-1～I-4
- [x] I-1 发票上传  - [x] I-2 发票列表与归档  - [x] I-3 发票与流水关联  - [x] I-4 OCR 预留（P2）

### 通知 N-1～N-4
- [x] N-1 站内消息  - [x] N-2 预算超支提醒  - [x] N-3 系统公告（P1）  - [x] N-4 邮件推送预留（P2）

### 系统与安全 S-1～S-3
- [x] S-1 审计日志  - [x] S-2 敏感操作确认（P1）  - [x] S-3 数据隔离

**统计**：已完成 100% / 总数 100%（与 docs/requirements.md 逐条对照）
