
# ETL数据加载技能开发方案

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: data-scientist + devops
&gt; **状态**: ✅ 完成

---

## 一、数据加载技能概述

### 1.1 技能定位

数据加载（Load）是ETL流程的最后一步，负责将转换后的数据写入目标存储系统。本技能库包含以下目标存储类型：

| 存储类型 | 说明 | 技能数量 |
|---------|------|---------|
| 文件存储 | CSV、Excel、JSON、Parquet等 | 5个 |
| 关系型数据库 | MySQL、PostgreSQL、Oracle、SQL Server等 | 6个 |
| 数据仓库 | ClickHouse、Snowflake等 | 3个 |
| NoSQL数据库 | MongoDB、Redis等 | 3个 |
| 对象存储 | MinIO、S3等 | 3个 |

### 1.2 技能架构

```
┌─────────────────────────────────────────────────────────────┐
│                    数据加载技能层                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐    │
│  │   文件输出    │   │   数据库写入  │   │   数据仓库    │    │
│  │  (FileWriter)│   │  (DBWriter)  │   │ (Warehouse)  │    │
│  ├──────────────┤   ├──────────────┤   ├──────────────┤    │
│  │ CSVWriter    │   │ MySQLWriter  │   │ CHWriter     │    │
│  │ ExcelWriter  │   │ PGWriter     │   │ Snowflake    │    │
│  │ JSONWriter   │   │ OracleWriter │   │ Redshift     │    │
│  └──────────────┘   └──────────────┘   └──────────────┘    │
│                                                             │
│  ┌──────────────┐   ┌──────────────┐                         │
│  │   NoSQL写入  │   │   对象存储    │                         │
│  │ (NoSQLWriter)│   │  (ObjStorage)│                         │
│  ├──────────────┤   ├──────────────┤                         │
│  │ MongoWriter  │   │ MinIOWriter  │                         │
│  │ RedisWriter  │   │ S3Writer     │                         │
│  │              │   │              │                         │
│  └──────────────┘   └──────────────┘                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、技能详细设计

### 2.1 文件输出技能

#### 2.1.1 CSV文件写入技能

**技能ID**: ETL-LD-01-01  
**技能名称**: CSV文件写入  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 将数据写入CSV文件

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| file_path | string | ✅ | - | 文件路径 |
| encoding | string | ❌ | utf-8 | 文件编码 |
| delimiter | string | ❌ | , | 分隔符 |
| index | bool | ❌ | false | 是否写入索引 |

**技能实现**:
```python
# skills/load/file_writers/csv_writer.py

import pandas as pd
from typing import Dict, Any

class CSVWriter:
    """CSV文件写入器"""
    
    SKILL_ID = "ETL-LD-01-01"
    SKILL_NAME = "CSV文件写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行CSV文件写入"""
        df: pd.DataFrame = params.get("data")
        file_path = params.get("file_path")
        encoding = params.get("encoding", "utf-8")
        delimiter = params.get("delimiter", ",")
        index = params.get("index", False)
        
        # 写入CSV文件
        df.to_csv(
            file_path,
            encoding=encoding,
            sep=delimiter,
            index=index
        )
        
        return {
            "file_path": file_path,
            "row_count": len(df),
            "column_count": len(df.columns),
            "encoding": encoding,
            "status": "success"
        }
```

#### 2.1.2 Excel文件写入技能

**技能ID**: ETL-LD-01-02  
**技能名称**: Excel文件写入  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 将数据写入Excel文件

**技能实现**:
```python
# skills/load/file_writers/excel_writer.py

import pandas as pd
from typing import Dict, Any

class ExcelWriter:
    """Excel文件写入器"""
    
    SKILL_ID = "ETL-LD-01-02"
    SKILL_NAME = "Excel文件写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Excel文件写入"""
        df: pd.DataFrame = params.get("data")
        file_path = params.get("file_path")
        sheet_name = params.get("sheet_name", "Sheet1")
        index = params.get("index", False)
        
        # 写入Excel文件
        df.to_excel(
            file_path,
            sheet_name=sheet_name,
            index=index
        )
        
        return {
            "file_path": file_path,
            "sheet_name": sheet_name,
            "row_count": len(df),
            "column_count": len(df.columns),
            "status": "success"
        }
