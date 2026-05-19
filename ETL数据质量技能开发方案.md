
# ETL数据质量技能开发方案

&gt; **文档版本**: v1.0
&gt; **创建日期**: 2026-05-11
&gt; **负责人**: data-scientist + qa
&gt; **状态**: ✅ 完成

---

## 一、数据质量技能概述

### 1.1 技能定位

数据质量（Quality）是ETL流程中至关重要的一环，负责确保数据的准确性、完整性、一致性和及时性。本技能库包含以下数据质量能力：

| 能力类型 | 说明 | 技能数量 |
|---------|------|---------|
| 数据质量检查 | 各类数据规则检查和验证 | 6个 |
| 数据质量评估 | 综合评估数据质量指标 | 4个 |
| 数据质量报告 | 生成数据质量报告 | 3个 |
| 数据质量监控 | 实时监控数据质量 | 4个 |

### 1.2 数据质量维度

```
┌─────────────────────────────────────────────────────────────┐
│                    数据质量维度模型                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │ 准确性   │  │ 完整性   │  │ 一致性   │  │ 及时性   │    │
│  │ Accuracy │  │ Completeness│ │Consistency││ Timeliness│    │
│  ├──────────┤  ├──────────┤  ├──────────┤  ├──────────┤    │
│  │ 值正确   │  │ 非空     │  │ 格式一致 │  │ 时效性   │    │
│  │ 精度达标 │  │ 记录完整 │  │ 命名一致 │  │ 新鲜度   │    │
│  │ 逻辑正确 │  │ 字段完整 │  │ 语义一致 │  │ 延迟     │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
│                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                   │
│  │ 唯一性   │  │ 有效性   │  │ 合规性   │                   │
│  │ Uniqueness││ Validity │  │Compliance│                   │
│  ├──────────┤  ├──────────┤  ├──────────┤                   │
│  │ 无重复   │  │ 范围有效 │  │ 符合规则 │                   │
│  │ 主键唯一 │  │ 类型有效 │  │ 符合法规 │                   │
│  │          │  │ 格式有效 │  │          │                   │
│  └──────────┘  └──────────┘  └──────────┘                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、技能详细设计

### 2.1 数据质量检查技能

#### 2.1.1 空值检查技能

**技能ID**: ETL-QU-01-01  
**技能名称**: 空值检查  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: qa

**功能说明**: 检查数据中的空值情况

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| columns | list | ❌ | 全部列 | 需要检查的列名列表 |
| threshold | float | ❌ | 0.0 | 空值比例阈值（超过则标记为不合格） |

**技能实现**:
```python
# skills/quality/checkers/null_checker.py

import pandas as pd
from typing import Dict, Any, List

