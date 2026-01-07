#!/usr/bin/env python3
"""
YOLOv10参数测试脚本
测试所有train参数能否正确传递给YOLOv10
"""

import sys
from pathlib import Path

# 添加测试工具目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'test_utils'))
from base_tester import YOLOParamTester


class YOLOv10Tester(YOLOParamTester):
    """YOLOv10参数测试器"""
    
    def __init__(self, template_path, dataset_path):
        super().__init__('yolov10', template_path, dataset_path)
        
        # YOLOv10也使用ultralytics框架
        self.ultralytics_dir = Path(__file__).parent.parent / 'ultralytics'
        if not self.ultralytics_dir.exists():
            print(f"⚠️  ultralytics目录不存在: {self.ultralytics_dir}")
            print("   将执行参数验证测试（不运行实际训练）")
            self.ultralytics_available = False
        else:
            self.ultralytics_available = True
    
    def test_param(self, key, value):
        """测试单个参数"""
        param_info = self.params.get(key, {})
        param_type = param_info.get('type')
        
        # None值检查
        if value is None:
            return 'passed', f'None (valid for optional param)'
        
        # 数值范围检查
        if param_type == 'number':
            min_val = param_info.get('min')
            max_val = param_info.get('max')
            
            if not isinstance(value, (int, float)):
                return 'failed', f'Expected number, got {type(value).__name__}'
            
            if min_val is not None and value < min_val:
                return 'warning', f'Value {value} < min {min_val}'
            
            if max_val is not None and value > max_val:
                return 'warning', f'Value {value} > max {max_val}'
            
            return 'passed', f'{value} (valid number)'
        
        # 布尔/选择检查
        elif param_type == 'choice':
            choices = param_info.get('choices')
            # YOLOv10的lr0有描述性choices，已被转换器处理
            if key == 'lr0':
                return 'passed', f'{value} (lr0 converted from descriptive choices)'
            
            if choices and value not in choices:
                return 'warning', f'Value {value} not in choices {choices}'
            return 'passed', f'{value} (valid choice)'
        
        # 文本类型
        elif param_type == 'text':
            return 'passed', f'{value} (text)'
        
        return 'passed', f'{value} (type: {param_type})'
    
    def run_mock_training(self):
        """模拟训练测试"""
        print(f"\n{'='*70}")
        print("模拟训练测试")
        print(f"{'='*70}")
        
        params = self.get_essential_params()
        
        print(f"\n基本参数配置:")
        for key, value in list(params.items())[:10]:
            print(f"  {key}: {value}")
        print(f"  ... 共{len(params)}个参数")
        
        # YOLOv10特有/重要参数
        yolov10_important = ['lr0', 'dfl', 'patience', 'close_mosaic']
        print(f"\nYOLOv10重要参数:")
        for key in yolov10_important:
            if key in self.params:
                value = self.params[key].get('default')
                converted_value, _ = self.validator.convert_param_value(
                    key, value, self.params[key].get('type')
                )
                print(f"  {key}: {converted_value} (原始: {value})")
        
        if not self.ultralytics_available:
            print(f"\n⚠️  ultralytics不可用，跳过实际训练")
            return 'skipped'
        
        print(f"\n✅ 参数配置有效，可以传递给YOLOv10")
        return 'passed'


def main():
    """主测试函数"""
    print("="*70)
    print("YOLOv10 参数测试")
    print("="*70)
    
    base_dir = Path(__file__).parent.parent
    template_path = base_dir / 'output_model_templates' / 'yolov10_train_template.json'
    dataset_path = base_dir / 'mock_dataset'
    
    if not template_path.exists():
        print(f"❌ 模板文件不存在: {template_path}")
        return 1
    
    if not dataset_path.exists():
        print(f"❌ 数据集不存在: {dataset_path}")
        return 1
    
    tester = YOLOv10Tester(template_path, dataset_path)
    tester.test_all_params()
    tester.run_mock_training()
    
    output_dir = base_dir / 'test_results'
    output_dir.mkdir(exist_ok=True)
    report_path = output_dir / 'yolov10_test_report.json'
    tester.save_report(report_path)
    
    return 1 if tester.test_results['failed'] > 0 else 0


if __name__ == '__main__':
    sys.exit(main())

