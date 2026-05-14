
# ETL数据提取技能开发方案

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: data-scientist + developer
&gt; **状态**: ✅ 完成

---

## 一、数据提取技能概述

### 1.1 技能定位

数据提取（Extract）是ETL流程的第一步，负责从各种数据源获取原始数据。本技能库包含以下数据源类型：

| 数据源类型 | 说明 | 技能数量 |
|-----------|------|---------|
| 文件数据源 | CSV、Excel、JSON、XML等 | 6个 |
| 数据库数据源 | MySQL、PostgreSQL、Oracle、SQL Server等 | 8个 |
| API数据源 | RESTful API、GraphQL等 | 4个 |
| 消息队列 | Kafka、RabbitMQ等 | 3个 |
| NoSQL数据源 | MongoDB、Redis等 | 4个 |

### 1.2 技能架构

```
┌─────────────────────────────────────────────────────────────┐
│                    数据提取技能层                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐    │
│  │   文件提取    │   │   数据库提取  │   │   API提取    │    │
│  │  (FileExt)   │   │  (DBExtractor)│   │  (APIExt)    │    │
│  ├──────────────┤   ├──────────────┤   ├──────────────┤    │
│  │ CSVReader    │   │ MySQLReader  │   │ RESTClient   │    │
│  │ ExcelReader  │   │ PGReader     │   │ GraphQLClient│    │
│  │ JSONReader   │   │ OracleReader │   │ SOAPClient   │    │
│  │ XMLReader    │   │ SQLServerReader│  │              │    │
│  └──────────────┘   └──────────────┘   └──────────────┘    │
│                                                             │
│  ┌──────────────┐   ┌──────────────┐                         │
│  │ 消息队列提取  │   │  NoSQL提取   │                         │
│  │ (MQExtractor)│   │ (NoSQLExt)   │                         │
│  ├──────────────┤   ├──────────────┤                         │
│  │ KafkaReader  │   │ MongoReader  │                         │
│  │ RabbitReader │   │ RedisReader  │                         │
│  │              │   │ ElasticReader│                         │
│  └──────────────┘   └──────────────┘                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、技能详细设计

### 2.1 文件数据源技能

#### 2.1.1 CSV文件读取技能

**技能ID**: ETL-EX-01-01  
**技能名称**: CSV文件读取  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 从CSV文件中读取数据，支持多种编码和分隔符

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| file_path | string | ✅ | - | CSV文件路径 |
| encoding | string | ❌ | utf-8 | 文件编码 |
| delimiter | string | ❌ | , | 分隔符 |
| header_row | int | ❌ | 0 | 表头行号 |
| skip_rows | int | ❌ | 0 | 跳过行数 |

**输出参数**:
| 参数名 | 类型 | 说明 |
|-------|------|-----|
| data | DataFrame | 提取的数据 |
| row_count | int | 数据行数 |
| column_count | int | 列数 |
| columns | list | 列名列表 |

**技能实现**:
```python
# skills/extract/file_extractors/csv_reader.py

import pandas as pd
from typing import Dict, Any

class CSVReader:
    """CSV文件读取器"""
    
    SKILL_ID = "ETL-EX-01-01"
    SKILL_NAME = "CSV文件读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行CSV文件读取"""
        file_path = params.get("file_path")
        encoding = params.get("encoding", "utf-8")
        delimiter = params.get("delimiter", ",")
        header_row = params.get("header_row", 0)
        skip_rows = params.get("skip_rows", 0)
        
        # 读取CSV文件
        df = pd.read_csv(
            file_path,
            encoding=encoding,
            delimiter=delimiter,
            header=header_row,
            skiprows=skip_rows
        )
        
        return {
            "data": df,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": df.columns.tolist()
        }
```

#### 2.1.2 Excel文件读取技能

**技能ID**: ETL-EX-01-02  
**技能名称**: Excel文件读取  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 从Excel文件中读取数据，支持xlsx和xls格式

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| file_path | string | ✅ | - | Excel文件路径 |
| sheet_name | string/int | ❌ | 0 | 工作表名称或索引 |
| header_row | int | ❌ | 0 | 表头行号 |
| skip_rows | int | ❌ | 0 | 跳过行数 |

**技能实现**:
```python
# skills/extract/file_extractors/excel_reader.py

import pandas as pd
from typing import Dict, Any, Union