```

#### 2.1.3 JSON文件写入技能

**技能ID**: ETL-LD-01-03  
**技能名称**: JSON文件写入  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 将数据写入JSON文件

**技能实现**:
```python
# skills/load/file_writers/json_writer.py

import pandas as pd
from typing import Dict, Any

class JSONWriter:
    """JSON文件写入器"""
    
    SKILL_ID = "ETL-LD-01-03"
    SKILL_NAME = "JSON文件写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行JSON文件写入"""
        df: pd.DataFrame = params.get("data")
        file_path = params.get("file_path")
        orient = params.get("orient", "records")
        lines = params.get("lines", False)
        
        # 写入JSON文件
        df.to_json(
            file_path,
            orient=orient,
            lines=lines,
            force_ascii=False
        )
        
        return {
            "file_path": file_path,
            "row_count": len(df),
            "column_count": len(df.columns),
            "orient": orient,
            "status": "success"
        }
```

#### 2.1.4 Parquet文件写入技能

**技能ID**: ETL-LD-01-04  
**技能名称**: Parquet文件写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 将数据写入Parquet文件

**技能实现**:
```python
# skills/load/file_writers/parquet_writer.py

import pandas as pd
from typing import Dict, Any

class ParquetWriter:
    """Parquet文件写入器"""
    
    SKILL_ID = "ETL-LD-01-04"
    SKILL_NAME = "Parquet文件写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Parquet文件写入"""
        df: pd.DataFrame = params.get("data")
        file_path = params.get("file_path")
        compression = params.get("compression", "snappy")
        index = params.get("index", False)
        
        # 写入Parquet文件
        df.to_parquet(
            file_path,
            compression=compression,
            index=index
        )
        
        return {
            "file_path": file_path,
            "row_count": len(df),
            "column_count": len(df.columns),
            "compression": compression,
            "status": "success"
        }
```

---

### 2.2 数据库写入技能

#### 2.2.1 MySQL数据写入技能

**技能ID**: ETL-LD-02-01  
**技能名称**: MySQL数据写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 将数据写入MySQL数据库

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| host | string | ✅ | - | 数据库主机 |
| port | int | ❌ | 3306 | 端口 |
| database | string | ✅ | - | 数据库名称 |
| username | string | ✅ | - | 用户名 |
| password | string | ✅ | - | 密码 |
| table_name | string | ✅ | - | 表名 |
| if_exists | string | ❌ | append | 表存在时的行为：replace/append/fail |
| batch_size | int | ❌ | 1000 | 批量写入大小 |

**技能实现**:
```python
# skills/load/database_writers/mysql_writer.py

import pandas as pd
import pymysql
from sqlalchemy import create_engine
from typing import Dict, Any

class MySQLWriter:
    """MySQL数据写入器"""
    
    SKILL_ID = "ETL-LD-02-01"
    SKILL_NAME = "MySQL数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行MySQL数据写入"""
        df: pd.DataFrame = params.get("data")
        host = params.get("host")
        port = params.get("port", 3306)
        database = params.get("database")
        username = params.get("username")
        password = params.get("password")
        table_name = params.get("table_name")
        if_exists = params.get("if_exists", "append")
        batch_size = params.get("batch_size", 1000)
        
        # 创建连接字符串
        conn_str = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"
        
        # 创建引擎
        engine = create_engine(conn_str)
        
        try:
            # 写入数据
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists=if_exists,
                index=False,
                chunksize=batch_size
            )
            
            return {
                "host": host,
                "database": database,
                "table_name": table_name,
                "row_count": len(df),
                "column_count": len(df.columns),
                "if_exists": if_exists,
                "status": "success"
            }
        finally:
            engine.dispose()
```

#### 2.2.2 PostgreSQL数据写入技能

**技能ID**: ETL-LD-02-02  
**技能名称**: PostgreSQL数据写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 将数据写入PostgreSQL数据库

**技能实现**:
```python
# skills/load/database_writers/postgresql_writer.py