class NullChecker:
    """空值检查器"""
    
    SKILL_ID = "ETL-QU-01-01"
    SKILL_NAME = "空值检查"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行空值检查"""
        df: pd.DataFrame = params.get("data")
        columns: List[str] = params.get("columns", df.columns.tolist())
        threshold = params.get("threshold", 0.0)
        
        result = {
            "summary": {
                "total_rows": len(df),
                "total_columns": len(columns),
                "overall_status": "pass"
            },
            "details": []
        }
        
        total_null_count = 0
        
        for col in columns:
            null_count = df[col].isnull().sum()
            null_ratio = null_count / len(df) if len(df) > 0 else 0
            is_passed = null_ratio <= threshold
            
            if not is_passed:
                result["summary"]["overall_status"] = "fail"
            
            total_null_count += null_count
            
            result["details"].append({
                "column": col,
                "null_count": null_count,
                "null_ratio": round(null_ratio, 4),
                "threshold": threshold,
                "status": "pass" if is_passed else "fail"
            })
        
        result["summary"]["total_null_count"] = total_null_count
        result["summary"]["overall_null_ratio"] = round(total_null_count / (len(df) * len(columns)), 4)
        
        return result
```

#### 2.1.2 数据类型检查技能

**技能ID**: ETL-QU-01-02  
**技能名称**: 数据类型检查  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: qa

**功能说明**: 检查数据类型是否符合预期

**技能实现**:
```python
# skills/quality/checkers/type_checker.py

import pandas as pd
from typing import Dict, Any, List

class TypeChecker:
    """数据类型检查器"""
    
    SKILL_ID = "ETL-QU-01-02"
    SKILL_NAME = "数据类型检查"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行数据类型检查"""
        df: pd.DataFrame = params.get("data")
        expected_types: Dict[str, str] = params.get("expected_types", {})
        
        result = {
            "summary": {
                "total_columns": len(expected_types),
                "passed_count": 0,
                "failed_count": 0,
                "overall_status": "pass"
            },
            "details": []
        }
        
        for col, expected_type in expected_types.items():
            if col not in df.columns:
                result["details"].append({
                    "column": col,
                    "actual_type": "column_not_found",
                    "expected_type": expected_type,
                    "status": "fail",
                    "message": "列不存在"
                })
                result["summary"]["failed_count"] += 1
                continue
            
            actual_type = str(df[col].dtype)
            
            # 类型匹配逻辑
            is_match = False
            if expected_type.lower() == "numeric":
                is_match = df[col].dtype in ['int64', 'float64']
            elif expected_type.lower() == "string":
                is_match = df[col].dtype == 'object'
            elif expected_type.lower() == "datetime":
                is_match = 'datetime' in actual_type.lower()
            else:
                is_match = actual_type == expected_type
            
            status = "pass" if is_match else "fail"
            
            if status == "fail":
                result["summary"]["failed_count"] += 1
            else:
                result["summary"]["passed_count"] += 1
            
            result["details"].append({
                "column": col,
                "actual_type": actual_type,
                "expected_type": expected_type,
                "status": status,
                "message": "类型匹配" if is_match else f"类型不匹配: 期望{expected_type}, 实际{actual_type}"
            })
        
        result["summary"]["overall_status"] = "pass" if result["summary"]["failed_count"] == 0 else "fail"
        
        return result
```

#### 2.1.3 范围检查技能

**技能ID**: ETL-QU-01-03  
**技能名称**: 范围检查  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: qa

**功能说明**: 检查数值型字段是否在指定范围内

**技能实现**:
```python
# skills/quality/checkers/range_checker.py

import pandas as pd
from typing import Dict, Any

class RangeChecker:
    """范围检查器"""
    
    SKILL_ID = "ETL-QU-01-03"
    SKILL_NAME = "范围检查"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行范围检查"""
        df: pd.DataFrame = params.get("data")
        column = params.get("column")
        min_val = params.get("min_val")
        max_val = params.get("max_val")
        include_min = params.get("include_min", True)
        include_max = params.get("include_max", True)
        
        if column not in df.columns:
            return {"error": f"列 {column} 不存在"}
        
        result = {
            "summary": {
                "column": column,
                "min_expected": min_val,
                "max_expected": max_val,
                "total_rows": len(df),
                "out_of_range_count": 0,
                "out_of_range_ratio": 0.0,
                "status": "pass"
            },
            "details": []
        }
        
        # 构建过滤条件
        mask = df[column].notnull()
        
        if min_val is not None:
            if include_min:
                mask &= df[column] >= min_val
            else:
                mask &= df[column] > min_val
        
        if max_val is not None:
            if include_max:
                mask &= df[column] <= max_val
            else:
                mask &= df[column] < max_val
        
        out_of_range_df = df[~mask]
        out_of_range_count = len(out_of_range_df)
        
        result["summary"]["out_of_range_count"] = out_of_range_count
        result["summary"]["out_of_range_ratio"] = round(out_of_range_count / len(df), 4) if len(df) > 0 else 0
        result["summary"]["status"] = "pass" if out_of_range_count == 0 else "fail"
        
        # 获取超出范围的样本
        if out_of_range_count > 0:
            samples = out_of_range_df[column].head(10).tolist()
            result["details"].append({
                "sample_out_of_range_values": samples,
                "total_out_of_range": out_of_range_count
            })
        
        return result
```

#### 2.1.4 唯一性检查技能

**技能ID**: ETL-QU-01-04  
**技能名称**: 唯一性检查  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: qa

**功能说明**: 检查字段值是否唯一

**技能实现**:
```python
# skills/quality/checkers/uniqueness_checker.py

import pandas as pd
from typing import Dict, Any, List

class UniquenessChecker:
    """唯一性检查器"""
    
    SKILL_ID = "ETL-QU-01-04"
    SKILL_NAME = "唯一性检查"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行唯一性检查"""
        df: pd.DataFrame = params.get("data")
        columns: List[str] = params.get("columns", [])
        
        if not columns:
            return {"error": "必须指定检查的列"}
        
        result = {
            "summary": {
                "columns": columns,
                "total_rows": len(df),
                "duplicate_count": 0,
                "duplicate_ratio": 0.0,
                "status": "pass"
            },
            "details": []
        }
        
        # 检查多列组合唯一性
        subset_df = df[columns].dropna()
        original_count = len(subset_df)
        unique_count = len(subset_df.drop_duplicates())
        duplicate_count = original_count - unique_count
        
        result["summary"]["duplicate_count"] = duplicate_count
        result["summary"]["duplicate_ratio"] = round(duplicate_count / original_count, 4) if original_count > 0 else 0
        result["summary"]["status"] = "pass" if duplicate_count == 0 else "fail"
        
        # 获取重复记录样本
        if duplicate_count > 0:
            duplicates = subset_df[subset_df.duplicated(keep=False)]
            sample_duplicates = duplicates.head(5).to_dict('records')
            result["details"].append({
                "sample_duplicates": sample_duplicates,
                "total_duplicates": duplicate_count
            })
        
        return result
