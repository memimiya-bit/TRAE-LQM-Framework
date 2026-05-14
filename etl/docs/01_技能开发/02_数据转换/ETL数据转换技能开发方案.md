
# ETL数据转换技能开发方案

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: data-scientist + math-professor
&gt; **状态**: ✅ 完成

---

## 一、数据转换技能概述

### 1.1 技能定位

数据转换（Transform）是ETL流程的核心环节，负责将提取的原始数据转换为目标格式，包括：

| 转换类型 | 说明 | 技能数量 |
|---------|------|---------|
| 数据清洗 | 缺失值处理、异常值处理、去重 | 6个 |
| 格式转换 | 类型转换、日期格式化、编码转换 | 5个 |
| 字段处理 | 字段映射、字段拆分、字段合并 | 6个 |
| 数据聚合 | 分组聚合、窗口函数、透视表 | 4个 |
| 数据验证 | 格式验证、范围验证、业务规则验证 | 5个 |

### 1.2 技能架构

```
┌─────────────────────────────────────────────────────────────┐
│                    数据转换技能层                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐    │
│  │   数据清洗    │   │   格式转换    │   │   字段处理    │    │
│  │  (DataClean) │   │ (FormatTrans)│   │ (FieldProc)  │    │
│  ├──────────────┤   ├──────────────┤   ├──────────────┤    │
│  │ 缺失值处理   │   │ 类型转换     │   │ 字段映射     │    │
│  │ 异常值处理   │   │ 日期格式化   │   │ 字段拆分     │    │
│  │ 重复数据删除 │   │ 编码转换     │   │ 字段合并     │    │
│  └──────────────┘   └──────────────┘   └──────────────┘    │
│                                                             │
│  ┌──────────────┐   ┌──────────────┐                         │
│  │   数据聚合    │   │   数据验证    │                         │
│  │ (Aggregator) │   │ (Validator)  │                         │
│  ├──────────────┤   ├──────────────┤                         │
│  │ 分组聚合     │   │ 格式验证     │                         │
│  │ 窗口函数     │   │ 范围验证     │                         │
│  │ 透视表       │   │ 规则验证     │                         │
│  └──────────────┘   └──────────────┘                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、技能详细设计

### 2.1 数据清洗技能

#### 2.1.1 缺失值处理技能

**技能ID**: ETL-TR-01-01  
**技能名称**: 缺失值处理  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: data-scientist

**功能说明**: 处理数据中的缺失值，支持多种策略

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| strategy | string | ❌ | drop | 处理策略：drop/fill/flag |
| fill_value | any | ❌ | None | 填充值（strategy=fill时使用） |
| fill_method | string | ❌ | mean | 填充方法：mean/median/mode/forward/backward |
| columns | list | ❌ | [] | 指定处理的列（空列表表示全部） |

**技能实现**:
```python
# skills/transform/data_cleaners/missing_value_handler.py

import pandas as pd
from typing import Dict, Any, List, Optional