class ExcelReader:
    """Excel文件读取器"""
    
    SKILL_ID = "ETL-EX-01-02"
    SKILL_NAME = "Excel文件读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Excel文件读取"""
        file_path = params.get("file_path")
        sheet_name: Union[str, int] = params.get("sheet_name", 0)
        header_row = params.get("header_row", 0)
        skip_rows = params.get("skip_rows", 0)
        
        # 读取Excel文件
        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
            header=header_row,
            skiprows=skip_rows
        )
        
        return {
            "data": df,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": df.columns.tolist()
        }
```

#### 2.1.3 JSON文件读取技能

**技能ID**: ETL-EX-01-03  
**技能名称**: JSON文件读取  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 从JSON文件中读取数据，支持单行和多行JSON

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| file_path | string | ✅ | - | JSON文件路径 |
| is_multiline | bool | ❌ | false | 是否为多行JSON |
| encoding | string | ❌ | utf-8 | 文件编码 |

**技能实现**:
```python
# skills/extract/file_extractors/json_reader.py

import json
import pandas as pd
from typing import Dict, Any, List

class JSONReader:
    """JSON文件读取器"""
    
    SKILL_ID = "ETL-EX-01-03"
    SKILL_NAME = "JSON文件读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行JSON文件读取"""
        file_path = params.get("file_path")
        is_multiline = params.get("is_multiline", False)
        encoding = params.get("encoding", "utf-8")
        
        with open(file_path, 'r', encoding=encoding) as f:
            if is_multiline:
                # 多行JSON（每行一个JSON对象）
                data: List[dict] = []
                for line in f:
                    line = line.strip()
                    if line:
                        data.append(json.loads(line))
            else:
                # 单行JSON
                data = json.load(f)
        
        # 转换为DataFrame
        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict):
            df = pd.DataFrame([data])
        else:
            df = pd.DataFrame()
        
        return {
            "data": df,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": df.columns.tolist()
        }
```

#### 2.1.4 XML文件读取技能

**技能ID**: ETL-EX-01-04  
**技能名称**: XML文件读取  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: developer

**功能说明**: 从XML文件中读取数据，支持XPath查询

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| file_path | string | ✅ | - | XML文件路径 |
| xpath | string | ❌ | //row | XPath表达式 |
| encoding | string | ❌ | utf-8 | 文件编码 |

**技能实现**:
```python
# skills/extract/file_extractors/xml_reader.py

import pandas as pd
import xml.etree.ElementTree as ET
from typing import Dict, Any, List

class XMLReader:
    """XML文件读取器"""
    
    SKILL_ID = "ETL-EX-01-04"
    SKILL_NAME = "XML文件读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行XML文件读取"""
        file_path = params.get("file_path")
        xpath = params.get("xpath", "//row")
        encoding = params.get("encoding", "utf-8")
        
        # 解析XML
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # 使用XPath查询
        rows = root.findall(xpath)
        
        # 转换为列表
        data: List[dict] = []
        for row in rows:
            row_data = {}
            for child in row:
                row_data[child.tag] = child.text
            data.append(row_data)
        
        df = pd.DataFrame(data)
        
        return {
            "data": df,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": df.columns.tolist()
        }
```

---

### 2.2 数据库数据源技能

#### 2.2.1 MySQL数据读取技能

**技能ID**: ETL-EX-02-01  
**技能名称**: MySQL数据读取  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 从MySQL数据库读取数据

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| host | string | ✅ | - | 数据库主机 |
| port | int | ❌ | 3306 | 端口 |
| database | string | ✅ | - | 数据库名称 |
| username | string | ✅ | - | 用户名 |
| password | string | ✅ | - | 密码 |
| query | string | ✅ | - | SQL查询语句 |
| batch_size | int | ❌ | 1000 | 批量大小 |

**技能实现**:
```python
# skills/extract/database_extractors/mysql_reader.py

import pandas as pd
import pymysql
from typing import Dict, Any, Iterator

