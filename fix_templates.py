#!/usr/bin/env python3
"""
模板修复脚本
生成清洁版本的模板文件，修复所有已知问题参数
"""

import json
import shutil
from pathlib import Path
from datetime import datetime


class TemplateFixer:
    """模板文件修复器"""
    
    def __init__(self):
        self.fixes_applied = []
    
    def fix_param(self, param, version):
        """
        修复单个参数
        
        Args:
            param: 参数字典
            version: YOLO版本
        
        Returns:
            修复后的参数字典
        """
        key = param['key']
        param_type = param.get('type')
        default = param.get('default')
        
        fixed = param.copy()
        
        # 修复1: 布尔默认值但type是text → 改为choice
        if param_type == 'text' and isinstance(default, bool):
            fixed['type'] = 'choice'
            fixed['choices'] = [True, False]
            self.fixes_applied.append({
                'version': version,
                'key': key,
                'issue': 'type_mismatch',
                'original_type': 'text',
                'fixed_type': 'choice',
                'added_choices': [True, False]
            })
        
        # 修复2: freeze参数的特殊字符串值
        if key == 'freeze':
            if default == '[0]':
                # YOLOv5: '[0]' → None
                fixed['default'] = None
                fixed['type'] = 'number'  # 保持number类型
                self.fixes_applied.append({
                    'version': version,
                    'key': key,
                    'issue': 'special_string_value',
                    'original_default': '[0]',
                    'fixed_default': None
                })
            elif default == 'None':
                # YOLOv10: 'None' → None
                fixed['default'] = None
                self.fixes_applied.append({
                    'version': version,
                    'key': key,
                    'issue': 'string_none',
                    'original_default': 'None',
                    'fixed_default': None
                })
        
        # 修复3: YOLOv10的lr0 - 移除描述性choices
        if key == 'lr0' and version == 'yolov10':
            if param_type == 'choice':
                fixed['type'] = 'number'
                if 'choices' in fixed:
                    del fixed['choices']
                # 确保有min/max
                if 'min' not in fixed or fixed.get('min') is None:
                    fixed['min'] = 0.0
                if 'max' not in fixed or fixed.get('max') is None:
                    fixed['max'] = 1.0
                self.fixes_applied.append({
                    'version': version,
                    'key': key,
                    'issue': 'descriptive_choices',
                    'original_type': 'choice',
                    'original_choices': param.get('choices'),
                    'fixed_type': 'number',
                    'added_constraints': {'min': 0.0, 'max': 1.0}
                })
        
        # 修复4: resume_evolve的None值（如果是字符串）
        if key == 'resume_evolve' and default == 'None':
            fixed['default'] = None
            self.fixes_applied.append({
                'version': version,
                'key': key,
                'issue': 'string_none',
                'original_default': 'None',
                'fixed_default': None
            })
        
        # 修复5: YOLOv10的amp - 字符串布尔值改为真布尔值
        if key == 'amp' and version == 'yolov10':
            choices = param.get('choices')
            if choices == ['True', 'False']:
                fixed['choices'] = [True, False]
                self.fixes_applied.append({
                    'version': version,
                    'key': key,
                    'issue': 'string_boolean_choices',
                    'original_choices': ['True', 'False'],
                    'fixed_choices': [True, False]
                })
        
        return fixed
    
    def fix_template(self, template_data, version):
        """
        修复整个模板
        
        Args:
            template_data: 模板数据字典
            version: YOLO版本
        
        Returns:
            修复后的模板数据
        """
        fixed_data = template_data.copy()
        fixed_params = []
        
        for param in template_data['hyperparameter']:
            fixed_param = self.fix_param(param, version)
            fixed_params.append(fixed_param)
        
        fixed_data['hyperparameter'] = fixed_params
        
        # 添加元数据
        fixed_data['_metadata'] = {
            'original_version': template_data.get('version'),
            'cleaned': True,
            'cleaned_date': datetime.now().isoformat(),
            'fixes_count': len([f for f in self.fixes_applied if f['version'] == version])
        }
        
        return fixed_data
    
    def generate_fix_report(self):
        """生成修复报告"""
        report = {
            'total_fixes': len(self.fixes_applied),
            'by_version': {},
            'by_issue_type': {},
            'details': self.fixes_applied
        }
        
        # 按版本统计
        for fix in self.fixes_applied:
            version = fix['version']
            if version not in report['by_version']:
                report['by_version'][version] = 0
            report['by_version'][version] += 1
        
        # 按问题类型统计
        for fix in self.fixes_applied:
            issue = fix['issue']
            if issue not in report['by_issue_type']:
                report['by_issue_type'][issue] = []
            report['by_issue_type'][issue].append(f"{fix['version']}.{fix['key']}")
        
        return report