class MissingValueHandler:
    """缺失值处理器"""
    
    SKILL_ID = "ETL-TR-01-01"
    SKILL_NAME = "缺失值处理"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行缺失值处理"""
        df: pd.DataFrame = params.get("data")
        strategy = params.get("strategy", "drop")
        fill_value = params.get("fill_value")
        fill_method = params.get("fill_method", "mean")
        columns: List[str] = params.get("columns", [])
        
        # 选择处理的列
        target_df = df[columns] if columns else df
        original_missing = target_df.isnull().sum().sum()
        
        if strategy == "drop":
            # 删除含缺失值的行
            df = df.dropna(subset=columns if columns else None)
        
        elif strategy == "fill":
            # 填充缺失值
            if fill_value is not None:
                df = df.fillna(fill_value)
            else:
                # 根据填充方法选择填充值
                for col in (columns if columns else df.columns):
                    if df[col].dtype in ['int64', 'float64']:
                        if fill_method == "mean":
                            val = df[col].mean()
                        elif fill_method == "median":
                            val = df[col].median()
                        elif fill_method == "mode":
                            val = df[col].mode()[0]
                        df[col] = df[col].fillna(val)
                    else:
                        df[col] = df[col].fillna(df[col].mode()[0])
        
        elif strategy == "flag":
            # 添加缺失标志列
            for col in (columns if columns else df.columns):
                df[f"{col}_missing_flag"] = df[col].isnull().astype(int)
        
        remaining_missing = df.isnull().sum().sum()
        
        return {
            "data": df,
            "original_missing_count": original_missing,
            "remaining_missing_count": remaining_missing,
            "handled_count": original_missing - remaining_missing,
            "strategy": strategy
        }
```

#### 2.1.2 异常值处理技能

**技能ID**: ETL-TR-01-02  
**技能名称**: 异常值处理  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 检测并处理数据中的异常值

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| method | string | ❌ | iqr | 检测方法：iqr/zscore/percentile |
| threshold | float | ❌ | 1.5 | 阈值参数 |
| columns | list | ❌ | [] | 指定处理的列 |
| action | string | ❌ | flag | 处理动作：flag/truncate/remove |

**技能实现**:
```python
# skills/transform/data_cleaners/outlier_handler.py

import pandas as pd
import numpy as np
from typing import Dict, Any, List

class OutlierHandler:
    """异常值处理器"""
    
    SKILL_ID = "ETL-TR-01-02"
    SKILL_NAME = "异常值处理"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行异常值处理"""
        df: pd.DataFrame = params.get("data")
        method = params.get("method", "iqr")
        threshold = params.get("threshold", 1.5)
        columns: List[str] = params.get("columns", [])
        action = params.get("action", "flag")
        
        # 选择数值列
        target_cols = columns if columns else df.select_dtypes(include=['int64', 'float64']).columns
        outlier_info = {}
        
        for col in target_cols:
            if method == "iqr":
                # IQR方法
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                outliers = (df[col] < lower_bound) | (df[col] > upper_bound)
            
            elif method == "zscore":
                # Z-score方法
                z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                outliers = z_scores > threshold
            
            elif method == "percentile":
                # 百分位数方法
                lower_bound = df[col].quantile(0.01)
                upper_bound = df[col].quantile(0.99)
                outliers = (df[col] < lower_bound) | (df[col] > upper_bound)
            
            outlier_info[col] = {
                "count": outliers.sum(),
                "percentage": (outliers.sum() / len(df)) * 100
            }
            
            if action == "flag":
                df[f"{col}_outlier_flag"] = outliers.astype(int)
            elif action == "truncate":
                # 截断到边界值
                df[col] = np.where(df[col] < lower_bound, lower_bound, df[col])
                df[col] = np.where(df[col] > upper_bound, upper_bound, df[col])
            elif action == "remove":
                # 删除异常值行
                df = df[~outliers]
        
        return {
            "data": df,
            "outlier_info": outlier_info,
            "method": method,
            "action": action
        }
```

#### 2.1.3 重复数据删除技能

**技能ID**: ETL-TR-01-03  
**技能名称**: 重复数据删除  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: data-scientist

**功能说明**: 删除重复数据行

**技能实现**:
```python
# skills/transform/data_cleaners/duplicate_remover.py

import pandas as pd
from typing import Dict, Any, List