```

#### 2.1.5 格式检查技能

**技能ID**: ETL-QU-01-05  
**技能名称**: 格式检查  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: qa

**功能说明**: 使用正则表达式检查字段格式

**技能实现**:
```python
# skills/quality/checkers/format_checker.py

import pandas as pd
import re
from typing import Dict, Any, List

class FormatChecker:
    """格式检查器"""
    
    SKILL_ID = "ETL-QU-01-05"
    SKILL_NAME = "格式检查"
    VERSION = "v1.0.0"
    
    # 预定义格式模式
    PREDEFINED_PATTERNS = {
        "email": r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
        "phone": r'^1[3-9]\d{9}$',
        "id_card": r'^\d{17}[\dXx]$',
        "url": r'^https?://[^\s]+$',
        "ip_v4": r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$',
        "date_iso": r'^\d{4}-\d{2}-\d{2}$',
        "datetime_iso": r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$'
    }
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行格式检查"""
        df: pd.DataFrame = params.get("data")
        column = params.get("column")
        pattern_type = params.get("pattern_type")
        custom_pattern = params.get("pattern")
        
        if column not in df.columns:
            return {"error": f"列 {column} 不存在"}
        
        # 获取正则表达式
        if pattern_type and pattern_type in FormatChecker.PREDEFINED_PATTERNS:
            pattern = FormatChecker.PREDEFINED_PATTERNS[pattern_type]
        elif custom_pattern:
            pattern = custom_pattern
        else:
            return {"error": "必须指定pattern_type或custom_pattern"}
        
        result = {
            "summary": {
                "column": column,
                "pattern_type": pattern_type,
                "total_rows": len(df),
                "valid_count": 0,
                "invalid_count": 0,
                "valid_ratio": 0.0,
                "status": "pass"
            },
            "details": []
        }
        
        # 执行格式检查
        mask = df[column].astype(str).apply(lambda x: bool(re.match(pattern, str(x))))
        valid_count = mask.sum()
        invalid_count = len(df) - valid_count
        
        result["summary"]["valid_count"] = valid_count
        result["summary"]["invalid_count"] = invalid_count
        result["summary"]["valid_ratio"] = round(valid_count / len(df), 4) if len(df) > 0 else 0
        result["summary"]["status"] = "pass" if invalid_count == 0 else "fail"
        
        # 获取无效值样本
        if invalid_count > 0:
            invalid_values = df[~mask][column].head(10).tolist()
            result["details"].append({
                "sample_invalid_values": invalid_values,
                "total_invalid": invalid_count
            })
        
        return result
```

#### 2.1.6 业务规则检查技能

**技能ID**: ETL-QU-01-06  
**技能名称**: 业务规则检查  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 检查数据是否符合业务规则

**技能实现**:
```python
# skills/quality/checkers/business_rule_checker.py

import pandas as pd
from typing import Dict, Any, List

class BusinessRuleChecker:
    """业务规则检查器"""
    
    SKILL_ID = "ETL-QU-01-06"
    SKILL_NAME = "业务规则检查"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行业务规则检查"""
        df: pd.DataFrame = params.get("data")
        rules: List[Dict[str, Any]] = params.get("rules", [])
        
        result = {
            "summary": {
                "total_rules": len(rules),
                "passed_rules": 0,
                "failed_rules": 0,
                "overall_status": "pass"
            },
            "details": []
        }
        
        for rule in rules:
            rule_name = rule.get("name", "未命名规则")
            condition = rule.get("condition")
            description = rule.get("description", "")
            
            try:
                # 使用eval执行条件表达式
                mask = df.eval(condition)
                passed_count = mask.sum()
                failed_count = len(df) - passed_count
                status = "pass" if failed_count == 0 else "fail"
                
                if status == "fail":
                    result["summary"]["failed_rules"] += 1
                else:
                    result["summary"]["passed_rules"] += 1
                
                result["details"].append({
                    "rule_name": rule_name,
                    "description": description,
                    "condition": condition,
                    "passed_count": passed_count,
                    "failed_count": failed_count,
                    "status": status
                })
            except Exception as e:
                result["summary"]["failed_rules"] += 1
                result["details"].append({
                    "rule_name": rule_name,
                    "description": description,
                    "condition": condition,
                    "status": "error",
                    "error_message": str(e)
                })
        
        result["summary"]["overall_status"] = "pass" if result["summary"]["failed_rules"] == 0 else "fail"
        
        return result
