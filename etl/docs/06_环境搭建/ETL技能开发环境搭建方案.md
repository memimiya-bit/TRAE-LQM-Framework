
# ETL技能开发环境搭建方案

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: developer + devops
&gt; **状态**: ✅ 完成

---

## 一、环境概述

### 1.1 环境架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ETL技能开发环境                                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────┐    ┌──────────────────┐                      │
│  │   开发环境       │    │   测试环境       │                      │
│  │ (Development)   │    │   (Testing)      │                      │
│  ├──────────────────┤    ├──────────────────┤                      │
│  │ Python 3.10+     │    │ Python 3.10+     │                      │
│  │ Jupyter Notebook │    │ pytest           │                      │
│  │ Git              │    │ Jenkins          │                      │
│  │ VS Code          │    │ SonarQube        │                      │
│  └────────┬─────────┘    └────────┬─────────┘                      │
│           │                       │                                │
│           ▼                       ▼                                │
│  ┌──────────────────────────────────────────────────┐              │
│  │              共享基础设施                         │              │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐         │              │
│  │  │ PostgreSQL│  │ Redis   │  │ MinIO   │         │              │
│  │  │ (元数据) │  │ (缓存)  │  │ (存储)  │         │              │
│  │  └─────────┘  └─────────┘  └─────────┘         │              │
│  └──────────────────────────────────────────────────┘              │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### 1.2 环境配置要求

| 环境类型 | CPU | 内存 | 存储 | 网络 |
|---------|-----|-----|------|-----|
| 开发环境 | 4核 | 16GB | 100GB | 100Mbps |
| 测试环境 | 8核 | 32GB | 200GB | 100Mbps |
| 数据库 | 4核 | 16GB | 500GB | 100Mbps |

---

## 二、基础环境搭建

### 2.1 Python环境

#### 2.1.1 安装Python 3.10

```bash
# 安装Python 3.10
sudo apt update && sudo apt install -y python3.10 python3.10-dev python3.10-venv

# 设置Python 3.10为默认版本
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1

# 验证安装
python3 --version  # 应显示 Python 3.10.x
```

#### 2.1.2 创建虚拟环境

```bash
# 创建项目目录
mkdir -p /opt/etl-skill-dev
cd /opt/etl-skill-dev

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 验证虚拟环境
which python  # 应指向 /opt/etl-skill-dev/venv/bin/python
```

#### 2.1.3 安装依赖包

```bash
# 升级pip
pip install --upgrade pip

# 安装核心依赖
pip install -r requirements.txt
```

**requirements.txt**:
```txt
# 核心框架
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.2
sqlalchemy==2.0.23

# 数据处理
pandas==2.1.4
numpy==1.26.3
openpyxl==3.1.2
xlrd==2.0.1
csvkit==1.1.0

# 数据库
psycopg2-binary==2.9.9
redis==5.0.1

# 工具
requests==2.31.0
python-dotenv==1.0.0
pydantic-settings==2.1.0

# 开发工具
pytest==7.4.4
pytest-cov==4.1.0
black==23.12.1
flake8==6.1.0
mypy==1.8.0
```

### 2.2 数据库环境

#### 2.2.1 PostgreSQL安装

```bash
# 安装PostgreSQL 16
sudo apt install -y postgresql-16 postgresql-client-16

# 启动服务
sudo systemctl enable postgresql
sudo systemctl start postgresql

# 创建数据库用户和数据库
sudo -u postgres psql -c "CREATE USER etl_user WITH PASSWORD 'etl_password';"
sudo -u postgres psql -c "CREATE DATABASE etl_skill_registry OWNER etl_user;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE etl_skill_registry TO etl_user;"
```

#### 2.2.2 Redis安装

```bash
# 安装Redis
sudo apt install -y redis-server

# 配置Redis
sudo sed -i 's/bind 127.0.0.1/bind 0.0.0.0/' /etc/redis/redis.conf
sudo sed -i 's/protected-mode yes/protected-mode no/' /etc/redis/redis.conf

# 启动服务
sudo systemctl enable redis-server
sudo systemctl start redis-server
```

#### 2.2.3 MinIO安装

```bash
# 下载MinIO
wget https://dl.min.io/server/minio/release/linux-amd64/minio
chmod +x minio
sudo mv minio /usr/local/bin/

# 创建数据目录
mkdir -p /data/minio

# 启动MinIO（后台运行）
nohup minio server /data/minio --console-address ":9090" > /var/log/minio.log 2>&1 &

# 设置环境变量
export MINIO_ROOT_USER=admin
export MINIO_ROOT_PASSWORD=minio_password
```