class DuplicateRemover:
    """重复数据删除器"""
    
    SKILL_ID = "ETL-TR-01-03"
    SKILL_NAME = "重复数据删除"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行重复数据删除"""
        df: pd.DataFrame = params.get("data")
        subset: List[str] = params.get("subset", [])
        keep = params.get("keep", "first")
        
        original_count = len(df)
        duplicates = df.duplicated(subset=subset if subset else None)
        duplicate_count = duplicates.sum()
        
        df = df.drop_duplicates(subset=subset if subset else None, keep=keep)
        
        return {
            "data": df,
            "original_row_count": original_count,
            "duplicate_count": duplicate_count,
            "remaining_row_count": len(df),
            "removed_count": duplicate_count
        }
```

---

### 2.2 格式转换技能

#### 2.2.1 数据类型转换技能

**技能ID**: ETL-TR-02-01  
**技能名称**: 数据类型转换  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 转换数据列的类型

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| type_mapping | dict | ✅ | - | 列名到目标类型的映射 |

**技能实现**:
```python
# skills/transform/format_converters/type_converter.py

import pandas as pd
from typing import Dict, Any

class TypeConverter:
    """数据类型转换器"""
    
    SKILL_ID = "ETL-TR-02-01"
    SKILL_NAME = "数据类型转换"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行数据类型转换"""
        df: pd.DataFrame = params.get("data")
        type_mapping: Dict[str, str] = params.get("type_mapping", {})
        
        conversion_results = {}
        
        for col, target_type in type_mapping.items():
            if col not in df.columns:
                conversion_results[col] = {"success": False, "error": "列不存在"}
                continue
            
            try:
                if target_type == "int":
                    df[col] = pd.to_numeric(df[col], downcast='integer')
                elif target_type == "float":
                    df[col] = pd.to_numeric(df[col], downcast='float')
                elif target_type == "string":
                    df[col] = df[col].astype(str)
                elif target_type == "datetime":
                    df[col] = pd.to_datetime(df[col])
                elif target_type == "bool":
                    df[col] = df[col].astype(bool)
                elif target_type == "category":
                    df[col] = df[col].astype('category')
                
                conversion_results[col] = {
                    "success": True,
                    "from_type": str(df[col].dtype),
                    "to_type": target_type
                }
            except Exception as e:
                conversion_results[col] = {"success": False, "error": str(e)}
        
        return {
            "data": df,
            "conversion_results": conversion_results,
            "success_count": sum(1 for r in conversion_results.values() if r["success"]),
            "total_count": len(type_mapping)
        }
```

#### 2.2.2 日期格式化技能

**技能ID**: ETL-TR-02-02  
**技能名称**: 日期格式化  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 转换日期字段的格式

**技能实现**:
```python
# skills/transform/format_converters/date_formatter.py

import pandas as pd
from typing import Dict, Any

class DateFormatter:
    """日期格式化器"""
    
    SKILL_ID = "ETL-TR-02-02"
    SKILL_NAME = "日期格式化"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行日期格式化"""
        df: pd.DataFrame = params.get("data")
        column = params.get("column")
        input_format = params.get("input_format")
        output_format = params.get("output_format", "%Y-%m-%d")
        
        if column not in df.columns:
            return {"error": f"列 {column} 不存在"}
        
        # 解析日期
        if input_format:
            df[column] = pd.to_datetime(df[column], format=input_format)
        else:
            df[column] = pd.to_datetime(df[column])
        
        # 格式化输出
        df[column] = df[column].dt.strftime(output_format)
        
        return {
            "data": df,
            "column": column,
            "output_format": output_format
        }
```

#### 2.2.3 编码转换技能

**技能ID**: ETL-TR-02-03  
**技能名称**: 编码转换  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: developer

**功能说明**: 转换字符串编码

**技能实现**:
```python
# skills/transform/format_converters/encoding_converter.py

import pandas as pd
from typing import Dict, Any, List

class EncodingConverter:
    """编码转换器"""
    
    SKILL_ID = "ETL-TR-02-03"
    SKILL_NAME = "编码转换"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行编码转换"""
        df: pd.DataFrame = params.get("data")
        columns: List[str] = params.get("columns", [])
        from_encoding = params.get("from_encoding", "utf-8")
        to_encoding = params.get("to_encoding", "utf-8")
        
        target_cols = columns if columns else df.select_dtypes(include=['object']).columns
        conversion_results = {}
        
        for col in target_cols:
            try:
                df[col] = df[col].apply(
                    lambda x: str(x).encode(from_encoding, errors='replace').decode(to_encoding)
                    if pd.notna(x) else x
                )
                conversion_results[col] = {"success": True}
            except Exception as e:
                conversion_results[col] = {"success": False, "error": str(e)}
        
        return {
            "data": df,
            "conversion_results": conversion_results,
            "from_encoding": from_encoding,
            "to_encoding": to_encoding
        }
