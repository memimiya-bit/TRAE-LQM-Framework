"""ETL管道使用示例"""
import os
from datetime import datetime
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from etl import LQMETLPipeline
from etl.utils.monitor import PipelineMonitor, pipeline_monitor

def run_example():
    """运行示例管道"""
    # 配置ETL管道
    config = {
        'name': 'user_data_etl',
        'schedule': 'daily',
        'batch_size': 1000
    }
    
    # 创建管道实例
    pipeline = LQMETLPipeline(config)
    
    # 配置提取器（从文件）
    pipeline.configure_extractor(
        extractor_type='file',
        file_path='data/users.json',
        file_type='json'
    )
    
    # 配置转换器
    def custom_transform(data):
        for record in data:
            record['processed_at'] = datetime.now().isoformat()
            record['status'] = 'processed'
        return data
    
    pipeline.configure_transformer([
        lambda data: [d for d in data if 'id' in d],
        custom_transform
    ])
    
    # 配置加载器（到文件）
    pipeline.configure_loader(
        loader_type='file',
        file_path='data/output/users_processed.json',
        file_type='json',
        mode='w'
    )
    
    # 运行管道
    try:
        metrics = pipeline.run()
        print(f"Pipeline metrics: {metrics}")
        
        # 监控
        monitor = PipelineMonitor()
        monitor.record_metrics(metrics)
        report = monitor.get_performance_report()
        print(f"Performance report: {report}")
        
        # 检查告警
        alerts = monitor.alert_on_anomalies()
        if alerts:
            print(f"Alerts: {alerts}")
        
    except Exception as e:
        print(f"Pipeline failed: {e}")
    finally:
        pipeline.close()

def run_advanced_example():
    """运行高级示例 - 使用容错管道"""
    from etl import FaultTolerantPipeline
    from etl.utils.data_quality import DataQualityChecker, CommonValidators
    
    # 创建测试数据目录
    os.makedirs('data/output', exist_ok=True)
    
    # 创建测试数据
    test_data = [
        {'id': 1, 'name': '张三', 'email': 'zhangsan@example.com'},
        {'id': 2, 'name': '李四', 'email': 'lisi@example.com'},
        {'id': 3, 'name': '王五'},  # 缺少email
        {'id': None, 'name': '赵六', 'email': 'invalid-email'},  # 无效数据
    ]
    
    # 保存测试数据
    import json
    with open('data/users.json', 'w', encoding='utf-8') as f:
        json.dump(test_data, f, ensure_ascii=False)
    
    # 使用容错管道
    config = {
        'name': 'advanced_etl',
        'extractor': 'file',
        'extractor_config': {
            'file_path': 'data/users.json',
            'file_type': 'json'
        },
        'transformers': [
            {'type': 'data_cleaner'}
        ],
        'loader': 'file',
        'loader_config': {
            'file_path': 'data/output/advanced_result.json',
            'file_type': 'json',
            'mode': 'w'
        },
        'max_retries': 3,
        'retry_delay': 1.0
    }
    
    pipeline = FaultTolerantPipeline(config)
    
    try:
        metrics = pipeline.run_with_monitoring()
        print(f"\nAdvanced pipeline metrics: {metrics}")
        
        # 使用数据质量检查器
        checker = DataQualityChecker()
        checker.add_validator(CommonValidators.required_fields(['id', 'name']), '缺少必填字段')
        checker.add_validator(CommonValidators.email_format('email'), '邮箱格式不正确')
        
        valid_data, invalid_data = checker.validate_batch(test_data)
        print(f"\n数据质量检查结果:")
        print(f"有效记录: {len(valid_data)}")
        print(f"无效记录: {len(invalid_data)}")
        
        for invalid in invalid_data:
            print(f"  记录: {invalid['record']}")
            print(f"  错误: {invalid['errors']}")
        
    except Exception as e:
        print(f"Advanced pipeline failed: {e}")

if __name__ == '__main__':
    print("=" * 50)
    print("运行基础示例")
    print("=" * 50)
    run_example()
    
    print("\n" + "=" * 50)
    print("运行高级示例")
    print("=" * 50)
    run_advanced_example()