---

## 三、开发工具配置

### 3.1 VS Code配置

#### 3.1.1 安装扩展

```bash
# 安装VS Code
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > packages.microsoft.gpg
sudo install -o root -g root -m 644 packages.microsoft.gpg /etc/apt/trusted.gpg.d/
echo "deb [arch=amd64,arm64,armhf] https://packages.microsoft.com/repos/code stable main" | sudo tee /etc/apt/sources.list.d/vscode.list > /dev/null
sudo apt update && sudo apt install -y code

# 安装必要扩展
code --install-extension ms-python.python
code --install-extension ms-python.vscode-pylance
code --install-extension ms-python.black-formatter
code --install-extension ms-python.flake8
code --install-extension ms-toolsai.jupyter
code --install-extension GitHub.copilot
code --install-extension redhat.vscode-yaml
```

#### 3.1.2 工作区配置 (.vscode/settings.json)

```json
{
  "python.defaultInterpreterPath": "/opt/etl-skill-dev/venv/bin/python",
  "python.languageServer": "Pylance",
  "python.formatting.provider": "black",
  "python.linting.flake8Enabled": true,
  "python.linting.enabled": true,
  "editor.formatOnSave": true,
  "editor.rulers": [80],
  "files.insertFinalNewline": true,
  "files.trimTrailingWhitespace": true,
  "yaml.schemas": {
    "https://json.schemastore.org/yaml.schema.json": "*.yaml"
  }
}
```

### 3.2 Jupyter Notebook配置

```bash
# 安装Jupyter
pip install jupyterlab ipykernel

# 创建kernel
python -m ipykernel install --user --name=etl-skill-dev --display-name="ETL Skill Dev"

# 生成配置文件
jupyter notebook --generate-config

# 设置密码
jupyter notebook password
```

**~/.jupyter/jupyter_notebook_config.py**:
```python
c.NotebookApp.ip = '0.0.0.0'
c.NotebookApp.port = 8888
c.NotebookApp.open_browser = False
c.NotebookApp.allow_origin = '*'
c.NotebookApp.allow_remote_access = True
```

---

## 四、项目目录结构

```
etl-skill-dev/
├── .vscode/                  # VS Code配置
│   └── settings.json
├── api/                      # API接口层
│   ├── __init__.py
│   ├── dependencies.py       # 依赖注入
│   ├── routers/              # 路由定义
│   │   ├── skills.py
│   │   ├── versions.py
│   │   └── mapping.py
│   └── schemas/              # Pydantic模型
│       ├── skill.py
│       ├── version.py
│       └── mapping.py
├── core/                     # 核心模块
│   ├── __init__.py
│   ├── config.py             # 配置管理
│   ├── security.py           # 安全认证
│   └── exceptions.py         # 异常处理
├── db/                       # 数据库模块
│   ├── __init__.py
│   ├── base.py               # 基础模型
│   ├── models/               # 数据模型
│   │   ├── skill.py
│   │   ├── version.py
│   │   └── mapping.py
│   └── repositories/         # 数据访问层
│       ├── skill_repo.py
│       ├── version_repo.py
│       └── mapping_repo.py
├── services/                 # 业务逻辑层
│   ├── __init__.py
│   ├── skill_service.py
│   ├── version_service.py
│   ├── mapping_service.py
│   └── sync_service.py
├── utils/                    # 工具函数
│   ├── __init__.py
│   ├── validator.py          # Schema校验
│   ├── versioner.py          # 版本管理
│   └── logger.py             # 日志工具
├── tests/                    # 测试用例
│   ├── __init__.py
│   ├── conftest.py           # 测试配置
│   ├── test_skills.py        # 技能测试
│   ├── test_versions.py      # 版本测试
│   └── test_mapping.py       # 映射测试
├── docs/                     # 文档
│   ├── api/                  # API文档
│   └── design/               # 设计文档
├── scripts/                  # 脚本
│   ├── init_db.py            # 数据库初始化
│   ├── sync_skills.py        # 技能同步
│   └── export_skills.py      # 技能导出
├── .env                      # 环境变量
├── requirements.txt          # 依赖列表
├── main.py                   # 应用入口
└── README.md                 # 项目说明
```

---

## 五、配置文件

### 5.1 环境变量 (.env)