```

---

### 2.3 字段处理技能

#### 2.3.1 字段映射技能

**技能ID**: ETL-TR-03-01  
**技能名称**: 字段映射  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 根据映射规则转换字段值

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| column | string | ✅ | - | 目标列名 |
| mapping | dict | ✅ | - | 值映射字典 |
| default_value | any | ❌ | None | 未匹配时的默认值 |

**技能实现**:
```python
# skills/transform/field_processors/field_mapper.py

import pandas as pd
from typing import Dict, Any

class FieldMapper:
    """字段映射器"""
    
    SKILL_ID = "ETL-TR-03-01"
    SKILL_NAME = "字段映射"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行字段映射"""
        df: pd.DataFrame = params.get("data")
        column = params.get("column")
        mapping: Dict[Any, Any] = params.get("mapping", {})
        default_value = params.get("default_value")
        
        if column not in df.columns:
            return {"error": f"列 {column} 不存在"}
        
        # 执行映射
        original_values = df[column].unique()
        df[column] = df[column].map(mapping)
        
        # 处理未匹配的值
        if default_value is not None:
            df[column] = df[column].fillna(default_value)
        
        matched_count = df[column].notna().sum()
        unmatched_count = df[column].isna().sum()
        
        return {
            "data": df,
            "column": column,
            "original_unique_values": len(original_values),
            "matched_count": matched_count,
            "unmatched_count": unmatched_count,
            "mapping_coverage": (matched_count / len(df)) * 100
        }
```

#### 2.3.2 字段拆分技能

**技能ID**: ETL-TR-03-02  
**技能名称**: 字段拆分  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 将一个字段拆分为多个字段

**技能实现**:
```python
# skills/transform/field_processors/field_splitter.py

import pandas as pd
from typing import Dict, Any, List

class FieldSplitter:
    """字段拆分器"""
    
    SKILL_ID = "ETL-TR-03-02"
    SKILL_NAME = "字段拆分"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行字段拆分"""
        df: pd.DataFrame = params.get("data")
        column = params.get("column")
        delimiter = params.get("delimiter", ",")
        new_columns: List[str] = params.get("new_columns", [])
        max_split = params.get("max_split", -1)
        
        if column not in df.columns:
            return {"error": f"列 {column} 不存在"}
        
        # 拆分字段
        split_result = df[column].str.split(delimiter, n=max_split, expand=True)
        
        # 生成列名
        if not new_columns:
            new_columns = [f"{column}_{i+1}" for i in range(split_result.shape[1])]
        
        # 添加新列
        for i, col_name in enumerate(new_columns):
            if i < split_result.shape[1]:
                df[col_name] = split_result[i]
        
        # 删除原列
        df = df.drop(column, axis=1)
        
        return {
            "data": df,
            "original_column": column,
            "new_columns": new_columns[:split_result.shape[1]],
            "split_count": split_result.shape[1]
        }
```

#### 2.3.3 字段合并技能

**技能ID**: ETL-TR-03-03  
**技能名称**: 字段合并  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: developer

**功能说明**: 将多个字段合并为一个字段

**技能实现**:
```python
# skills/transform/field_processors/field_merger.py

import pandas as pd
from typing import Dict, Any, List