class MySQLReader:
    """MySQL数据读取器"""
    
    SKILL_ID = "ETL-EX-02-01"
    SKILL_NAME = "MySQL数据读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行MySQL数据读取"""
        host = params.get("host")
        port = params.get("port", 3306)
        database = params.get("database")
        username = params.get("username")
        password = params.get("password")
        query = params.get("query")
        batch_size = params.get("batch_size", 1000)
        
        # 建立连接
        conn = pymysql.connect(
            host=host,
            port=port,
            user=username,
            password=password,
            database=database,
            charset='utf8mb4'
        )
        
        try:
            # 执行查询
            df = pd.read_sql(query, conn)
            
            return {
                "data": df,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist()
            }
        finally:
            conn.close()
    
    @staticmethod
    def execute_streaming(params: Dict[str, Any]) -> Iterator[Dict[str, Any]]:
        """流式读取MySQL数据"""
        host = params.get("host")
        port = params.get("port", 3306)
        database = params.get("database")
        username = params.get("username")
        password = params.get("password")
        query = params.get("query")
        batch_size = params.get("batch_size", 1000)
        
        conn = pymysql.connect(
            host=host,
            port=port,
            user=username,
            password=password,
            database=database,
            charset='utf8mb4'
        )
        
        try:
            with conn.cursor() as cursor:
                cursor.execute(query)
                while True:
                    rows = cursor.fetchmany(batch_size)
                    if not rows:
                        break
                    yield {
                        "data": pd.DataFrame(rows, columns=[desc[0] for desc in cursor.description]),
                        "row_count": len(rows)
                    }
        finally:
            conn.close()
```

#### 2.2.2 PostgreSQL数据读取技能

**技能ID**: ETL-EX-02-02  
**技能名称**: PostgreSQL数据读取  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 从PostgreSQL数据库读取数据

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| host | string | ✅ | - | 数据库主机 |
| port | int | ❌ | 5432 | 端口 |
| database | string | ✅ | - | 数据库名称 |
| username | string | ✅ | - | 用户名 |
| password | string | ✅ | - | 密码 |
| query | string | ✅ | - | SQL查询语句 |
| batch_size | int | ❌ | 1000 | 批量大小 |

**技能实现**:
```python
# skills/extract/database_extractors/postgresql_reader.py

import pandas as pd
import psycopg2
from typing import Dict, Any, Iterator

class PostgreSQLReader:
    """PostgreSQL数据读取器"""
    
    SKILL_ID = "ETL-EX-02-02"
    SKILL_NAME = "PostgreSQL数据读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行PostgreSQL数据读取"""
        host = params.get("host")
        port = params.get("port", 5432)
        database = params.get("database")
        username = params.get("username")
        password = params.get("password")
        query = params.get("query")
        
        # 建立连接
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=database,
            user=username,
            password=password
        )
        
        try:
            # 执行查询
            df = pd.read_sql(query, conn)
            
            return {
                "data": df,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist()
            }
        finally:
            conn.close()
    
    @staticmethod
    def execute_streaming(params: Dict[str, Any]) -> Iterator[Dict[str, Any]]:
        """流式读取PostgreSQL数据"""
        host = params.get("host")
        port = params.get("port", 5432)
        database = params.get("database")
        username = params.get("username")
        password = params.get("password")
        query = params.get("query")
        batch_size = params.get("batch_size", 1000)
        
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=database,
            user=username,
            password=password
        )
        
        try:
            with conn.cursor(name='stream_cursor') as cursor:
                cursor.itersize = batch_size
                cursor.execute(query)
                while True:
                    rows = cursor.fetchmany(batch_size)
                    if not rows:
                        break
                    yield {
                        "data": pd.DataFrame(rows, columns=[desc[0] for desc in cursor.description]),
                        "row_count": len(rows)
                    }
        finally:
            conn.close()
```

#### 2.2.3 Oracle数据读取技能

**技能ID**: ETL-EX-02-03  
**技能名称**: Oracle数据读取  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 从Oracle数据库读取数据

**技能实现**:
```python
# skills/extract/database_extractors/oracle_reader.py

import pandas as pd
import cx_Oracle
from typing import Dict, Any

class OracleReader:
    """Oracle数据读取器"""
    
    SKILL_ID = "ETL-EX-02-03"
    SKILL_NAME = "Oracle数据读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Oracle数据读取"""
        host = params.get("host")
        port = params.get("port", 1521)
        sid = params.get("sid")
        username = params.get("username")
        password = params.get("password")
        query = params.get("query")
        
        # 建立连接
        dsn = cx_Oracle.makedsn(host, port, sid=sid)
        conn = cx_Oracle.connect(user=username, password=password, dsn=dsn)
        
        try:
            # 执行查询
            df = pd.read_sql(query, conn)
            
            return {
                "data": df,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist()
            }
        finally:
            conn.close()
