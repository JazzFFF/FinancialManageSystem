# 财务管理系统 - 架构与数据设计

> 按模块记录职责、主要模型与接口、关键业务逻辑；随开发在 0.2 节要求下补充。

---

## 1. ER 与模型概要

### 1.1 用户与权限（users）

- **User**：邮箱唯一、昵称、头像、角色(admin/finance/readonly)、is_active。
- 角色：管理员全部功能；财务不可管理用户；只读仅查看。

### 1.2 账务（accounts）

- **Account**：user, name, account_type(cash/bank_card/credit_card/other), initial_balance, is_active, is_default。
- **Category**：user, name, category_type(income/expense), icon, color, sort_order。
- **Tag**：user, name。
- **Transaction**：user, account, category, amount, transaction_date, transaction_type(income/expense/transfer_in/transfer_out), note, transfer_id（转账成对）。
- **TransactionTag**：流水-标签多对多。
- **Attachment**：transaction, file, name。
- 账户余额：当前余额 = 初始余额 + 收入 - 支出 + 转入 - 转出（由流水聚合或冗余字段维护）。

### 1.3 预算（budget）

- **Budget**：user, year, month, amount, category(空=总预算), alert_threshold(默认80)。

### 1.4 发票（invoices）

- **Invoice**：user, file, name, transaction(一张发票关联一笔流水)。

### 1.5 通知（notifications）

- **Notification**：user, title, content, notification_type, is_read。
- **Announcement**：title, content, effective_from（系统公告）。

### 1.6 公共（core）

- **AuditLog**：user, action, params(JSON), created_at。

---

## 2. 模块职责与接口

- **用户（users）**：注册、登录、登出、资料、修改密码、权限校验；API：/api/v1/users/register/、login/、logout/、me/、change-password/、forgot-password/（预留）。
- **账务（accounts）**：账户/分类/流水 CRUD、转账（双笔流水、transfer_id 成对）、附件、标签；API：/api/v1/accounts/、categories/、transactions/、transactions/transfer/、tags/。
- **预算（budget）**：按月/按分类预算设置、执行计算、超支预警；API：/api/v1/budgets/。
- **报表（reports）**：月度/年度汇总、分类占比、导出、仪表盘数据；API：/api/v1/reports/dashboard/ 等。
- **发票（invoices）**：上传、列表、与流水关联（一张发票关联一笔流水）；API：/api/v1/invoices/。
- **通知（notifications）**：站内消息、预算提醒、系统公告；API：/api/v1/notifications/。

---

## 3. 审计表结构（S-1）

- **core_auditlog**：user_id, action, params(JSON), created_at。
- 记录：登录/登出、流水/账户/分类/预算增删改、导出、用户管理操作等。