class FieldMerger:
    """字段合并器"""
    
    SKILL_ID = "ETL-TR-03-03"
    SKILL_NAME = "字段合并"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行字段合并"""
        df: pd.DataFrame = params.get("data")
        columns: List[str] = params.get("columns", [])
        new_column_name = params.get("new_column_name", "merged_column")
        separator = params.get("separator", "-")
        drop_original = params.get("drop_original", True)
        
        # 验证列是否存在
        missing_cols = [col for col in columns if col not in df.columns]
        if missing_cols:
            return {"error": f"不存在的列: {', '.join(missing_cols)}"}
        
        # 合并字段
        df[new_column_name] = df[columns].astype(str).agg(separator.join, axis=1)
        
        # 删除原列
        if drop_original:
            df = df.drop(columns, axis=1)
        
        return {
            "data": df,
            "merged_columns": columns,
            "new_column_name": new_column_name,
            "separator": separator
        }
```

---

### 2.4 数据聚合技能

#### 2.4.1 分组聚合技能

**技能ID**: ETL-TR-04-01  
**技能名称**: 分组聚合  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 按指定字段分组并进行聚合计算

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| group_by | list | ✅ | - | 分组字段列表 |
| aggregations | dict | ✅ | - | 聚合规则 {"列名": ["sum", "mean"]} |

**技能实现**:
```python
# skills/transform/aggregators/group_aggregator.py

import pandas as pd
from typing import Dict, Any, List

class GroupAggregator:
    """分组聚合器"""
    
    SKILL_ID = "ETL-TR-04-01"
    SKILL_NAME = "分组聚合"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行分组聚合"""
        df: pd.DataFrame = params.get("data")
        group_by: List[str] = params.get("group_by", [])
        aggregations: Dict[str, List[str]] = params.get("aggregations", {})
        
        # 验证分组字段
        missing_group_cols = [col for col in group_by if col not in df.columns]
        if missing_group_cols:
            return {"error": f"不存在的分组列: {', '.join(missing_group_cols)}"}
        
        # 验证聚合字段
        all_agg_cols = []
        for col, funcs in aggregations.items():
            if col not in df.columns:
                return {"error": f"不存在的聚合列: {col}"}
            all_agg_cols.append(col)
        
        # 执行聚合
        result = df.groupby(group_by)[list(aggregations.keys())].agg(aggregations)
        
        # 展平列名
        result.columns = ['_'.join(col).strip() for col in result.columns.values]
        result = result.reset_index()
        
        return {
            "data": result,
            "group_by_columns": group_by,
            "aggregation_rules": aggregations,
            "original_row_count": len(df),
            "result_row_count": len(result)
        }
```

#### 2.4.2 窗口函数技能

**技能ID**: ETL-TR-04-02  
**技能名称**: 窗口函数  
**版本**: v1.0.0  
**层级**: L3  
**负责人**: math-professor

**功能说明**: 执行窗口函数计算

**技能实现**:
```python
# skills/transform/aggregators/window_function.py

import pandas as pd
from typing import Dict, Any, List

