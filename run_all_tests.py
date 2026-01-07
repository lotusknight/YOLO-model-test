#!/usr/bin/env python3
"""
主测试运行器
整合所有YOLO版本的参数测试，生成汇总报告
"""

import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime


def run_test(test_script, version):
    """
    运行单个测试脚本
    
    Args:
        test_script: 测试脚本路径
        version: YOLO版本名
    
    Returns:
        (success, duration)
    """
    print(f"\n{'='*70}")
    print(f"运行 {version.upper()} 测试...")
    print(f"{'='*70}")
    
    import time
    start_time = time.time()
    
    # 使用虚拟环境的python运行
    venv_python = Path(__file__).parent / 'venv' / 'bin' / 'python'
    
    try:
        result = subprocess.run(
            [str(venv_python), str(test_script)],
            capture_output=False,
            text=True,
            check=False
        )
        
        duration = time.time() - start_time
        success = result.returncode == 0
        
        return success, duration
        
    except Exception as e:
        print(f"❌ 运行测试时出错: {e}")
        duration = time.time() - start_time
        return False, duration


def load_test_report(report_path):
    """加载测试报告JSON"""
    if not report_path.exists():
        return None
    
    with open(report_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_summary(reports):
    """
    生成测试汇总报告
    
    Args:
        reports: {version: report_data}
    
    Returns:
        汇总字典
    """
    summary = {
        'test_date': datetime.now().isoformat(),
        'total_versions': len(reports),
        'total_params': 0,
        'total_tested': 0,
        'total_passed': 0,
        'total_warnings': 0,
        'total_failed': 0,
        'versions': {}
    }
    
    for version, report in reports.items():
        if report:
            summary['total_params'] += report.get('total_params', 0)
            summary['total_tested'] += report.get('tested_params', 0)
            summary['total_passed'] += report.get('passed', 0)
            summary['total_warnings'] += report.get('warnings', 0)
            summary['total_failed'] += report.get('failed', 0)
            
            summary['versions'][version] = {
                'total_params': report.get('total_params', 0),
                'tested': report.get('tested_params', 0),
                'passed': report.get('passed', 0),
                'warnings': report.get('warnings', 0),
                'failed': report.get('failed', 0),
                'duration': report.get('test_duration', 'N/A')
            }
    
    return summary


def generate_markdown_report(summary, output_path):
    """
    生成Markdown格式的汇总报告
    
    Args:
        summary: 汇总数据
        output_path: 输出文件路径
    """
    content = []
    content.append("# YOLO参数测试汇总报告\n")
    content.append(f"**测试日期**: {summary['test_date']}\n")
    content.append(f"**测试版本数**: {summary['total_versions']}\n")
    content.append("\n## 总体统计\n")
    content.append(f"- 总参数数: **{summary['total_params']}**")
    content.append(f"- 已测试: **{summary['total_tested']}**")
    content.append(f"- ✅ 通过: **{summary['total_passed']}**")
    content.append(f"- ⚠️ 警告: **{summary['total_warnings']}**")
    content.append(f"- ❌ 失败: **{summary['total_failed']}**")
    content.append(f"\n覆盖率: **{summary['total_tested']}/{summary['total_params']}** ({100*summary['total_tested']/summary['total_params']:.1f}%)\n")
    
    content.append("\n## 各版本详情\n")
    
    for version, stats in summary['versions'].items():
        content.append(f"\n### {version.upper()}\n")
        content.append(f"| 指标 | 数值 |")
        content.append(f"|------|------|")
        content.append(f"| 总参数数 | {stats['total_params']} |")
        content.append(f"| 已测试 | {stats['tested']} |")
        content.append(f"| ✅ 通过 | {stats['passed']} |")
        content.append(f"| ⚠️ 警告 | {stats['warnings']} |")
        content.append(f"| ❌ 失败 | {stats['failed']} |")
        content.append(f"| 测试时长 | {stats['duration']} |")
        content.append("")
    
    content.append("\n## 测试说明\n")
    content.append("- **通过**: 参数格式正确，值在有效范围内")
    content.append("- **警告**: 参数可用但存在类型不匹配或值超出建议范围")
    content.append("- **失败**: 参数格式错误或导致测试失败")
    content.append("\n---\n")
    content.append("*此报告由自动化测试工具生成*")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(content))
    
    print(f"\n📄 Markdown报告已保存: {output_path}")


def main():
    """主函数"""
    print("="*70)
    print("YOLO参数测试 - 主测试运行器")
    print("="*70)
    
    base_dir = Path(__file__).parent
    tests_dir = base_dir / 'tests'
    results_dir = base_dir / 'test_results'
    results_dir.mkdir(exist_ok=True)
    
    # 测试配置
    test_configs = [
        ('yolov5', tests_dir / 'test_yolov5_params.py', results_dir / 'yolov5_test_report.json'),
        ('yolov8', tests_dir / 'test_yolov8_params.py', results_dir / 'yolov8_test_report.json'),
        ('yolov10', tests_dir / 'test_yolov10_params.py', results_dir / 'yolov10_test_report.json'),
    ]
    
    # 运行所有测试
    test_results = {}
    for version, test_script, report_path in test_configs:
        if not test_script.exists():
            print(f"⚠️ 测试脚本不存在: {test_script}")
            continue
        
        success, duration = run_test(test_script, version)
        test_results[version] = {
            'success': success,
            'duration': duration,
            'report_path': report_path
        }
    
    print(f"\n{'='*70}")
    print("加载测试报告...")
    print(f"{'='*70}")
    
    # 加载所有报告
    reports = {}
    for version, result in test_results.items():
        report = load_test_report(result['report_path'])
        if report:
            reports[version] = report
            print(f"✓ {version.upper()}: {report['total_params']}个参数, {report['passed']}个通过")
        else:
            print(f"⚠️  {version.upper()}: 报告未找到")
    
    # 生成汇总
    summary = generate_summary(reports)
    
    # 保存JSON汇总
    summary_json_path = results_dir / 'test_summary.json'
    with open(summary_json_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"\n📊 JSON汇总已保存: {summary_json_path}")
    
    # 生成Markdown报告
    summary_md_path = results_dir / 'summary.md'
    generate_markdown_report(summary, summary_md_path)
    
    # 打印最终汇总
    print(f"\n{'='*70}")
    print("最终汇总")
    print(f"{'='*70}")
    print(f"总参数数: {summary['total_params']}")
    print(f"✅ 通过: {summary['total_passed']}")
    print(f"⚠️  警告: {summary['total_warnings']}")
    print(f"❌ 失败: {summary['total_failed']}")
    print(f"\n覆盖率: {summary['total_tested']}/{summary['total_params']} ({100*summary['total_tested']/summary['total_params']:.1f}%)")
    
    if summary['total_failed'] == 0:
        print(f"\n🎉 所有测试通过！")
        return 0
    else:
        print(f"\n⚠️ 有 {summary['total_failed']} 个参数测试失败")
        return 1


if __name__ == '__main__':
    sys.exit(main())