```

---

### 2.2 数据质量评估技能

#### 2.2.1 数据质量综合评估技能

**技能ID**: ETL-QU-02-01  
**技能名称**: 数据质量综合评估  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: data-scientist

**功能说明**: 对数据进行多维度质量评估

**输入参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|-------|------|-----|-------|-----|
| data | DataFrame | ✅ | - | 输入数据 |
| weights | dict | ❌ | 默认权重 | 各维度权重 |

**技能实现**:
```python
# skills/quality/assessors/comprehensive_assessor.py

import pandas as pd
from typing import Dict, Any

class ComprehensiveAssessor:
    """数据质量综合评估器"""
    
    SKILL_ID = "ETL-QU-02-01"
    SKILL_NAME = "数据质量综合评估"
    VERSION = "v1.0.0"
    
    DEFAULT_WEIGHTS = {
        "completeness": 0.25,
        "accuracy": 0.20,
        "consistency": 0.15,
        "uniqueness": 0.20,
        "validity": 0.20
    }
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行数据质量综合评估"""
        df: pd.DataFrame = params.get("data")
        weights = params.get("weights", ComprehensiveAssessor.DEFAULT_WEIGHTS)
        
        result = {
            "summary": {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "overall_score": 0.0,
                "overall_grade": "Unknown"
            },
            "dimensions": {}
        }
        
        # 完整性评估
        total_cells = len(df) * len(df.columns)
        null_cells = df.isnull().sum().sum()
        completeness = 1 - (null_cells / total_cells) if total_cells > 0 else 0
        result["dimensions"]["completeness"] = {
            "score": round(completeness, 4),
            "weight": weights.get("completeness", 0),
            "contribution": round(completeness * weights.get("completeness", 0), 4),
            "details": {"null_cells": null_cells, "total_cells": total_cells}
        }
        
        # 准确性评估（基于数值类型的统计特征）
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        if len(numeric_cols) > 0:
            # 计算变异系数，衡量数据的稳定性
            cv_sum = 0
            count = 0
            for col in numeric_cols:
                if df[col].std() > 0 and df[col].mean() != 0:
                    cv_sum += abs(df[col].std() / df[col].mean())
                    count += 1
            avg_cv = cv_sum / count if count > 0 else 0
            # 变异系数越小，准确性越高
            accuracy = max(0, 1 - avg_cv)
        else:
            accuracy = 0.95  # 默认值
        
        result["dimensions"]["accuracy"] = {
            "score": round(accuracy, 4),
            "weight": weights.get("accuracy", 0),
            "contribution": round(accuracy * weights.get("accuracy", 0), 4),
            "details": {"numeric_columns": len(numeric_cols)}
        }
        
        # 一致性评估（基于列值的熵）
        consistency = 0.0
        if len(df.columns) > 0:
            for col in df.columns[:min(10, len(df.columns))]:  # 最多检查10列
                value_counts = df[col].value_counts(normalize=True)
                if len(value_counts) > 1:
                    # 熵值越小，一致性越高
                    entropy = -(value_counts * value_counts.apply(lambda x: x * (x > 0 and __import__('math').log2(x) or 0))).sum()
                    consistency += (1 - entropy / __import__('math').log2(len(value_counts))) / min(10, len(df.columns))
        
        result["dimensions"]["consistency"] = {
            "score": round(consistency, 4),
            "weight": weights.get("consistency", 0),
            "contribution": round(consistency * weights.get("consistency", 0), 4),
            "details": {}
        }
        
        # 唯一性评估
        unique_ratio = 0.0
        for col in df.columns[:min(5, len(df.columns))]:  # 最多检查5列
            unique_ratio += df[col].nunique() / len(df) if len(df) > 0 else 0
        
        uniqueness = unique_ratio / min(5, len(df.columns)) if len(df.columns) > 0 else 0
        
        result["dimensions"]["uniqueness"] = {
            "score": round(uniqueness, 4),
            "weight": weights.get("uniqueness", 0),
            "contribution": round(uniqueness * weights.get("uniqueness", 0), 4),
            "details": {}
        }
        
        # 有效性评估（基于数据类型是否合理）
        validity = 0.0
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                # 数值列不应有极端值
                if not df[col].empty:
                    q1 = df[col].quantile(0.25)
                    q3 = df[col].quantile(0.75)
                    iqr = q3 - q1
                    outliers = df[(df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)]
                    validity += (1 - len(outliers) / len(df)) / len(df.columns)
        
        result["dimensions"]["validity"] = {
            "score": round(validity, 4),
            "weight": weights.get("validity", 0),
            "contribution": round(validity * weights.get("validity", 0), 4),
            "details": {}
        }
        
        # 计算综合得分
        overall_score = sum(
            result["dimensions"][dim]["contribution"]
            for dim in result["dimensions"]
        )
        result["summary"]["overall_score"] = round(overall_score, 4)
        
        # 评定等级
        if overall_score >= 0.9:
            result["summary"]["overall_grade"] = "A"
        elif overall_score >= 0.8:
            result["summary"]["overall_grade"] = "B"
        elif overall_score >= 0.7:
            result["summary"]["overall_grade"] = "C"
        elif overall_score >= 0.6:
            result["summary"]["overall_grade"] = "D"
        else:
            result["summary"]["overall_grade"] = "F"
        
        return result
```

#### 2.2.2 数据质量得分计算技能

**技能ID**: ETL-QU-02-02  
**技能名称**: 数据质量得分计算  
**版本**: v1.0.0  
**层级**: L1  
**负责人**: data-scientist

**功能说明**: 计算单个数据质量维度的得分

**技能实现**:
```python
# skills/quality/assessors/score_calculator.py

import pandas as pd
from typing import Dict, Any

class ScoreCalculator:
    """数据质量得分计算器"""
    
    SKILL_ID = "ETL-QU-02-02"
    SKILL_NAME = "数据质量得分计算"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行数据质量得分计算"""
        df: pd.DataFrame = params.get("data")
        metric = params.get("metric", "completeness")
        
        if metric == "completeness":
            # 完整性得分
            total_cells = len(df) * len(df.columns)
            null_cells = df.isnull().sum().sum()
            score = 1 - (null_cells / total_cells) if total_cells > 0 else 0
            details = {"null_cells": null_cells, "total_cells": total_cells}
            
        elif metric == "uniqueness":
            # 唯一性得分（基于主键列）
            unique_score = 0
            count = 0
            for col in df.columns:
                unique_ratio = df[col].nunique() / len(df) if len(df) > 0 else 0
                unique_score += unique_ratio
                count += 1
            score = unique_score / count if count > 0 else 0
            details = {"columns_checked": count}
            
        elif metric == "timeliness":
            # 时效性得分（基于日期字段）
            date_cols = df.select_dtypes(include=['datetime64']).columns
            if len(date_cols) > 0:
                latest_date = df[date_cols].max().max()
                from datetime import datetime
                days_old = (datetime.now() - latest_date).days
                score = max(0, 1 - days_old / 365)
            else:
                score = 0.9  # 默认值
            details = {"date_columns": len(date_cols)}
            
        elif metric == "validity":
            # 有效性得分
            validity_score = 0
            count = 0
            for col in df.columns:
                if df[col].dtype in ['int64', 'float64']:
                    # 检查是否有异常值
                    if not df[col].empty:
                        q1 = df[col].quantile(0.25)
                        q3 = df[col].quantile(0.75)
                        iqr = q3 - q1
                        outliers = df[(df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)]
                        validity_score += (1 - len(outliers) / len(df))
                        count += 1
            score = validity_score / count if count > 0 else 0.9
            details = {"numeric_columns_checked": count}
            
        else:
            return {"error": f"未知的度量类型: {metric}"}
        
        return {
            "metric": metric,
            "score": round(score, 4),
            "grade": ScoreCalculator._get_grade(score),
            "details": details
        }
    
    @staticmethod
    def _get_grade(score: float) -> str:
        """根据得分获取等级"""
        if score >= 0.9:
            return "A"
        elif score >= 0.8:
            return "B"
        elif score >= 0.7:
            return "C"
        elif score >= 0.6:
            return "D"
        else:
            return "F"