class WindowFunction:
    """窗口函数处理器"""
    
    SKILL_ID = "ETL-TR-04-02"
    SKILL_NAME = "窗口函数"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行窗口函数计算"""
        df: pd.DataFrame = params.get("data")
        partition_by: List[str] = params.get("partition_by", [])
        order_by: List[str] = params.get("order_by", [])
        window_spec = params.get("window_spec", {})
        functions: Dict[str, str] = params.get("functions", {})
        
        # 创建窗口规格
        window = pd.DataFrame()
        
        if partition_by:
            window = df.groupby(partition_by, group_keys=False)
        
        results = {}
        
        for new_col, func_spec in functions.items():
            func_name = func_spec.get("function")
            column = func_spec.get("column")
            window_size = func_spec.get("window_size")
            
            if column not in df.columns:
                results[new_col] = {"success": False, "error": f"列 {column} 不存在"}
                continue
            
            try:
                if func_name == "row_number":
                    df[new_col] = window[column].cumcount() + 1
                elif func_name == "rank":
                    df[new_col] = window[column].rank(method='min')
                elif func_name == "dense_rank":
                    df[new_col] = window[column].rank(method='dense')
                elif func_name == "lag":
                    df[new_col] = window[column].shift(window_size or 1)
                elif func_name == "lead":
                    df[new_col] = window[column].shift(-(window_size or 1))
                elif func_name == "cum_sum":
                    df[new_col] = window[column].cumsum()
                elif func_name == "cum_mean":
                    df[new_col] = window[column].expanding().mean()
                elif func_name == "rolling_mean":
                    df[new_col] = window[column].rolling(window_size or 3).mean()
                elif func_name == "rolling_sum":
                    df[new_col] = window[column].rolling(window_size or 3).sum()
                
                results[new_col] = {"success": True}
            except Exception as e:
                results[new_col] = {"success": False, "error": str(e)}
        
        return {
            "data": df,
            "partition_by": partition_by,
            "order_by": order_by,
            "window_functions": functions,
            "results": results
        }
```

#### 2.4.3 透视表技能

**技能ID**: ETL-TR-04-03  
**技能名称**: 透视表  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 创建透视表

**技能实现**:
```python
# skills/transform/aggregators/pivot_table.py

import pandas as pd
from typing import Dict, Any, List

class PivotTable:
    """透视表生成器"""
    
    SKILL_ID = "ETL-TR-04-03"
    SKILL_NAME = "透视表"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """创建透视表"""
        df: pd.DataFrame = params.get("data")
        index: List[str] = params.get("index", [])
        columns: List[str] = params.get("columns", [])
        values: List[str] = params.get("values", [])
        aggfunc = params.get("aggfunc", "sum")
        fill_value = params.get("fill_value", 0)
        
        # 创建透视表
        result = pd.pivot_table(
            df,
            index=index,
            columns=columns,
            values=values,
            aggfunc=aggfunc,
            fill_value=fill_value
        )
        
        # 展平列名
        if result.columns.nlevels > 1:
            result.columns = ['_'.join(str(c) for c in col).strip() for col in result.columns.values]
        
        result = result.reset_index()
        
        return {
            "data": result,
            "index_columns": index,
            "pivot_columns": columns,
            "value_columns": values,
            "aggregation_function": aggfunc
        }
```

---

### 2.5 数据验证技能

#### 2.5.1 格式验证技能

**技能ID**: ETL-TR-05-01  
**技能名称**: 格式验证  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: qa

**功能说明**: 验证字段格式是否符合规则

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| column | string | ✅ | - | 目标列名 |
| format_type | string | ✅ | - | 格式类型：email/phone/id_card/url/ip |

**技能实现**:
```python
# skills/transform/validators/format_validator.py

import pandas as pd
import re
from typing import Dict, Any

class FormatValidator:
    """格式验证器"""
    
    SKILL_ID = "ETL-TR-05-01"
    SKILL_NAME = "格式验证"
    VERSION = "v1.0.0"
    
    # 正则表达式模式
    PATTERNS = {
        "email": r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
        "phone": r'^1[3-9]\d{9}$',
        "id_card": r'^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$',
        "url": r'^https?://[^\s]+$',
        "ip": r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$',
        "date": r'^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$',
        "datetime": r'^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])\s+(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$',
        "decimal": r'^-?\d+\.?\d*$',
        "integer": r'^-?\d+$'
    }
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行格式验证"""
        df: pd.DataFrame = params.get("data")
        column = params.get("column")
        format_type = params.get("format_type")
        
        if column not in df.columns:
            return {"error": f"列 {column} 不存在"}
        
        if format_type not in FormatValidator.PATTERNS:
            return {"error": f"不支持的格式类型: {format_type}"}
        
        pattern = FormatValidator.PATTERNS[format_type]
        regex = re.compile(pattern)
        
        # 验证格式
        df[f"{column}_valid"] = df[column].apply(
            lambda x: bool(regex.match(str(x))) if pd.notna(x) else False
        )
        
        valid_count = df[f"{column}_valid"].sum()
        invalid_count = len(df) - valid_count
        
        return {
            "data": df,
            "column": column,
            "format_type": format_type,
            "valid_count": valid_count,
            "invalid_count": invalid_count,
            "valid_rate": (valid_count / len(df)) * 100
        }
```

#### 2.5.2 范围验证技能

**技能ID**: ETL-TR-05-02  
**技能名称**: 范围验证  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: qa

**功能说明**: 验证数值字段是否在指定范围内

**技能实现**:
```python
# skills/transform/validators/range_validator.py

import pandas as pd
from typing import Dict, Any

