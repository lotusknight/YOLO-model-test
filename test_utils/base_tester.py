#!/usr/bin/env python3
"""
测试基类
封装YOLO参数测试的通用逻辑
"""

import json
import time
import sys
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent))
from param_validator import ParamValidator


class YOLOParamTester:
    """YOLO参数测试基类"""
    
    def __init__(self, version: str, template_path: Path, dataset_path: Path):
        """
        Args:
            version: YOLO版本 ('yolov5', 'yolov8', 'yolov10')
            template_path: 模板JSON文件路径
            dataset_path: 数据集目录路径
        """
        self.version = version.lower()
        self.template_path = Path(template_path)
        self.dataset_path = Path(dataset_path)
        
        # 加载参数模板
        self.template_data = self._load_template()
        self.params = self._extract_params()
        
        # 参数验证器
        self.validator = ParamValidator(self.version)
        
        # 测试结果
        self.test_results = {
            'version': self.version,
            'total_params': len(self.params),
            'tested_params': 0,
            'passed': 0,
            'warnings': 0,
            'failed': 0,
            'skipped': 0,
            'test_start_time': None,
            'test_end_time': None,
            'test_duration': None,
            'param_details': {},
            'problem_params': {},
            'errors': []
        }
    
    def _load_template(self) -> Dict:
        """加载模板JSON文件"""
        with open(self.template_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _extract_params(self) -> Dict[str, Dict]:
        """提取参数字典"""
        params = {}
        for param in self.template_data['hyperparameter']:
            params[param['key']] = param
        return params
    
    def convert_params_for_yolo(self, param_subset: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        转换参数为YOLO API格式
        
        Args:
            param_subset: 要转换的参数子集，None则使用所有参数
        
        Returns:
            转换后的参数字典
        """
        if param_subset is None:
            param_subset = self.params
        
        converted = {}
        
        for key, param_info in param_subset.items():
            value = param_info.get('default')
            param_type = param_info.get('type')
            
            # 使用验证器转换值
            converted_value, status = self.validator.convert_param_value(key, value, param_type)
            converted[key] = converted_value
            
            # 记录转换状态
            if status != 'ok':
                self.test_results['param_details'][key] = {
                    'original_value': value,
                    'converted_value': converted_value,
                    'status': status
                }
        
        return converted
    
    def get_cpu_config(self) -> Dict[str, Any]:
        """
        获取CPU优化配置
        
        Returns:
            CPU优化参数字典
        """
        return {
            'device': 'cpu',
            'workers': 0,  # 避免多进程
            'batch': 2,    # 小batch size
            'epochs': 2,   # 只测试2个epoch
            'imgsz': 320,  # 小图像尺寸
            'cache': False,  # 不使用缓存
            'pretrained': False,  # 不下载预训练权重
        }
    
    def test_param(self, key: str, value: Any) -> Tuple[str, str]:
        """
        测试单个参数
        
        Args:
            key: 参数名
            value: 参数值
        
        Returns:
            (status, message)
            status: 'passed', 'warning', 'failed', 'skipped'
        """
        # 这个方法由子类实现
        raise NotImplementedError("子类必须实现test_param方法")
    
    def test_all_params(self):
        """测试所有参数"""
        print(f"\n{'='*70}")
        print(f"{self.version.upper()} 参数测试")
        print(f"{'='*70}")
        print(f"总参数数: {self.test_results['total_params']}")
        print(f"模板文件: {self.template_path}")
        print(f"数据集: {self.dataset_path}")
        
        self.test_results['test_start_time'] = datetime.now().isoformat()
        start_time = time.time()
        
        # 按section分组测试
        sections = {}
        for key, param_info in self.params.items():
            section = param_info.get('section', 'Unknown')
            if section not in sections:
                sections[section] = []
            sections[section].append((key, param_info))
        
        print(f"\n测试分组: {len(sections)}个section")
        
        for section, section_params in sections.items():
            print(f"\n[{section}] - {len(section_params)}个参数")
            
            for key, param_info in section_params:
                value = param_info.get('default')
                param_type = param_info.get('type')
                
                # 转换参数值
                converted_value, conv_status = self.validator.convert_param_value(
                    key, value, param_type
                )
                
                # 测试参数
                try:
                    status, message = self.test_param(key, converted_value)
                    
                    self.test_results['tested_params'] += 1
                    
                    if status == 'passed':
                        self.test_results['passed'] += 1
                        print(f"  ✅ {key}: {message}")
                    elif status == 'warning':
                        self.test_results['warnings'] += 1
                        print(f"  ⚠️  {key}: {message}")
                    elif status == 'failed':
                        self.test_results['failed'] += 1
                        print(f"  ❌ {key}: {message}")
                    elif status == 'skipped':
                        self.test_results['skipped'] += 1
                        print(f"  ⏭️  {key}: {message}")
                    
                    # 记录详情
                    self.test_results['param_details'][key] = {
                        'type': param_type,
                        'default': value,
                        'converted': converted_value,
                        'status': status,
                        'message': message,
                        'conversion_status': conv_status
                    }
                    
                except Exception as e:
                    self.test_results['failed'] += 1
                    self.test_results['tested_params'] += 1
                    error_msg = f"Exception: {str(e)}"
                    print(f"  ❌ {key}: {error_msg}")
                    
                    self.test_results['param_details'][key] = {
                        'status': 'failed',
                        'error': error_msg
                    }
                    self.test_results['errors'].append({
                        'param': key,
                        'error': str(e)
                    })
        
        # 记录测试时间
        end_time = time.time()
        duration = end_time - start_time
        self.test_results['test_end_time'] = datetime.now().isoformat()
        self.test_results['test_duration'] = f"{duration:.2f}s"
        
        # 打印汇总
        self.print_summary()
    
    def print_summary(self):
        """打印测试汇总"""
        print(f"\n{'='*70}")
        print(f"测试汇总 - {self.version.upper()}")
        print(f"{'='*70}")
        print(f"总参数数: {self.test_results['total_params']}")
        print(f"已测试: {self.test_results['tested_params']}")
        print(f"✅ 通过: {self.test_results['passed']}")
        print(f"⚠️  警告: {self.test_results['warnings']}")
        print(f"❌ 失败: {self.test_results['failed']}")
        print(f"⏭️  跳过: {self.test_results['skipped']}")
        print(f"测试时长: {self.test_results['test_duration']}")
        
        if self.test_results['errors']:
            print(f"\n错误详情:")
            for error in self.test_results['errors'][:5]:  # 只显示前5个
                print(f"  • {error['param']}: {error['error']}")
    
    def save_report(self, output_path: Path):
        """保存测试报告"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, indent=2, ensure_ascii=False)
        
        print(f"\n报告已保存: {output_path}")
    
    def get_essential_params(self) -> Dict[str, Any]:
        """
        获取最基本的参数配置（用于快速测试）
        
        Returns:
            基本参数字典
        """
        # CPU配置
        essential = self.get_cpu_config()
        
        # 数据集配置
        essential['data'] = str(self.dataset_path / 'dataset.yaml')
        
        # 基础训练参数（使用模板默认值）
        basic_keys = [
            'epochs', 'lr0', 'momentum', 'weight_decay',
            'box', 'cls', 'warmup_epochs'
        ]
        
        for key in basic_keys:
            if key in self.params and key not in essential:
                value = self.params[key].get('default')
                param_type = self.params[key].get('type')
                converted_value, _ = self.validator.convert_param_value(key, value, param_type)
                essential[key] = converted_value
        
        return essential


if __name__ == '__main__':
    # 测试基类
    print("="*70)
    print("测试基类功能验证")
    print("="*70)
    
    base_dir = Path(__file__).parent.parent
    template_dir = base_dir / 'output_model_templates'
    dataset_dir = base_dir / 'mock_dataset'
    
    # 测试YOLOv8
    tester = YOLOParamTester(
        'yolov8',
        template_dir / 'yolov8_train_template.json',
        dataset_dir
    )
    
    print(f"\n加载的参数数: {len(tester.params)}")
    print(f"CPU配置: {tester.get_cpu_config()}")
    
    # 测试参数转换
    converted = tester.convert_params_for_yolo()
    print(f"\n转换后参数数: {len(converted)}")
    
    # 显示问题参数
    problem_keys = [k for k, v in tester.test_results['param_details'].items()]
    if problem_keys:
        print(f"\n检测到问题参数: {problem_keys}")
    
    print("\n✅ 基类功能验证通过")