```

---

### 2.3 数据质量报告技能

#### 2.3.1 数据质量报告生成技能

**技能ID**: ETL-QU-03-01  
**技能名称**: 数据质量报告生成  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: analyst

**功能说明**: 生成完整的数据质量报告

**技能实现**:
```python
# skills/quality/reports/report_generator.py

import pandas as pd
from typing import Dict, Any
from datetime import datetime

class ReportGenerator:
    """数据质量报告生成器"""
    
    SKILL_ID = "ETL-QU-03-01"
    SKILL_NAME = "数据质量报告生成"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """生成数据质量报告"""
        df: pd.DataFrame = params.get("data")
        report_name = params.get("report_name", "数据质量报告")
        source_name = params.get("source_name", "未知数据源")
        
        # 基本信息
        report = {
            "report_name": report_name,
            "source_name": source_name,
            "generated_at": datetime.now().isoformat(),
            "data_summary": {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "column_names": df.columns.tolist(),
                "data_types": df.dtypes.astype(str).to_dict()
            },
            "quality_dimensions": {},
            "recommendations": []
        }
        
        # 完整性分析
        total_cells = len(df) * len(df.columns)
        null_cells = df.isnull().sum().sum()
        completeness_score = 1 - (null_cells / total_cells) if total_cells > 0 else 0
        
        report["quality_dimensions"]["completeness"] = {
            "score": round(completeness_score, 4),
            "grade": ReportGenerator._get_grade(completeness_score),
            "details": {
                "null_cells": null_cells,
                "total_cells": total_cells,
                "column_null_ratios": df.isnull().mean().round(4).to_dict()
            }
        }
        
        # 唯一性分析
        unique_scores = {}
        for col in df.columns[:min(10, len(df.columns))]:
            unique_scores[col] = df[col].nunique() / len(df) if len(df) > 0 else 0
        avg_uniqueness = sum(unique_scores.values()) / len(unique_scores) if unique_scores else 0
        
        report["quality_dimensions"]["uniqueness"] = {
            "score": round(avg_uniqueness, 4),
            "grade": ReportGenerator._get_grade(avg_uniqueness),
            "details": {"column_unique_ratios": unique_scores}
        }
        
        # 有效性分析
        validity_issues = {}
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                if not df[col].empty:
                    q1 = df[col].quantile(0.25)
                    q3 = df[col].quantile(0.75)
                    iqr = q3 - q1
                    outliers = df[(df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)]
                    if len(outliers) > 0:
                        validity_issues[col] = {
                            "outlier_count": len(outliers),
                            "outlier_ratio": round(len(outliers) / len(df), 4)
                        }
        
        report["quality_dimensions"]["validity"] = {
            "score": round(1 - len(validity_issues) / len(df.columns), 4),
            "grade": ReportGenerator._get_grade(1 - len(validity_issues) / len(df.columns)),
            "details": {"outlier_columns": validity_issues}
        }
        
        # 生成建议
        if completeness_score < 0.9:
            report["recommendations"].append("发现较多空值，请检查数据源完整性")
        
        if avg_uniqueness < 0.8:
            report["recommendations"].append("部分列重复值较多，建议检查数据去重逻辑")
        
        if validity_issues:
            report["recommendations"].append(f"发现{len(validity_issues)}列存在异常值，建议进行数据清洗")
        
        # 综合得分
        avg_score = (completeness_score + avg_uniqueness + (1 - len(validity_issues) / len(df.columns))) / 3
        report["overall_score"] = round(avg_score, 4)
        report["overall_grade"] = ReportGenerator._get_grade(avg_score)
        
        return report
    
    @staticmethod
    def _get_grade(score: float) -> str:
        """根据得分获取等级"""
        if score >= 0.9:
            return "A"
        elif score >= 0.8:
            return "B"
        elif score >= 0.7:
            return "C"
        elif score >= 0.6:
            return "D"
        else:
            return "F"
