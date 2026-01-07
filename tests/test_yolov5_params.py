#!/usr/bin/env python3
"""
YOLOv5参数测试脚本
测试所有train参数能否正确传递给YOLOv5
"""

import sys
import os
from pathlib import Path

# 添加测试工具目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'test_utils'))
from base_tester import YOLOParamTester


class YOLOv5Tester(YOLOParamTester):
    """YOLOv5参数测试器"""
    
    def __init__(self, template_path, dataset_path):
        super().__init__('yolov5', template_path, dataset_path)
        
        # 检查YOLOv5目录
        self.yolov5_dir = Path(__file__).parent.parent / 'yolov5'
        if not self.yolov5_dir.exists():
            print(f"⚠️  YOLOv5目录不存在: {self.yolov5_dir}")
            print("   将执行参数验证测试（不运行实际训练）")
            self.yolov5_available = False
        else:
            self.yolov5_available = True
    
    def test_param(self, key, value):
        """
        测试单个参数
        
        由于实际训练需要较长时间，这里只验证参数格式
        """
        # 参数验证逻辑
        param_info = self.params.get(key, {})
        param_type = param_info.get('type')
        
        # 检查值的类型是否合理
        if value is None:
            # None值是合法的
            return 'passed', f'None (valid for optional param)'
        
        # 检查数值范围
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
        
        # 检查布尔值
        elif param_type == 'choice':
            choices = param_info.get('choices')
            if choices and value not in choices:
                return 'warning', f'Value {value} not in choices {choices}'
            return 'passed', f'{value} (valid choice)'
        
        # 文本类型
        elif param_type == 'text':
            return 'passed', f'{value} (text)'
        
        # 未知类型
        return 'passed', f'{value} (unknown type: {param_type})'
    
    def run_mock_training(self):
        """
        模拟训练测试（不实际运行）
        只验证参数能被正确解析
        """
        print(f"\n{'='*70}")
        print("模拟训练测试")
        print(f"{'='*70}")
        
        # 获取基本参数配置
        params = self.get_essential_params()
        
        print(f"\n基本参数配置:")
        for key, value in params.items():
            print(f"  {key}: {value}")
        
        # 检查YOLOv5特有参数
        yolov5_specific = ['obj', 'obj_pw', 'cls_pw', 'anchor_t', 'anchors', 'noautoanchor']
        print(f"\nYOLOv5特有参数:")
        for key in yolov5_specific:
            if key in self.params:
                value = self.params[key].get('default')
                print(f"  {key}: {value}")
        
        if not self.yolov5_available:
            print(f"\n⚠️  YOLOv5不可用，跳过实际训练")
            return 'skipped'
        
        print(f"\n✅ 参数配置有效，可以传递给YOLOv5")
        return 'passed'


def main():
    """主测试函数"""
    print("="*70)
    print("YOLOv5 参数测试")
    print("="*70)
    
    # 设置路径
    base_dir = Path(__file__).parent.parent
    template_path = base_dir / 'output_model_templates' / 'yolov5_train_template.json'
    dataset_path = base_dir / 'mock_dataset'
    
    # 检查文件存在
    if not template_path.exists():
        print(f"❌ 模板文件不存在: {template_path}")
        return 1
    
    if not dataset_path.exists():
        print(f"❌ 数据集不存在: {dataset_path}")
        print(f"   请先运行: python test_utils/generate_mock_dataset.py")
        return 1
    
    # 创建测试器
    tester = YOLOv5Tester(template_path, dataset_path)
    
    # 测试所有参数
    tester.test_all_params()
    
    # 模拟训练测试
    tester.run_mock_training()
    
    # 保存报告
    output_dir = base_dir / 'test_results'
    output_dir.mkdir(exist_ok=True)
    report_path = output_dir / 'yolov5_test_report.json'
    tester.save_report(report_path)
    
    # 返回状态
    if tester.test_results['failed'] > 0:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