```

#### 2.2.4 SQL Server数据读取技能

**技能ID**: ETL-EX-02-04  
**技能名称**: SQL Server数据读取  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 从SQL Server数据库读取数据

**技能实现**:
```python
# skills/extract/database_extractors/sqlserver_reader.py

import pandas as pd
import pyodbc
from typing import Dict, Any

class SQLServerReader:
    """SQL Server数据读取器"""
    
    SKILL_ID = "ETL-EX-02-04"
    SKILL_NAME = "SQL Server数据读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行SQL Server数据读取"""
        server = params.get("server")
        database = params.get("database")
        username = params.get("username")
        password = params.get("password")
        query = params.get("query")
        
        # 构建连接字符串
        conn_str = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};UID={username};PWD={password}'
        
        # 建立连接
        conn = pyodbc.connect(conn_str)
        
        try:
            # 执行查询
            df = pd.read_sql(query, conn)
            
            return {
                "data": df,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist()
            }
        finally:
            conn.close()
```

---

### 2.3 API数据源技能

#### 2.3.1 REST API客户端技能

**技能ID**: ETL-EX-03-01  
**技能名称**: REST API客户端  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: developer

**功能说明**: 调用RESTful API获取数据

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| url | string | ✅ | - | API地址 |
| method | string | ❌ | GET | HTTP方法 |
| headers | dict | ❌ | {} | 请求头 |
| params | dict | ❌ | {} | 查询参数 |
| body | dict | ❌ | {} | 请求体 |
| timeout | int | ❌ | 30 | 超时时间(秒) |

**技能实现**:
```python
# skills/extract/api_extractors/rest_client.py

import requests
import pandas as pd
from typing import Dict, Any

class RESTClient:
    """REST API客户端"""
    
    SKILL_ID = "ETL-EX-03-01"
    SKILL_NAME = "REST API客户端"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行REST API调用"""
        url = params.get("url")
        method = params.get("method", "GET").upper()
        headers = params.get("headers", {})
        query_params = params.get("params", {})
        body = params.get("body", {})
        timeout = params.get("timeout", 30)
        
        # 发送请求
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            params=query_params,
            json=body if body else None,
            timeout=timeout
        )
        
        response.raise_for_status()
        
        # 解析响应
        data = response.json()
        
        # 转换为DataFrame
        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict) and 'data' in data:
            df = pd.DataFrame(data['data'])
        else:
            df = pd.DataFrame([data])
        
        return {
            "data": df,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": df.columns.tolist(),
            "status_code": response.status_code,
            "response_time": response.elapsed.total_seconds()
        }
```

#### 2.3.2 GraphQL客户端技能

**技能ID**: ETL-EX-03-02  
**技能名称**: GraphQL客户端  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: developer

**功能说明**: 调用GraphQL API获取数据

**技能实现**:
```python
# skills/extract/api_extractors/graphql_client.py

import requests
import pandas as pd
from typing import Dict, Any

class GraphQLClient:
    """GraphQL客户端"""
    
    SKILL_ID = "ETL-EX-03-02"
    SKILL_NAME = "GraphQL客户端"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行GraphQL查询"""
        url = params.get("url")
        query = params.get("query")
        variables = params.get("variables", {})
        headers = params.get("headers", {})
        timeout = params.get("timeout", 30)
        
        # 构建请求体
        payload = {
            "query": query,
            "variables": variables
        }
        
        # 发送请求
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=timeout
        )
        
        response.raise_for_status()
        
        # 解析响应
        data = response.json()
        
        # 提取数据
        result = data.get('data', {})
        
        # 转换为DataFrame
        df = pd.DataFrame()
        for key, value in result.items():
            if isinstance(value, list):
                df = pd.DataFrame(value)
                break
            elif isinstance(value, dict):
                df = pd.DataFrame([value])
                break
        
        return {
            "data": df,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": df.columns.tolist(),
            "status_code": response.status_code,
            "response_time": response.elapsed.total_seconds()
        }
