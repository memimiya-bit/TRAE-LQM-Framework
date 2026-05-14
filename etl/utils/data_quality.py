"""数据质量检查模块"""
from typing import Dict, Any, List, Callable, Tuple, Optional
from datetime import datetime
import re


class DataQualityChecker:
    """数据质量检查器"""

    def __init__(self):
        self.validators = []

    def add_validator(self, validator: Callable[[Dict[str, Any]], bool], error_msg: str):
        """添加验证器"""
        self.validators.append((validator, error_msg))

    def check(self, record: Dict[str, Any]) -> List[str]:
        """检查单条记录的质量"""
        errors = []
        for validator, error_msg in self.validators:
            if not validator(record):
                errors.append(error_msg)
        return errors

    def validate_batch(self, records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """验证批次数据，返回有效数据和错误数据"""
        valid_records = []
        invalid_records = []

        for record in records:
            errors = self.check(record)
            if errors:
                invalid_records.append({
                    'record': record,
                    'errors': errors
                })
            else:
                valid_records.append(record)

        return valid_records, invalid_records


class CommonValidators:
    """常用验证器集合"""

    @staticmethod
    def required_fields(fields: List[str]) -> Callable:
        """检查必填字段"""
        def validator(record: Dict[str, Any]) -> bool:
            return all(field in record and record[field] not in ['', None] for field in fields)
        return validator

    @staticmethod
    def field_type(field: str, expected_type: type) -> Callable:
        """检查字段类型"""
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record:
                return True
            return isinstance(record[field], expected_type)
        return validator

    @staticmethod
    def string_length(field: str, min_len: int = 0, max_len: int = None) -> Callable:
        """检查字符串长度"""
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record or record[field] is None:
                return True
            value = str(record[field])
            if min_len and len(value) < min_len:
                return False
            if max_len and len(value) > max_len:
                return False
            return True
        return validator

    @staticmethod
    def email_format(field: str) -> Callable:
        """检查邮箱格式"""
        pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record or record[field] is None:
                return True
            return bool(re.match(pattern, str(record[field])))
        return validator

    @staticmethod
    def phone_format(field: str) -> Callable:
        """检查手机号格式"""
        pattern = r'^1[3-9]\d{9}$'
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record or record[field] is None:
                return True
            return bool(re.match(pattern, str(record[field])))
        return validator

    @staticmethod
    def range_check(field: str, min_val: float = None, max_val: float = None) -> Callable:
        """检查数值范围"""
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record or record[field] is None:
                return True
            try:
                value = float(record[field])
                if min_val is not None and value < min_val:
                    return False
                if max_val is not None and value > max_val:
                    return False
                return True
            except (ValueError, TypeError):
                return False
        return validator

    @staticmethod
    def date_format(field: str, date_format: str = '%Y-%m-%d') -> Callable:
        """检查日期格式"""
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record or record[field] is None:
                return True
            try:
                datetime.strptime(str(record[field]), date_format)
                return True
            except (ValueError, TypeError):
                return False
        return validator

    @staticmethod
    def pattern_match(field: str, pattern: str) -> Callable:
        """检查正则匹配"""
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record or record[field] is None:
                return True
            return bool(re.match(pattern, str(record[field])))
        return validator

    @staticmethod
    def enum_values(field: str, allowed_values: List[Any]) -> Callable:
        """检查枚举值"""
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record or record[field] is None:
                return True
            return record[field] in allowed_values
        return validator


class AdvancedValidators:
    """高级验证器集合"""

    @staticmethod
    def uniqueness(field: str, seen_values: set) -> Callable:
        """检查字段值唯一性（需要外部状态）"""
        def validator(record: Dict[str, Any]) -> bool:
            if field not in record or record[field] is None:
                return True
            if record[field] in seen_values:
                return False
            seen_values.add(record[field])
            return True
        return validator

    @staticmethod
    def cross_field_dependency(field1: str, field2: str, operator: str = '>') -> Callable:
        """检查跨字段依赖关系"""
        def validator(record: Dict[str, Any]) -> bool:
            if field1 not in record or field2 not in record:
                return True
            try:
                val1, val2 = float(record[field1]), float(record[field2])
                if operator == '>':
                    return val1 > val2
                elif operator == '>=':
                    return val1 >= val2
                elif operator == '<':
                    return val1 < val2
                elif operator == '<=':
                    return val1 <= val2
                elif operator == '==':
                    return val1 == val2
                return True
            except (ValueError, TypeError):
                return True
        return validator

    @staticmethod
    def conditional_required(condition_field: str, required_fields: List[str]) -> Callable:
        """条件必填字段"""
        def validator(record: Dict[str, Any]) -> bool:
            if condition_field not in record or not record[condition_field]:
                return True
            return all(field in record and record[field] not in ['', None] for field in required_fields)
        return validator


class DuplicateChecker:
    """重复数据检测器"""

    def __init__(self, key_fields: List[str]):
        self.key_fields = key_fields
        self.seen_keys = set()

    def check(self, record: Dict[str, Any]) -> bool:
        """检查是否为重复记录"""
        key = tuple(record.get(field) for field in self.key_fields)
        if key in self.seen_keys:
            return False
        self.seen_keys.add(key)
        return True

    def reset(self):
        """重置已见记录缓存"""
        self.seen_keys.clear()


class ConsistencyChecker:
    """数据一致性检查器"""

    @staticmethod
    def check_referential_integrity(
        records: List[Dict[str, Any]],
        foreign_key: str,
        reference_keys: set
    ) -> List[Dict[str, Any]]:
        """检查引用完整性"""
        invalid_records = []
        for record in records:
            if foreign_key in record and record[foreign_key] not in reference_keys:
                invalid_records.append({
                    'record': record,
                    'error': f'外键{foreign_key}值{record[foreign_key]}不存在于引用表中'
                })
        return invalid_records

    @staticmethod
    def check_business_rules(
        records: List[Dict[str, Any]],
        rules: List[Callable[[Dict[str, Any]], Tuple[bool, str]]]
    ) -> List[Dict[str, Any]]:
        """检查业务规则"""
        invalid_records = []
        for record in records:
            for rule in rules:
                is_valid, error_msg = rule(record)
                if not is_valid:
                    invalid_records.append({
                        'record': record,
                        'error': error_msg
                    })
        return invalid_records


class QualityReport:
    """数据质量报告"""

    def __init__(self):
        self.total_records = 0
        self.valid_records = 0
        self.invalid_records = 0
        self.error_details = {}
        self.quality_scores = {}

    def add_result(self, valid: bool, errors: List[str] = None):
        """添加检查结果"""
        self.total_records += 1
        if valid:
            self.valid_records += 1
        else:
            self.invalid_records += 1
            for error in errors or []:
                self.error_details[error] = self.error_details.get(error, 0) + 1

    def add_metric(self, metric_name: str, value: float):
        """添加质量指标"""
        self.quality_scores[metric_name] = value

    def get_report(self) -> Dict[str, Any]:
        """获取报告"""
        return {
            'total_records': self.total_records,
            'valid_records': self.valid_records,
            'invalid_records': self.invalid_records,
            'valid_rate': (self.valid_records / self.total_records * 100) if self.total_records > 0 else 0,
            'error_distribution': self.error_details,
            'quality_scores': self.quality_scores
        }

    def get_summary(self) -> str:
        """获取简洁摘要"""
        rate = (self.valid_records / self.total_records * 100) if self.total_records > 0 else 0
        return f"总记录数: {self.total_records}, 有效: {self.valid_records}, 无效: {self.invalid_records}, 有效率: {rate:.2f}%"