def fix_all_templates(source_dir, output_dir):
    """
    修复所有模板文件
    
    Args:
        source_dir: 源模板目录
        output_dir: 输出目录
    """
    source_dir = Path(source_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("="*70)
    print("模板文件修复工具")
    print("="*70)
    print(f"\n源目录: {source_dir}")
    print(f"输出目录: {output_dir}")
    
    fixer = TemplateFixer()
    
    # 处理每个版本
    versions = ['yolov5', 'yolov8', 'yolov10']
    
    for version in versions:
        print(f"\n{'='*70}")
        print(f"处理 {version.upper()}")
        print(f"{'='*70}")
        
        input_file = source_dir / f'{version}_train_template.json'
        output_file = output_dir / f'{version}_train_template.json'
        
        if not input_file.exists():
            print(f"⚠️  文件不存在: {input_file}")
            continue
        
        # 加载原始模板
        with open(input_file, 'r', encoding='utf-8') as f:
            original_data = json.load(f)
        
        print(f"原始参数数: {len(original_data['hyperparameter'])}")
        
        # 修复模板
        fixed_data = fixer.fix_template(original_data, version)
        
        # 保存修复后的模板
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(fixed_data, f, indent=2, ensure_ascii=False)
        
        fixes_count = fixed_data['_metadata']['fixes_count']
        print(f"应用修复: {fixes_count}个")
        print(f"✅ 已保存: {output_file}")
    
    # 生成修复报告
    print(f"\n{'='*70}")
    print("生成修复报告")
    print(f"{'='*70}")
    
    report = fixer.generate_fix_report()
    
    # 保存JSON报告
    report_file = output_dir / 'fix_report.json'
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"✅ JSON报告: {report_file}")
    
    # 生成Markdown报告
    md_report = generate_markdown_report(report)
    md_file = output_dir / 'FIX_REPORT.md'
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(md_report)
    print(f"✅ Markdown报告: {md_file}")
    
    # 打印摘要
    print(f"\n{'='*70}")
    print("修复摘要")
    print(f"{'='*70}")
    print(f"总修复数: {report['total_fixes']}")
    print(f"\n按版本:")
    for version, count in report['by_version'].items():
        print(f"  {version}: {count}个修复")
    print(f"\n按问题类型:")
    for issue, params in report['by_issue_type'].items():
        print(f"  {issue}: {len(params)}个")
        for param in params:
            print(f"    • {param}")
    
    return report


def generate_markdown_report(report):
    """生成Markdown格式的修复报告"""
    lines = []
    lines.append("# 模板修复报告\n")
    lines.append(f"**修复日期**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    lines.append(f"**总修复数**: {report['total_fixes']}\n")
    
    lines.append("\n## 修复统计\n")
    lines.append("### 按版本\n")
    for version, count in report['by_version'].items():
        lines.append(f"- **{version.upper()}**: {count}个修复")
    
    lines.append("\n### 按问题类型\n")
    for issue, params in report['by_issue_type'].items():
        lines.append(f"\n#### {issue}")
        lines.append(f"修复了 {len(params)} 个参数:")
        for param in params:
            lines.append(f"- `{param}`")
    
    lines.append("\n## 修复详情\n")
    for fix in report['details']:
        lines.append(f"\n### {fix['version']}.{fix['key']}")
        lines.append(f"**问题类型**: {fix['issue']}")
        
        if fix['issue'] == 'type_mismatch':
            lines.append(f"- 原类型: `{fix['original_type']}`")
            lines.append(f"- 修复为: `{fix['fixed_type']}`")
            lines.append(f"- 添加choices: `{fix['added_choices']}`")
        
        elif fix['issue'] in ['special_string_value', 'string_none']:
            lines.append(f"- 原默认值: `{repr(fix['original_default'])}`")
            lines.append(f"- 修复为: `{repr(fix['fixed_default'])}`")
        
        elif fix['issue'] == 'descriptive_choices':
            lines.append(f"- 原类型: `{fix['original_type']}`")
            lines.append(f"- 原choices: `{fix['original_choices']}`")
            lines.append(f"- 修复为: `{fix['fixed_type']}`")
            lines.append(f"- 添加约束: `{fix['added_constraints']}`")
        
        elif fix['issue'] == 'string_boolean_choices':
            lines.append(f"- 原choices: `{fix['original_choices']}`")
            lines.append(f"- 修复为: `{fix['fixed_choices']}`")
    
    lines.append("\n---\n")
    lines.append("*此报告由自动化修复工具生成*")
    
    return '\n'.join(lines)


def main():
    """主函数"""
    base_dir = Path(__file__).parent
    source_dir = base_dir / 'output_model_templates'
    output_dir = base_dir / 'output_model_templates_cleaned'
    
    if not source_dir.exists():
        print(f"❌ 源目录不存在: {source_dir}")
        return 1
    
    # 执行修复
    report = fix_all_templates(source_dir, output_dir)
    
    print(f"\n{'='*70}")
    print("✅ 修复完成！")
    print(f"{'='*70}")
    print(f"\n清洁版本模板已保存到:")
    print(f"  {output_dir}/")
    print(f"\n使用方法:")
    print(f"  原始版本（含问题参数）: output_model_templates/")
    print(f"  清洁版本（已修复）: output_model_templates_cleaned/")
    print(f"\n查看修复详情:")
    print(f"  cat {output_dir}/FIX_REPORT.md")
    print("="*70 + "\n")
    
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())

