#!/usr/bin/env python3
"""
参数验证器和转换器
检测并修复模板参数中的类型不匹配和特殊值问题
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple


class ParamValidator:
    """参数验证和转换类"""
    
    # 已知的问题参数及其修复规则
    KNOWN_ISSUES = {
        'yolov5': {
            'resume': {'issue': 'type_mismatch', 'expected_type': bool},
            'freeze': {'issue': 'special_value', 'expected_type': None},
            'resume_evolve': {'issue': 'null_value', 'expected_type': None}
        },
        'yolov8': {
            'pretrained': {'issue': 'type_mismatch', 'expected_type': bool},
            'compile': {'issue': 'type_mismatch', 'expected_type': bool},
            'freeze': {'issue': 'null_value', 'expected_type': None}
        },
        'yolov10': {
            'pretrained': {'issue': 'type_mismatch', 'expected_type': bool},
            'lr0': {'issue': 'descriptive_choice', 'expected_type': float},
            'freeze': {'issue': 'null_value', 'expected_type': None}
        }
    }
    
    def __init__(self, version: str):
        """
        Args:
            version: YOLO版本 ('yolov5', 'yolov8', 'yolov10')
        """
        self.version = version.lower()
        self.issues_found = []
    
    def convert_param_value(self, key: str, value: Any, param_type: str) -> Tuple[Any, str]:
        """
        转换参数值，处理特殊情况
        
        Args:
            key: 参数名
            value: 参数值
            param_type: 参数类型
        
        Returns:
            (转换后的值, 状态信息)
            状态: 'ok', 'warning', 'converted'
        """
        original_value = value
        status = 'ok'
        
        # 1. 布尔值伪装成text的情况
        if param_type == 'text' and isinstance(value, bool):
            status = 'warning'
            self.issues_found.append({
                'key': key,
                'issue': 'type_mismatch',
                'detail': f"type={param_type} but value={value} (bool)",
                'action': '直接使用布尔值'
            })
            return value, status
        
        # 2. freeze参数的特殊处理
        if key == 'freeze':
            if value == '[0]':
                # YOLOv5的'[0]'字符串转为None
                status = 'converted'
                self.issues_found.append({
                    'key': key,
                    'issue': 'special_string_value',
                    'detail': f"value='[0]'",
                    'action': '转换为None'
                })
                return None, status
            elif value == 'None' or value is None:
                status = 'converted'
                return None, status
        
        # 3. YOLOv10的lr0特殊处理 - 忽略描述性choices，使用数值
        if key == 'lr0' and self.version == 'yolov10':
            if isinstance(value, (int, float)):
                # 有描述性choices但传入了正确的数值
                status = 'warning'
                self.issues_found.append({
                    'key': key,
                    'issue': 'descriptive_choice',
                    'detail': "choices=['SGD=1E-2', 'Adam=1E-3)']但实际需要数值",
                    'action': '使用数值而非描述性字符串'
                })
                return value, status
        
        # 4. resume_evolve和其他None值的处理
        if value is None or value == 'None':
            if value == 'None':
                status = 'converted'
                self.issues_found.append({
                    'key': key,
                    'issue': 'string_none',
                    'detail': "value='None' (string)",
                    'action': '转换为None'
                })
            return None, status
        
        # 5. 字符串类型的布尔choices (amp in YOLOv10)
        if param_type == 'choice' and isinstance(value, str):
            if value in ['True', 'False']:
                status = 'converted'
                converted = value == 'True'
                self.issues_found.append({
                    'key': key,
                    'issue': 'string_boolean',
                    'detail': f"value='{value}' (string)",
                    'action': f'转换为{converted} (bool)'
                })
                return converted, status
        
        return value, status
    
    def validate_and_convert_params(self, params: Dict[str, Any]) -> Tuple[Dict[str, Any], List[Dict]]:
        """
        验证并转换所有参数
        
        Args:
            params: 参数字典 {key: {'default': ..., 'type': ..., ...}}
        
        Returns:
            (转换后的参数字典, 问题列表)
        """
        converted_params = {}
        self.issues_found = []
        
        for key, param_info in params.items():
            value = param_info.get('default')
            param_type = param_info.get('type')
            
            converted_value, status = self.convert_param_value(key, value, param_type)
            
            converted_params[key] = {
                **param_info,
                'default': converted_value,
                'conversion_status': status
            }
        
        return converted_params, self.issues_found
    
    def load_template(self, template_path: Path) -> Dict:
        """加载模板JSON文件"""
        with open(template_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_validation_report(self) -> Dict:
        """
        生成验证报告
        
        Returns:
            包含问题统计和详情的报告字典
        """
        issue_types = {}
        for issue in self.issues_found:
            issue_type = issue['issue']
            if issue_type not in issue_types:
                issue_types[issue_type] = []
            issue_types[issue_type].append(issue['key'])
        
        return {
            'version': self.version,
            'total_issues': len(self.issues_found),
            'issues_by_type': issue_types,
            'details': self.issues_found
        }


def validate_all_templates(templates_dir: Path) -> Dict[str, Dict]:
    """
    验证所有版本的模板文件
    
    Args:
        templates_dir: 模板文件目录
    
    Returns:
        所有版本的验证报告
    """
    reports = {}
    
    for version in ['yolov5', 'yolov8', 'yolov10']:
        template_file = templates_dir / f'{version}_train_template.json'
        
        if not template_file.exists():
            print(f"⚠️  模板文件不存在: {template_file}")
            continue
        
        validator = ParamValidator(version)
        template_data = validator.load_template(template_file)
        
        # 构建参数字典
        params = {}
        for param in template_data['hyperparameter']:
            params[param['key']] = param
        
        # 验证和转换
        converted_params, issues = validator.validate_and_convert_params(params)
        
        # 生成报告
        report = validator.get_validation_report()
        reports[version] = report
        
        # 打印摘要
        print(f"\n{version.upper()} 验证结果:")
        print(f"  总参数数: {len(params)}")
        print(f"  发现问题: {len(issues)}")
        if issues:
            print(f"  问题类型: {list(report['issues_by_type'].keys())}")
    
    return reports


if __name__ == '__main__':
    # 测试验证器
    import sys
    
    templates_dir = Path(__file__).parent.parent / 'output_model_templates'
    
    print("="*70)
    print("参数验证器测试")
    print("="*70)
    
    reports = validate_all_templates(templates_dir)
    
    print("\n" + "="*70)
    print("验证报告汇总")
    print("="*70)
    
    total_issues = sum(r['total_issues'] for r in reports.values())
    print(f"\n总问题数: {total_issues}")
    
    for version, report in reports.items():
        if report['total_issues'] > 0:
            print(f"\n{version.upper()}:")
            for issue_type, keys in report['issues_by_type'].items():
                print(f"  {issue_type}: {', '.join(keys)}")