import pandas as pd
from sqlalchemy import create_engine
from typing import Dict, Any

class PostgreSQLWriter:
    """PostgreSQL数据写入器"""
    
    SKILL_ID = "ETL-LD-02-02"
    SKILL_NAME = "PostgreSQL数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行PostgreSQL数据写入"""
        df: pd.DataFrame = params.get("data")
        host = params.get("host")
        port = params.get("port", 5432)
        database = params.get("database")
        username = params.get("username")
        password = params.get("password")
        table_name = params.get("table_name")
        if_exists = params.get("if_exists", "append")
        batch_size = params.get("batch_size", 1000)
        
        # 创建连接字符串
        conn_str = f"postgresql://{username}:{password}@{host}:{port}/{database}"
        
        # 创建引擎
        engine = create_engine(conn_str)
        
        try:
            # 写入数据
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists=if_exists,
                index=False,
                chunksize=batch_size
            )
            
            return {
                "host": host,
                "database": database,
                "table_name": table_name,
                "row_count": len(df),
                "column_count": len(df.columns),
                "status": "success"
            }
        finally:
            engine.dispose()
```

#### 2.2.3 Oracle数据写入技能

**技能ID**: ETL-LD-02-03  
**技能名称**: Oracle数据写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**技能实现**:
```python
# skills/load/database_writers/oracle_writer.py

import pandas as pd
from sqlalchemy import create_engine
from typing import Dict, Any

class OracleWriter:
    """Oracle数据写入器"""
    
    SKILL_ID = "ETL-LD-02-03"
    SKILL_NAME = "Oracle数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Oracle数据写入"""
        df: pd.DataFrame = params.get("data")
        host = params.get("host")
        port = params.get("port", 1521)
        sid = params.get("sid")
        username = params.get("username")
        password = params.get("password")
        table_name = params.get("table_name")
        if_exists = params.get("if_exists", "append")
        
        # 创建连接字符串
        conn_str = f"oracle+cx_oracle://{username}:{password}@{host}:{port}/?service_name={sid}"
        
        # 创建引擎
        engine = create_engine(conn_str)
        
        try:
            # 写入数据
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists=if_exists,
                index=False
            )
            
            return {
                "host": host,
                "database": sid,
                "table_name": table_name,
                "row_count": len(df),
                "column_count": len(df.columns),
                "status": "success"
            }
        finally:
            engine.dispose()
```

#### 2.2.4 SQL Server数据写入技能

**技能ID**: ETL-LD-02-04  
**技能名称**: SQL Server数据写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**技能实现**:
```python
# skills/load/database_writers/sqlserver_writer.py

import pandas as pd
from sqlalchemy import create_engine
from typing import Dict, Any

class SQLServerWriter:
    """SQL Server数据写入器"""
    
    SKILL_ID = "ETL-LD-02-04"
    SKILL_NAME = "SQL Server数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行SQL Server数据写入"""
        df: pd.DataFrame = params.get("data")
        server = params.get("server")
        database = params.get("database")
        username = params.get("username")
        password = params.get("password")
        table_name = params.get("table_name")
        if_exists = params.get("if_exists", "append")
        
        # 创建连接字符串
        conn_str = f"mssql+pyodbc://{username}:{password}@{server}/{database}?driver=ODBC+Driver+17+for+SQL+Server"
        
        # 创建引擎
        engine = create_engine(conn_str)
        
        try:
            # 写入数据
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists=if_exists,
                index=False
            )
            
            return {
                "server": server,
                "database": database,
                "table_name": table_name,
                "row_count": len(df),
                "column_count": len(df.columns),
                "status": "success"
            }
        finally:
            engine.dispose()