```

---

### 2.4 消息队列技能

#### 2.4.1 Kafka消费者技能

**技能ID**: ETL-EX-04-01  
**技能名称**: Kafka消费者  
**版本**: v1.0.0  
**层级**: L3  
**负责人**: devops

**功能说明**: 从Kafka主题消费消息

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| bootstrap_servers | string | ✅ | - | Kafka服务器地址 |
| topic | string | ✅ | - | 主题名称 |
| group_id | string | ❌ | etl-consumer | 消费者组ID |
| auto_offset_reset | string | ❌ | latest | 偏移量重置策略 |
| max_messages | int | ❌ | 1000 | 最大消息数 |

**技能实现**:
```python
# skills/extract/mq_extractors/kafka_consumer.py

from kafka import KafkaConsumer
import pandas as pd
import json
from typing import Dict, Any, List

class KafkaConsumerSkill:
    """Kafka消费者"""
    
    SKILL_ID = "ETL-EX-04-01"
    SKILL_NAME = "Kafka消费者"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Kafka消费"""
        bootstrap_servers = params.get("bootstrap_servers")
        topic = params.get("topic")
        group_id = params.get("group_id", "etl-consumer")
        auto_offset_reset = params.get("auto_offset_reset", "latest")
        max_messages = params.get("max_messages", 1000)
        
        # 创建消费者
        consumer = KafkaConsumer(
            topic,
            bootstrap_servers=bootstrap_servers,
            group_id=group_id,
            auto_offset_reset=auto_offset_reset,
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        
        try:
            # 消费消息
            messages: List[dict] = []
            for message in consumer:
                messages.append(message.value)
                if len(messages) >= max_messages:
                    break
            
            df = pd.DataFrame(messages)
            
            return {
                "data": df,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist(),
                "topic": topic,
                "message_count": len(messages)
            }
        finally:
            consumer.close()
```

#### 2.4.2 RabbitMQ消费者技能

**技能ID**: ETL-EX-04-02  
**技能名称**: RabbitMQ消费者  
**版本**: v1.0.0  
**层级**: L3  
**负责人**: devops

**功能说明**: 从RabbitMQ队列消费消息

**技能实现**:
```python
# skills/extract/mq_extractors/rabbitmq_consumer.py

import pika
import pandas as pd
import json
from typing import Dict, Any, List

class RabbitMQConsumer:
    """RabbitMQ消费者"""
    
    SKILL_ID = "ETL-EX-04-02"
    SKILL_NAME = "RabbitMQ消费者"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行RabbitMQ消费"""
        host = params.get("host", "localhost")
        port = params.get("port", 5672)
        queue = params.get("queue")
        username = params.get("username", "guest")
        password = params.get("password", "guest")
        max_messages = params.get("max_messages", 1000)
        
        # 创建连接
        credentials = pika.PlainCredentials(username, password)
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=host, port=port, credentials=credentials)
        )
        
        channel = connection.channel()
        channel.queue_declare(queue=queue)
        
        try:
            # 消费消息
            messages: List[dict] = []
            
            def callback(ch, method, properties, body):
                if len(messages) < max_messages:
                    messages.append(json.loads(body))
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                else:
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
                    ch.stop_consuming()
            
            channel.basic_consume(queue=queue, on_message_callback=callback)
            channel.start_consuming()
            
            df = pd.DataFrame(messages)
            
            return {
                "data": df,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist(),
                "queue": queue,
                "message_count": len(messages)
            }
        finally:
            connection.close()
```

---

### 2.5 NoSQL数据源技能

#### 2.5.1 MongoDB读取技能

**技能ID**: ETL-EX-05-01  
**技能名称**: MongoDB读取  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 从MongoDB读取数据

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| host | string | ✅ | - | MongoDB主机 |
| port | int | ❌ | 27017 | 端口 |
| database | string | ✅ | - | 数据库名称 |
| collection | string | ✅ | - | 集合名称 |
| query | dict | ❌ | {} | 查询条件 |
| projection | dict | ❌ | {} | 投影字段 |
| limit | int | ❌ | 0 | 返回数量限制 |

**技能实现**:
```python
# skills/extract/nosql_extractors/mongodb_reader.py

from pymongo import MongoClient
import pandas as pd
from typing import Dict, Any

