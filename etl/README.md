# LQM-ETL管道模块

## 📋 概述

LQM-ETL是为LQM轻量级微服务框架设计的轻量级ETL（Extract-Transform-Load）管道系统，支持多数据源抽取、灵活数据转换和多种目标存储加载。

## 🏗️ 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                      数据源层                                │
├─────────────────────────────────────────────────────────────┤
│  多模态数据源  →  消息队列(Kafka/RabbitMQ)  →  缓存(Redis)  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    ETL处理层                                 │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │  提取引擎   │→ │  转换引擎   │→ │  加载引擎   │          │
│  │(Extractor) │  │(Transformer)│  │  (Loader)   │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
│        ↓                  ↓                  ↓              │
│  [数据验证]          [数据清洗]          [数据持久化]       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   目标存储层                                 │
├─────────────────────────────────────────────────────────────┤
│  LQM数据库  ←  知识图谱存储  ←  向量数据库  ←  数据仓库     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   监控治理层                                 │
├─────────────────────────────────────────────────────────────┤
│  [性能监控]  [数据质量]  [错误处理]  [日志审计]  [告警系统] │
└─────────────────────────────────────────────────────────────┘
```

## 📁 目录结构

```
etl/
├── extractors/           # 提取器
│   ├── base_extractor.py     # 基础提取器抽象类
│   ├── database_extractor.py # 数据库提取器
│   └── file_extractor.py     # 文件提取器
├── transformers/         # 转换器
│   ├── base_transformer.py   # 基础转换器抽象类
│   ├── data_cleaner.py       # 数据清洗转换器
│   └── field_mapper.py       # 字段映射转换器
├── loaders/              # 加载器
│   ├── base_loader.py        # 基础加载器抽象类
│   ├── database_loader.py    # 数据库加载器
│   └── file_loader.py        # 文件加载器
├── config/               # 配置模块
│   └── etl_config.py         # ETL配置管理
├── utils/                # 工具模块
│   ├── logger.py             # 日志工具
│   └── metrics.py            # 指标收集工具
├── pipeline.py           # ETL管道核心类
├── __init__.py           # 模块导出
└── README.md             # 本文件
```

## 🔧 快速开始

### 基本使用

```python
from etl import ETLPipeline

# 配置ETL管道
config = {
    'name': 'example_pipeline',
    'extractor': 'file',
    'extractor_config': {
        'file_path': 'data/input.json',
        'file_type': 'json'
    },
    'transformers': [
        {
            'type': 'data_cleaner',
            'drop_null': True
        },
        {
            'type': 'field_mapper',
            'field_mapping': {'old_field': 'new_field'}
        }
    ],
    'loader': 'database',
    'loader_config': {
        'db_type': 'sqlite',
        'database': 'example.db',
        'table_name': 'output_table'
    },
    'batch_size': 100
}

# 创建并运行管道
pipeline = ETLPipeline(config)
metrics = pipeline.run()

print(metrics)
```

### 数据库到数据库的ETL

```python
config = {
    'name': 'db_to_db',
    'extractor': 'database',
    'extractor_config': {
        'db_type': 'mysql',
        'host': 'localhost',
        'user': 'root',
        'password': 'password',
        'database': 'source_db',
        'query': 'SELECT * FROM source_table',
        'required_fields': ['id', 'name']
    },
    'transformers': [
        {'type': 'data_cleaner'}
    ],
    'loader': 'database',
    'loader_config': {
        'db_type': 'sqlite',
        'database': 'target.db',
        'table_name': 'target_table'
    }
}

metrics = run_pipeline(config)
```

## 📦 组件说明

### 提取器 (Extractors)

| 提取器 | 说明 | 配置参数 |
|-------|------|---------|
| DatabaseExtractor | 从数据库提取数据 | db_type, host, port, user, password, database, query |
| FileExtractor | 从文件提取数据 | file_path, file_type (json/csv/txt), min_rows |

### 转换器 (Transformers)

| 转换器 | 说明 | 配置参数 |
|-------|------|---------|
| DataCleaner | 数据清洗 | drop_null, default_null_value, remove_special_chars |
| FieldMapper | 字段映射 | field_mapping, keep_original |

### 加载器 (Loaders)

| 加载器 | 说明 | 配置参数 |
|-------|------|---------|
| DatabaseLoader | 加载到数据库 | db_type, host, port, user, password, database, table_name |
| FileLoader | 加载到文件 | file_path, file_type, mode (w/a) |

## 📊 指标监控

ETL管道会自动收集以下指标：

- `records_extracted`: 提取的记录数
- `records_transformed`: 转换后的记录数
- `records_loaded`: 加载成功的记录数
- `extract_duration`: 提取阶段耗时（秒）
- `transform_duration`: 转换阶段耗时（秒）
- `load_duration`: 加载阶段耗时（秒）
- `errors`: 错误列表

## 🔄 错误处理

管道支持两种错误处理策略：
- `continue`: 遇到错误继续执行（默认）
- `abort`: 遇到错误立即终止

## 📝 日志输出

所有操作都会记录到日志，包括：
- 管道开始/结束
- 各阶段开始/结束
- 记录数统计
- 错误信息

## 🚀 扩展指南

### 添加自定义提取器

```python
from etl.extractors.base_extractor import BaseExtractor

class CustomExtractor(BaseExtractor):
    def extract(self):
        # 实现提取逻辑
        pass
    
    def validate(self, data):
        # 实现验证逻辑
        pass
```

### 添加自定义转换器

```python
from etl.transformers.base_transformer import BaseTransformer

class CustomTransformer(BaseTransformer):
    def transform(self, data):
        # 实现转换逻辑
        pass
```

### 添加自定义加载器

```python
from etl.loaders.base_loader import BaseLoader

class CustomLoader(BaseLoader):
    def load(self, data):
        # 实现加载逻辑
        pass
```

## 📄 许可证

MIT License