```

---

### 2.3 数据仓库写入技能

#### 2.3.1 ClickHouse数据写入技能

**技能ID**: ETL-LD-03-01  
**技能名称**: ClickHouse数据写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 将数据写入ClickHouse数据仓库

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| host | string | ✅ | - | ClickHouse主机 |
| port | int | ❌ | 8123 | HTTP端口 |
| database | string | ❌ | default | 数据库名称 |
| username | string | ❌ | default | 用户名 |
| password | string | ❌ | 空字符串 | 密码 |
| table_name | string | ✅ | - | 表名 |
| if_exists | string | ❌ | append | 表存在时的行为 |

**技能实现**:
```python
# skills/load/warehouse_writers/clickhouse_writer.py

import pandas as pd
from clickhouse_driver import Client
from typing import Dict, Any

class ClickHouseWriter:
    """ClickHouse数据写入器"""
    
    SKILL_ID = "ETL-LD-03-01"
    SKILL_NAME = "ClickHouse数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行ClickHouse数据写入"""
        df: pd.DataFrame = params.get("data")
        host = params.get("host")
        port = params.get("port", 8123)
        database = params.get("database", "default")
        username = params.get("username", "default")
        password = params.get("password", "")
        table_name = params.get("table_name")
        if_exists = params.get("if_exists", "append")
        
        # 创建客户端
        client = Client(
            host=host,
            port=port,
            database=database,
            user=username,
            password=password
        )
        
        try:
            # 转换数据类型
            data = df.to_dict('records')
            
            if if_exists == "replace":
                # 清空表
                client.execute(f"TRUNCATE TABLE {table_name}")
            
            # 插入数据
            client.execute(f"INSERT INTO {table_name} VALUES", data)
            
            return {
                "host": host,
                "database": database,
                "table_name": table_name,
                "row_count": len(df),
                "column_count": len(df.columns),
                "status": "success"
            }
        finally:
            client.disconnect()
```

#### 2.3.2 Snowflake数据写入技能

**技能ID**: ETL-LD-03-02  
**技能名称**: Snowflake数据写入  
**版本**: v1.0.0  
**层级**: L3  
**负责人**: data-scientist

**技能实现**:
```python
# skills/load/warehouse_writers/snowflake_writer.py

import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
from typing import Dict, Any

class SnowflakeWriter:
    """Snowflake数据写入器"""
    
    SKILL_ID = "ETL-LD-03-02"
    SKILL_NAME = "Snowflake数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Snowflake数据写入"""
        df: pd.DataFrame = params.get("data")
        account = params.get("account")
        warehouse = params.get("warehouse")
        database = params.get("database")
        schema = params.get("schema")
        username = params.get("username")
        password = params.get("password")
        table_name = params.get("table_name")
        if_exists = params.get("if_exists", "append")
        
        # 创建连接
        conn = snowflake.connector.connect(
            account=account,
            warehouse=warehouse,
            database=database,
            schema=schema,
            user=username,
            password=password
        )
        
        try:
            # 设置目标schema
            conn.cursor().execute(f"USE SCHEMA {schema}")
            
            if if_exists == "replace":
                # 清空表
                conn.cursor().execute(f"TRUNCATE TABLE {table_name}")
            
            # 写入数据
            success, nchunks, nrows, _ = write_pandas(
                conn=conn,
                df=df,
                table_name=table_name,
                schema=schema,
                if_exists=if_exists
            )
            
            return {
                "account": account,
                "database": database,
                "schema": schema,
                "table_name": table_name,
                "row_count": nrows,
                "chunk_count": nchunks,
                "success": success,
                "status": "success" if success else "failed"
            }
        finally:
            conn.close()
```

---

### 2.4 NoSQL数据库写入技能

#### 2.4.1 MongoDB数据写入技能

**技能ID**: ETL-LD-04-01  
**技能名称**: MongoDB数据写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 将数据写入MongoDB

**技能实现**:
```python
# skills/load/nosql_writers/mongodb_writer.py

import pandas as pd
from pymongo import MongoClient
from typing import Dict, Any