class MongoDBReader:
    """MongoDB读取器"""
    
    SKILL_ID = "ETL-EX-05-01"
    SKILL_NAME = "MongoDB读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行MongoDB读取"""
        host = params.get("host")
        port = params.get("port", 27017)
        database = params.get("database")
        collection = params.get("collection")
        query = params.get("query", {})
        projection = params.get("projection", {})
        limit = params.get("limit", 0)
        
        # 建立连接
        client = MongoClient(host=host, port=port)
        db = client[database]
        coll = db[collection]
        
        try:
            # 执行查询
            cursor = coll.find(query, projection)
            if limit > 0:
                cursor = cursor.limit(limit)
            
            # 转换为DataFrame
            data = list(cursor)
            df = pd.DataFrame(data)
            
            # 移除_id列（如果存在）
            if '_id' in df.columns:
                df = df.drop('_id', axis=1)
            
            return {
                "data": df,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist()
            }
        finally:
            client.close()
```

#### 2.5.2 Redis读取技能

**技能ID**: ETL-EX-05-02  
**技能名称**: Redis读取  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 从Redis读取数据

**技能实现**:
```python
# skills/extract/nosql_extractors/redis_reader.py

import redis
import pandas as pd
import json
from typing import Dict, Any

class RedisReader:
    """Redis读取器"""
    
    SKILL_ID = "ETL-EX-05-02"
    SKILL_NAME = "Redis读取"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Redis读取"""
        host = params.get("host", "localhost")
        port = params.get("port", 6379)
        db = params.get("db", 0)
        key_pattern = params.get("key_pattern", "*")
        
        # 建立连接
        r = redis.Redis(host=host, port=port, db=db)
        
        try:
            # 获取匹配的键
            keys = r.keys(key_pattern)
            
            # 获取数据
            data = []
            for key in keys:
                key_str = key.decode('utf-8')
                
                # 判断数据类型
                type_ = r.type(key).decode('utf-8')
                
                if type_ == 'string':
                    value = r.get(key)
                    try:
                        value = json.loads(value) if value else None
                    except:
                        value = value.decode('utf-8') if value else None
                    data.append({"key": key_str, "value": value, "type": type_})
                
                elif type_ == 'hash':
                    hash_data = r.hgetall(key)
                    hash_dict = {k.decode('utf-8'): v.decode('utf-8') for k, v in hash_data.items()}
                    hash_dict["_key"] = key_str
                    hash_dict["_type"] = type_
                    data.append(hash_dict)
                
                elif type_ == 'list':
                    list_data = r.lrange(key, 0, -1)
                    data.append({"key": key_str, "value": [v.decode('utf-8') for v in list_data], "type": type_})
            
            df = pd.DataFrame(data)
            
            return {
                "data": df,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": df.columns.tolist(),
                "key_count": len(keys)
            }
        finally:
            r.close()
```

---

## 三、技能注册信息

### 3.1 数据提取技能清单

| 技能ID | 技能名称 | 类别 | 层级 | 负责人 |
|-------|---------|------|-----|-------|
| ETL-EX-01-01 | CSV文件读取 | 文件提取 | L1 | developer |
| ETL-EX-01-02 | Excel文件读取 | 文件提取 | L1 | developer |
| ETL-EX-01-03 | JSON文件读取 | 文件提取 | L1 | developer |
| ETL-EX-01-04 | XML文件读取 | 文件提取 | L2 | developer |
| ETL-EX-02-01 | MySQL数据读取 | 数据库提取 | L2 | data-scientist |
| ETL-EX-02-02 | PostgreSQL数据读取 | 数据库提取 | L2 | data-scientist |
| ETL-EX-02-03 | Oracle数据读取 | 数据库提取 | L2 | data-scientist |
| ETL-EX-02-04 | SQL Server数据读取 | 数据库提取 | L2 | data-scientist |
| ETL-EX-03-01 | REST API客户端 | API提取 | L2 | developer |
| ETL-EX-03-02 | GraphQL客户端 | API提取 | L2 | developer |
| ETL-EX-04-01 | Kafka消费者 | 消息队列 | L3 | devops |
| ETL-EX-04-02 | RabbitMQ消费者 | 消息队列 | L3 | devops |
| ETL-EX-05-01 | MongoDB读取 | NoSQL提取 | L2 | data-scientist |
| ETL-EX-05-02 | Redis读取 | NoSQL提取 | L1 | developer |

---

## 四、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含14个数据提取技能的完整设计 | data-scientist + developer |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: data-scientist + developer  
**状态**: ✅ 完成

