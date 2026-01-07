#!/usr/bin/env python3
"""
演示清洁版本模板的使用
"""

import json
from pathlib import Path


def compare_versions():
    """对比原始版本和清洁版本"""
    
    print("="*70)
    print("YOLO模板对比演示")
    print("="*70)
    
    versions = ['yolov5', 'yolov8', 'yolov10']
    problem_params = {
        'yolov5': ['resume', 'freeze'],
        'yolov8': ['pretrained', 'compile'],
        'yolov10': ['pretrained', 'lr0', 'amp']
    }
    
    for version in versions:
        print(f"\n{'='*70}")
        print(f"{version.upper()} - 问题参数修复对比")
        print(f"{'='*70}")
        
        # 加载两个版本
        original_file = f'output_model_templates/{version}_train_template.json'
        cleaned_file = f'output_model_templates_cleaned/{version}_train_template.json'
        
        with open(original_file) as f:
            original = json.load(f)
        with open(cleaned_file) as f:
            cleaned = json.load(f)
        
        # 对比问题参数
        for key in problem_params[version]:
            print(f"\n📌 参数: {key}")
            print("-" * 70)
            
            # 找到原始参数
            orig_param = next((p for p in original['hyperparameter'] if p['key'] == key), None)
            clean_param = next((p for p in cleaned['hyperparameter'] if p['key'] == key), None)
            
            if orig_param and clean_param:
                print(f"\n  原始版本:")
                print(f"    type: {orig_param['type']}")
                print(f"    default: {repr(orig_param['default'])}")
                if 'choices' in orig_param and orig_param['choices']:
                    print(f"    choices: {orig_param['choices']}")
                if 'min' in orig_param and orig_param['min'] is not None:
                    print(f"    min: {orig_param['min']}")
                if 'max' in orig_param and orig_param['max'] is not None:
                    print(f"    max: {orig_param['max']}")
                
                print(f"\n  清洁版本:")
                print(f"    type: {clean_param['type']}")
                print(f"    default: {repr(clean_param['default'])}")
                if 'choices' in clean_param and clean_param['choices']:
                    print(f"    choices: {clean_param['choices']}")
                if 'min' in clean_param and clean_param['min'] is not None:
                    print(f"    min: {clean_param['min']}")
                if 'max' in clean_param and clean_param['max'] is not None:
                    print(f"    max: {clean_param['max']}")
                
                # 显示差异
                print(f"\n  变更:")
                if orig_param['type'] != clean_param['type']:
                    print(f"    ✅ type: {orig_param['type']} → {clean_param['type']}")
                if repr(orig_param['default']) != repr(clean_param['default']):
                    print(f"    ✅ default: {repr(orig_param['default'])} → {repr(clean_param['default'])}")
                if orig_param.get('choices') != clean_param.get('choices'):
                    print(f"    ✅ choices: {orig_param.get('choices')} → {clean_param.get('choices')}")


def usage_example():
    """使用示例"""
    
    print(f"\n{'='*70}")
    print("使用示例：如何在后端API中使用清洁版本")
    print(f"{'='*70}\n")
    
    # 加载清洁版本
    with open('output_model_templates_cleaned/yolov8_train_template.json') as f:
        template = json.load(f)
    
    print("1️⃣  生成API参数定义:\n")
    print("```python")
    print("from pydantic import BaseModel, Field\nfrom typing import Optional, List, Union\n")
    print("class YOLOv8TrainParams(BaseModel):")
    
    # 生成几个示例字段
    sample_params = ['model', 'data', 'epochs', 'batch', 'pretrained']
    
    # 收集所有参数
    all_params = []
    for section in template['hyperparameter']:
        if 'params' in section:
            all_params.extend(section['params'])
    
    for param in all_params:
        if param['key'] in sample_params:
            key = param['key']
            ptype = param['type']
            default = param['default']
            label = param['label']
            
            # 根据类型生成Python类型
            if ptype == 'text':
                py_type = 'str'
            elif ptype == 'number':
                py_type = 'float'
            elif ptype == 'choice' and isinstance(default, bool):
                py_type = 'bool'
            elif ptype == 'choice':
                py_type = 'str'
            else:
                py_type = 'str'
            
            default_str = f'"{default}"' if isinstance(default, str) else str(default).lower() if isinstance(default, bool) else str(default)
            print(f"    {key}: {py_type} = Field({default_str}, description='{label}')")
    
    print("```\n")
    
    print("2️⃣  验证参数:\n")
    print("```python")
    print("def validate_yolo_params(params: dict, template: dict):")
    print("    all_params = []")
    print("    for section in template['hyperparameter']:")
    print("        if 'params' in section:")
    print("            all_params.extend(section['params'])")
    print("    ")
    print("    for param in all_params:")
    print("        key = param['key']")
    print("        if key in params:")
    print("            value = params[key]")
    print("            # 类型验证")
    print("            if param['type'] == 'number':")
    print("                assert param['min'] <= value <= param['max']")
    print("            elif param['type'] == 'choice':")
    print("                assert value in param['choices']")
    print("    return True")
    print("```\n")


def main():
    """主函数"""
    compare_versions()
    usage_example()
    
    print(f"{'='*70}")
    print("✅ 总结")
    print(f"{'='*70}")
    print("\n推荐使用清洁版本 (output_model_templates_cleaned/)：")
    print("  • 所有参数类型准确")
    print("  • 可直接用于生产环境")
    print("  • 完整的修复报告\n")
    print("查看详细报告:")
    print("  cat output_model_templates_cleaned/FIX_REPORT.md")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()