class MongoDBWriter:
    """MongoDB数据写入器"""
    
    SKILL_ID = "ETL-LD-04-01"
    SKILL_NAME = "MongoDB数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行MongoDB数据写入"""
        df: pd.DataFrame = params.get("data")
        host = params.get("host", "localhost")
        port = params.get("port", 27017)
        database = params.get("database")
        collection = params.get("collection")
        if_exists = params.get("if_exists", "append")
        
        # 创建客户端
        client = MongoClient(host=host, port=port)
        db = client[database]
        coll = db[collection]
        
        try:
            if if_exists == "replace":
                # 清空集合
                coll.delete_many({})
            
            # 转换数据
            data = df.to_dict('records')
            
            # 插入数据
            result = coll.insert_many(data)
            
            return {
                "host": host,
                "database": database,
                "collection": collection,
                "row_count": len(result.inserted_ids),
                "status": "success"
            }
        finally:
            client.close()
```

#### 2.4.2 Redis数据写入技能

**技能ID**: ETL-LD-04-02  
**技能名称**: Redis数据写入  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**技能实现**:
```python
# skills/load/nosql_writers/redis_writer.py

import pandas as pd
import redis
import json
from typing import Dict, Any

class RedisWriter:
    """Redis数据写入器"""
    
    SKILL_ID = "ETL-LD-04-02"
    SKILL_NAME = "Redis数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Redis数据写入"""
        df: pd.DataFrame = params.get("data")
        host = params.get("host", "localhost")
        port = params.get("port", 6379)
        db = params.get("db", 0)
        key_prefix = params.get("key_prefix", "etl_data")
        hash_key = params.get("hash_key")
        
        # 创建连接
        r = redis.Redis(host=host, port=port, db=db)
        
        try:
            if hash_key:
                # 写入Hash
                data_dict = df.to_dict(orient='records')
                for i, row in enumerate(data_dict):
                    row_key = f"{key_prefix}:{i}"
                    r.hset(row_key, mapping=row)
            else:
                # 写入JSON
                data_json = df.to_json(orient='records', force_ascii=False)
                r.set(key_prefix, data_json)
            
            return {
                "host": host,
                "db": db,
                "key_prefix": key_prefix,
                "row_count": len(df),
                "status": "success"
            }
        finally:
            r.close()
```

---

### 2.5 对象存储写入技能

#### 2.5.1 MinIO数据写入技能

**技能ID**: ETL-LD-05-01  
**技能名称**: MinIO数据写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: devops

**功能说明**: 将数据写入MinIO对象存储

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| endpoint | string | ✅ | - | MinIO端点 |
| access_key | string | ✅ | - | 访问密钥 |
| secret_key | string | ✅ | - | 秘密密钥 |
| bucket_name | string | ✅ | - | Bucket名称 |
| object_name | string | ✅ | - | 对象名称 |
| file_format | string | ❌ | csv | 文件格式：csv/json/parquet |
| secure | bool | ❌ | false | 是否使用HTTPS |

**技能实现**:
```python
# skills/load/object_storage/minio_writer.py

import pandas as pd
from minio import Minio
from io import BytesIO
from typing import Dict, Any

class MinIOWriter:
    """MinIO数据写入器"""
    
    SKILL_ID = "ETL-LD-05-01"
    SKILL_NAME = "MinIO数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行MinIO数据写入"""
        df: pd.DataFrame = params.get("data")
        endpoint = params.get("endpoint")
        access_key = params.get("access_key")
        secret_key = params.get("secret_key")
        bucket_name = params.get("bucket_name")
        object_name = params.get("object_name")
        file_format = params.get("file_format", "csv")
        secure = params.get("secure", False)
        
        # 创建客户端
        client = Minio(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )
        
        # 检查Bucket是否存在
        if not client.bucket_exists(bucket_name):
            client.make_bucket(bucket_name)
        
        # 将DataFrame转换为字节流
        buffer = BytesIO()
        
        if file_format == "csv":
            df.to_csv(buffer, index=False, encoding='utf-8')
            content_type = "text/csv"
        elif file_format == "json":
            df.to_json(buffer, orient='records', lines=True, force_ascii=False)
            content_type = "application/json"
        elif file_format == "parquet":
            df.to_parquet(buffer, index=False)
            content_type = "application/octet-stream"
        else:
            return {"error": f"不支持的格式: {file_format}"}
        
        buffer.seek(0)
        
        # 上传文件
        client.put_object(
            bucket_name=bucket_name,
            object_name=object_name,
            data=buffer,
            length=buffer.getbuffer().nbytes,
            content_type=content_type
        )
        
        return {
            "endpoint": endpoint,
            "bucket_name": bucket_name,
            "object_name": object_name,
            "file_format": file_format,
            "row_count": len(df),
            "column_count": len(df.columns),
            "status": "success"
        }