class RangeValidator:
    """范围验证器"""
    
    SKILL_ID = "ETL-TR-05-02"
    SKILL_NAME = "范围验证"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行范围验证"""
        df: pd.DataFrame = params.get("data")
        column = params.get("column")
        min_value = params.get("min_value")
        max_value = params.get("max_value")
        inclusive = params.get("inclusive", True)
        
        if column not in df.columns:
            return {"error": f"列 {column} 不存在"}
        
        # 转换为数值类型
        df[column] = pd.to_numeric(df[column], errors='coerce')
        
        # 验证范围
        if inclusive:
            df[f"{column}_in_range"] = df[column].between(min_value, max_value, inclusive='both')
        else:
            df[f"{column}_in_range"] = (df[column] > min_value) & (df[column] < max_value)
        
        in_range_count = df[f"{column}_in_range"].sum()
        out_of_range_count = len(df) - in_range_count - df[column].isna().sum()
        
        return {
            "data": df,
            "column": column,
            "min_value": min_value,
            "max_value": max_value,
            "in_range_count": in_range_count,
            "out_of_range_count": out_of_range_count,
            "out_of_range_rate": (out_of_range_count / len(df)) * 100
        }
```

#### 2.5.3 业务规则验证技能

**技能ID**: ETL-TR-05-03  
**技能名称**: 业务规则验证  
**版本**: v1.0.0  
**层级**: L3  
**负责人**: expert-biz-doctor

**功能说明**: 根据业务规则验证数据

**技能实现**:
```python
# skills/transform/validators/business_rule_validator.py

import pandas as pd
from typing import Dict, Any, List

class BusinessRuleValidator:
    """业务规则验证器"""
    
    SKILL_ID = "ETL-TR-05-03"
    SKILL_NAME = "业务规则验证"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行业务规则验证"""
        df: pd.DataFrame = params.get("data")
        rules: List[Dict[str, Any]] = params.get("rules", [])
        
        results = {}
        
        for rule in rules:
            rule_name = rule.get("name", "Unnamed Rule")
            condition = rule.get("condition")
            error_message = rule.get("error_message", "不符合业务规则")
            
            try:
                # 执行条件判断
                mask = df.eval(condition)
                df[f"{rule_name}_valid"] = mask
                df[f"{rule_name}_error"] = df[f"{rule_name}_valid"].apply(
                    lambda x: "" if x else error_message
                )
                
                valid_count = mask.sum()
                invalid_count = len(df) - valid_count
                
                results[rule_name] = {
                    "success": True,
                    "valid_count": valid_count,
                    "invalid_count": invalid_count,
                    "valid_rate": (valid_count / len(df)) * 100,
                    "condition": condition
                }
            except Exception as e:
                results[rule_name] = {
                    "success": False,
                    "error": str(e)
                }
        
        return {
            "data": df,
            "rules": rules,
            "results": results,
            "total_valid_rules": sum(1 for r in results.values() if r["success"]),
            "total_rules": len(rules)
        }
```

---

## 三、技能注册信息

### 3.1 数据转换技能清单

| 技能ID | 技能名称 | 类别 | 层级 | 负责人 |
|-------|---------|------|-----|-------|
| ETL-TR-01-01 | 缺失值处理 | 数据清洗 | L1 | data-scientist |
| ETL-TR-01-02 | 异常值处理 | 数据清洗 | L2 | data-scientist |
| ETL-TR-01-03 | 重复数据删除 | 数据清洗 | L1 | data-scientist |
| ETL-TR-02-01 | 数据类型转换 | 格式转换 | L1 | developer |
| ETL-TR-02-02 | 日期格式化 | 格式转换 | L1 | developer |
| ETL-TR-02-03 | 编码转换 | 格式转换 | L2 | developer |
| ETL-TR-03-01 | 字段映射 | 字段处理 | L2 | data-scientist |
| ETL-TR-03-02 | 字段拆分 | 字段处理 | L1 | developer |
| ETL-TR-03-03 | 字段合并 | 字段处理 | L1 | developer |
| ETL-TR-04-01 | 分组聚合 | 数据聚合 | L2 | data-scientist |
| ETL-TR-04-02 | 窗口函数 | 数据聚合 | L3 | math-professor |
| ETL-TR-04-03 | 透视表 | 数据聚合 | L2 | data-scientist |
| ETL-TR-05-01 | 格式验证 | 数据验证 | L2 | qa |
| ETL-TR-05-02 | 范围验证 | 数据验证 | L1 | qa |
| ETL-TR-05-03 | 业务规则验证 | 数据验证 | L3 | expert-biz-doctor |

---

## 四、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含15个数据转换技能的完整设计 | data-scientist + math-professor |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: data-scientist + math-professor  
**状态**: ✅ 完成