```

---

### 2.4 数据质量监控技能

#### 2.4.1 数据质量阈值监控技能

**技能ID**: ETL-QU-04-01  
**技能名称**: 数据质量阈值监控  
**版本**: v1.0.0  
**层级**: L2  
**负责人**: devops

**功能说明**: 监控数据质量指标是否超过阈值

**技能实现**:
```python
# skills/quality/monitors/threshold_monitor.py

import pandas as pd
from typing import Dict, Any

class ThresholdMonitor:
    """数据质量阈值监控器"""
    
    SKILL_ID = "ETL-QU-04-01"
    SKILL_NAME = "数据质量阈值监控"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行阈值监控"""
        df: pd.DataFrame = params.get("data")
        thresholds: Dict[str, Dict[str, float]] = params.get("thresholds", {})
        
        result = {
            "summary": {
                "monitored_metrics": len(thresholds),
                "alerts_triggered": 0,
                "status": "pass"
            },
            "alerts": []
        }
        
        for metric_name, config in thresholds.items():
            threshold_type = config.get("type", "max")
            threshold_value = config.get("value", 0.0)
            column = config.get("column")
            
            if metric_name == "null_ratio":
                if column:
                    actual_value = df[column].isnull().mean()
                else:
                    actual_value = df.isnull().mean().mean()
                
                if threshold_type == "max" and actual_value > threshold_value:
                    result["alerts"].append({
                        "metric": metric_name,
                        "column": column,
                        "threshold_type": threshold_type,
                        "threshold": threshold_value,
                        "actual": round(actual_value, 4),
                        "message": f"空值比例 {round(actual_value*100, 2)}% 超过阈值 {threshold_value*100}%"
                    })
                    result["summary"]["alerts_triggered"] += 1
            
            elif metric_name == "duplicate_ratio":
                if column:
                    actual_value = 1 - df[column].nunique() / len(df)
                else:
                    actual_value = 0
                    for col in df.columns[:5]:
                        actual_value += (1 - df[col].nunique() / len(df)) / 5
                
                if threshold_type == "max" and actual_value > threshold_value:
                    result["alerts"].append({
                        "metric": metric_name,
                        "column": column,
                        "threshold_type": threshold_type,
                        "threshold": threshold_value,
                        "actual": round(actual_value, 4),
                        "message": f"重复比例 {round(actual_value*100, 2)}% 超过阈值 {threshold_value*100}%"
                    })
                    result["summary"]["alerts_triggered"] += 1
            
            elif metric_name == "outlier_ratio":
                if column and df[column].dtype in ['int64', 'float64']:
                    q1 = df[column].quantile(0.25)
                    q3 = df[column].quantile(0.75)
                    iqr = q3 - q1
                    outliers = df[(df[column] < q1 - 1.5 * iqr) | (df[column] > q3 + 1.5 * iqr)]
                    actual_value = len(outliers) / len(df)
                    
                    if threshold_type == "max" and actual_value > threshold_value:
                        result["alerts"].append({
                            "metric": metric_name,
                            "column": column,
                            "threshold_type": threshold_type,
                            "threshold": threshold_value,
                            "actual": round(actual_value, 4),
                            "message": f"异常值比例 {round(actual_value*100, 2)}% 超过阈值 {threshold_value*100}%"
                        })
                        result["summary"]["alerts_triggered"] += 1
        
        result["summary"]["status"] = "fail" if result["summary"]["alerts_triggered"] > 0 else "pass"
        
        return result
```

#### 2.4.2 数据质量趋势监控技能

**技能ID**: ETL-QU-04-02  
**技能名称**: 数据质量趋势监控  
**版本**: v1.0.0  
**层级**: L3  
**负责人**: devops

**功能说明**: 监控数据质量指标的变化趋势

**技能实现**:
```python
# skills/quality/monitors/trend_monitor.py

import pandas as pd
from typing import Dict, Any, List

class TrendMonitor:
    """数据质量趋势监控器"""
    
    SKILL_ID = "ETL-QU-04-02"
    SKILL_NAME = "数据质量趋势监控"
    VERSION = "v1.0.0"
    
    @staticmethod
    def execute(params: Dict[str, Any]) -> Dict[str, Any]:
        """执行趋势监控"""
        history_data: List[Dict[str, Any]] = params.get("history_data", [])
        current_metrics: Dict[str, float] = params.get("current_metrics", {})
        trend_window = params.get("trend_window", 7)
        
        result = {
            "summary": {
                "history_points": len(history_data),
                "trend_status": "stable",
                "degradation_detected": False
            },
            "trends": {}
        }
        
        if len(history_data) < 2:
            return result
        
        # 计算趋势
        for metric_name, current_value in current_metrics.items():
            # 获取历史数据
            history_values = [
                h.get(metric_name) for h in history_data[-trend_window:]
                if h.get(metric_name) is not None
            ]
            
            if len(history_values) < 2:
                continue
            
            # 计算简单移动平均
            avg_history = sum(history_values) / len(history_values)
            
            # 计算变化率
            change_rate = (current_value - avg_history) / avg_history if avg_history != 0 else 0
            
            # 判断趋势
            trend = "stable"
            if change_rate > 0.1:
                trend = "improving"
            elif change_rate < -0.1:
                trend = "degrading"
                result["summary"]["degradation_detected"] = True
            
            result["trends"][metric_name] = {
                "current_value": current_value,
                "historical_average": avg_history,
                "change_rate": round(change_rate, 4),
                "trend": trend,
                "alert": trend == "degrading"
            }
        
        result["summary"]["trend_status"] = "degrading" if result["summary"]["degradation_detected"] else "stable"
        
        return result
```

---

## 三、技能注册信息

### 3.1 数据质量技能清单

| 技能ID | 技能名称 | 类别 | 层级 | 负责人 |
|-------|---------|------|-----|-------|
| ETL-QU-01-01 | 空值检查 | 质量检查 | L1 | qa |
| ETL-QU-01-02 | 数据类型检查 | 质量检查 | L1 | qa |
| ETL-QU-01-03 | 范围检查 | 质量检查 | L1 | qa |
| ETL-QU-01-04 | 唯一性检查 | 质量检查 | L1 | qa |
| ETL-QU-01-05 | 格式检查 | 质量检查 | L2 | qa |
| ETL-QU-01-06 | 业务规则检查 | 质量检查 | L2 | data-scientist |
| ETL-QU-02-01 | 数据质量综合评估 | 质量评估 | L2 | data-scientist |
| ETL-QU-02-02 | 数据质量得分计算 | 质量评估 | L1 | data-scientist |
| ETL-QU-03-01 | 数据质量报告生成 | 质量报告 | L2 | analyst |
| ETL-QU-04-01 | 数据质量阈值监控 | 质量监控 | L2 | devops |
| ETL-QU-04-02 | 数据质量趋势监控 | 质量监控 | L3 | devops |

---

## 四、版本历史

| 版本 | 日期 | 更新内容 | 负责人 |
|-----|------|---------|-------|
| v1.0 | 2026-05-11 | 初始版本，包含11个数据质量技能的完整设计 | data-scientist + qa |

---

**文档版本**: v1.0  
**创建日期**: 2026-05-11  
**最后更新**: 2026-05-11  
**维护者**: data-scientist + qa  
**状态**: ✅ 完成