```

#### 2.5.2 S3数据写入技能

**技能ID**: ETL-LD-05-02  
**技能名称**: S3数据写入  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: devops

**技能实现**:
```python
# skills/load/object_storage/s3_writer.py

import pandas as pd
import boto3
from io import BytesIO
from typing import Dict, Any

class S3Writer:
    """S3数据写入器"""
    
    SKILL_ID = "ETL-LD-05-02"
    SKILL_NAME = "S3数据写入"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行S3数据写入"""
        df: pd.DataFrame = params.get("data")
        bucket_name = params.get("bucket_name")
        object_name = params.get("object_name")
        file_format = params.get("file_format", "csv")
        region_name = params.get("region_name", "us-east-1")
        
        # 创建客户端
        s3 = boto3.client('s3', region_name=region_name)
        
        # 将DataFrame转换为字节流
        buffer = BytesIO()
        
        if file_format == "csv":
            df.to_csv(buffer, index=False, encoding='utf-8')
            content_type = "text/csv"
        elif file_format == "json":
            df.to_json(buffer, orient='records', lines=True, force_ascii=False)
            content_type = "application/json"
        elif file_format == "parquet":
            df.to_parquet(buffer, index=False)
            content_type = "application/octet-stream"
        else:
            return {"error": f"不支持的格式: {file_format}"}
        
        buffer.seek(0)
        
        # 上传文件
        s3.put_object(
            Bucket=bucket_name,
            Key=object_name,
            Body=buffer.getvalue(),
            ContentType=content_type
        )
        
        return {
            "bucket_name": bucket_name,
            "object_name": object_name,
            "file_format": file_format,
            "row_count": len(df),
            "column_count": len(df.columns),
            "status": "success"
        }
```

---

## 三、技能注册信息

### 3.1 数据加载技能清单

| 技能ID | 技能名称 | 类别 | 层级 | 负责人 |
|-------|---------|------|-----|-------|
| ETL-LD-01-01 | CSV文件写入 | 文件输出 | L1 | developer |
| ETL-LD-01-02 | Excel文件写入 | 文件输出 | L1 | developer |
| ETL-LD-01-03 | JSON文件写入 | 文件输出 | L1 | developer |
| ETL-LD-01-04 | Parquet文件写入 | 文件输出 | L2 | data-scientist |
| ETL-LD-02-01 | MySQL数据写入 | 数据库写入 | L2 | data-scientist |
| ETL-LD-02-02 | PostgreSQL数据写入 | 数据库写入 | L2 | data-scientist |
| ETL-LD-02-03 | Oracle数据写入 | 数据库写入 | L2 | data-scientist |
| ETL-LD-02-04 | SQL Server数据写入 | 数据库写入 | L2 | data-scientist |
| ETL-LD-03-01 | ClickHouse数据写入 | 数据仓库 | L2 | data-scientist |
| ETL-LD-03-02 | Snowflake数据写入 | 数据仓库 | L3 | data-scientist |
| ETL-LD-04-01 | MongoDB数据写入 | NoSQL写入 | L2 | data-scientist |
| ETL-LD-04-02 | Redis数据写入 | NoSQL写入 | L1 | developer |
| ETL-LD-05-01 | MinIO数据写入 | 对象存储 | L2 | devops |
| ETL-LD-05-02 | S3数据写入 | 对象存储 | L2 | devops |

---

## 四、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含14个数据加载技能的完整设计 | data-scientist + devops |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: data-scientist + devops  
**状态**: ✅ 完成

