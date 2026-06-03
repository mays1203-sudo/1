## 出入金系统后台 (Deposit/Withdrawal System Backend)

一个快速通用的出入金系统后台实现，基于 Flask 框架。

### 🚀 快速开始

#### 1. 环境设置

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac
source venv/bin/activate
# Windows
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 复制环境配置
cp .env.example .env
```

#### 2. 运行应用

```bash
python app.py
```

服务器会在 `http://localhost:5000` 启动

### 📋 API 文档

#### 认证相关

**注册** `POST /api/auth/register`
```json
{
  "username": "user123",
  "email": "user@example.com",
  "password": "password123"
}
```

**登录** `POST /api/auth/login`
```json
{
  "username": "user123",
  "password": "password123"
}
```

**获取当前用户** `GET /api/auth/me`
- 需要在 Header 中传入 Authorization token

#### 交易相关

**创建充值** `POST /api/transactions/deposit`
- 需要认证
```json
{
  "amount": 100.00,
  "payment_method": "bank",
  "description": "充值"
}
```

**创建提现** `POST /api/transactions/withdrawal`
- 需要认证
```json
{
  "amount": 50.00,
  "payment_method": "bank",
  "description": "提现"
}
```

**获取交易列表** `GET /api/transactions/list?type=deposit&status=completed&limit=10&offset=0`
- 需要认证
- 参数: type (deposit/withdrawal), status (pending/processing/completed/failed), limit, offset

**获取交易详情** `GET /api/transactions/<transaction_id>`
- 需要认证

**获取钱包余额** `GET /api/transactions/wallet/balance`
- 需要认证

#### 管理员操作

**批准交易** `POST /api/transactions/admin/<transaction_id>/approve`

**完成交易** `POST /api/transactions/admin/<transaction_id>/complete`

**拒绝交易** `POST /api/transactions/admin/<transaction_id>/reject`
```json
{
  "reason": "拒绝原因"
}
```

### 🏗 项目结构

```
.
├── app.py                 # Flask应用入口
├── config.py              # 配置文件
├── models.py              # 数据库模型
├── requirements.txt       # 项目依赖
├── .env.example           # 环境变量模板
├── utils/
│   ├── auth.py            # 认证工具（JWT）
│   └── validators.py      # 验证工具
├── services/
│   └── transaction_service.py  # 交易业务逻辑
└── routes/
    ├── auth.py            # 认证路由
    └── transactions.py    # 交易路由
```

### 📊 数据库表

1. **users** - 用户表
   - id, username, email, password_hash, balance, is_active, created_at, updated_at

2. **transactions** - 交易表
   - id, user_id, transaction_type, amount, fee, status, payment_method, reference_id, created_at, updated_at, completed_at

3. **wallets** - 钱包表
   - id, user_id, total_deposited, total_withdrawn, current_balance, frozen_balance, created_at, updated_at

### 🔐 安全特性

- ✅ JWT 令牌认证
- ✅ 密码加密存储
- ✅ 输入验证
- ✅ 余额冻结机制
- ✅ 交易状态管理
- ✅ 审计日志

### 🛠 扩展功能

可以基于此模板扩展：
- 支付网关集成（支付宝、微信、银行API）
- 更复杂的风控系统
- 消息队列（RabbitMQ、Redis）
- 缓存层（Redis）
- WebSocket 实时推送
- 多币种支持
- 高级审计日志

### 📝 配置说明

编辑 `.env` 文件进行配置：

```env
FLASK_ENV=development          # 运行环境
FLASK_APP=app.py               # 应用入口
SECRET_KEY=your-secret-key     # JWT密钥（生产环境需修改）
DATABASE_URL=sqlite:///wallet.db  # 数据库URL
API_PORT=5000                  # API端口
```

### 🧪 测试

可使用 Postman、curl 或 Python requests 进行测试：

```python
import requests

# 注册
response = requests.post(
    'http://localhost:5000/api/auth/register',
    json={'username': 'test', 'email': 'test@example.com', 'password': 'pass123'}
)
print(response.json())

# 登录
response = requests.post(
    'http://localhost:5000/api/auth/login',
    json={'username': 'test', 'password': 'pass123'}
)
token = response.json()['token']

# 创建充值
headers = {'Authorization': f'Bearer {token}'}
response = requests.post(
    'http://localhost:5000/api/transactions/deposit',
    json={'amount': 100},
    headers=headers
)
print(response.json())
```

### 📄 许可证

MIT License