```env
# 应用配置
APP_NAME=ETL-Skill-Registry
APP_VERSION=1.0.0
APP_ENV=development

# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_NAME=etl_skill_registry
DB_USER=etl_user
DB_PASSWORD=etl_password

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# MinIO配置
MINIO_ENDPOINT=http://localhost:9000
MINIO_ACCESS_KEY=admin
MINIO_SECRET_KEY=minio_password

# API配置
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=true

# 安全配置
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=/var/log/etl-skill-registry.log
```

### 5.2 启动脚本 (start.sh)

```bash
#!/bin/bash

# 激活虚拟环境
source /opt/etl-skill-dev/venv/bin/activate

# 切换到项目目录
cd /opt/etl-skill-dev

# 启动应用
uvicorn main:app --host $API_HOST --port $API_PORT --reload
```

### 5.3 数据库初始化脚本 (scripts/init_db.py)

```python
#!/usr/bin/env python3

from sqlalchemy import create_engine
from db.base import Base
from db.models import *

# 数据库连接
DATABASE_URL = "postgresql://etl_user:etl_password@localhost/etl_skill_registry"

# 创建引擎
engine = create_engine(DATABASE_URL)

# 创建所有表
Base.metadata.create_all(bind=engine)

print("数据库表创建成功！")
```

---

## 六、测试环境配置

### 6.1 Jenkins安装

```bash
# 添加Jenkins源
curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key | sudo tee /usr/share/keyrings/jenkins-keyring.asc > /dev/null
echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" | sudo tee /etc/apt/sources.list.d/jenkins.list > /dev/null

# 安装Jenkins
sudo apt update && sudo apt install -y jenkins

# 启动服务
sudo systemctl enable jenkins
sudo systemctl start jenkins

# 初始密码
echo "初始管理员密码:"
cat /var/lib/jenkins/secrets/initialAdminPassword
```

### 6.2 SonarQube安装

```bash
# 安装Java
sudo apt install -y openjdk-17-jre

# 下载SonarQube
wget https://binaries.sonarsource.com/Distribution/sonarqube/sonarqube-10.4.1.88267.zip
unzip sonarqube-10.4.1.88267.zip -d /opt/
mv /opt/sonarqube-10.4.1.88267 /opt/sonarqube

# 创建用户
sudo useradd -m sonar
sudo chown -R sonar:sonar /opt/sonarqube

# 启动服务
sudo -u sonar /opt/sonarqube/bin/linux-x86-64/sonar.sh start
```

### 6.3 测试执行

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_skills.py -v

# 生成测试覆盖率报告
pytest tests/ -v --cov=api --cov=services --cov=db --cov-report=html

# 检查代码格式
black --check .

# 代码风格检查
flake8 .

# 类型检查
mypy .
```

---

## 七、开发流程规范

### 7.1 Git工作流

```
┌─────────────────────────────────────────────────────────────┐
│                      Git Flow                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  main (生产)                                                │
│     │                                                       │
│     ▼                                                       │
│  develop (开发)                                             │
│     │                                                       │
│     ├── feature/* (功能分支)                                │
│     │       │                                               │
│     │       ▼                                               │
│     │   完成开发 → PR → 合并到develop                        │
│     │                                                       │
│     ├── release/* (发布分支)                                │
│     │       │                                               │
│     │       ▼                                               │
│     │   测试 → 合并到main + develop                          │
│     │                                                       │
│     └── hotfix/* (紧急修复)                                 │
│             │                                               │
│             ▼                                               │
│         修复 → 合并到main + develop                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 7.2 代码提交规范

| 类型 | 说明 | 示例 |
|-----|------|-----|
| feat | 新功能 | feat: 添加CSV文件读取技能 |
| fix | 修复bug | fix: 修复版本号解析错误 |
| docs | 文档更新 | docs: 更新API文档 |
| style | 代码格式 | style: 优化代码缩进 |
| refactor | 重构 | refactor: 重构数据库连接 |
| test | 测试 | test: 添加单元测试 |
| chore | 构建/工具 | chore: 更新依赖版本 |

### 7.3 代码审查流程

1. **创建PR**：开发者完成功能开发后创建Pull Request
2. **自动检查**：Jenkins自动执行测试、格式检查、类型检查
3. **代码审查**：至少1位reviewer审查代码
4. **合并**：审查通过后合并到develop分支
5. **部署测试**：自动部署到测试环境
6. **验证**：QA验证通过后标记完成

---

## 八、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含完整的开发环境搭建方案 | developer + devops |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: developer + devops  
**状态**: ✅ 完成

