#!/bin/bash
# Git提交助手脚本

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                      Git提交助手                                    ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

# 显示将要提交的内容
echo "📋 将要提交到Git的新内容:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "✨ 清洁版模板（主要成果）:"
echo "   • output_model_templates_cleaned/ (修复后的模板)"
echo ""
echo "🧪 测试框架:"
echo "   • test_utils/ (测试工具)"
echo "   • tests/ (测试脚本)"
echo "   • test_results/ (测试报告)"
echo "   • run_all_tests.py"
echo "   • quick_test.sh"
echo ""
echo "🔧 工具脚本:"
echo "   • fix_templates.py (模板修复)"
echo "   • demo_cleaned_templates.py (演示)"
echo "   • cleanup_project.py (清理检查)"
echo ""
echo "📖 文档:"
echo "   • CLEANED_VERSION_SUMMARY.md"
echo "   • TEMPLATES_README.md"
echo "   • TEST_README.md"
echo "   • QUICK_START.md"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 显示忽略的内容
echo "🚫 已通过.gitignore忽略（不会上传）:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "   • yolov5/ (19.6 MB)"
echo "   • yolov10/ (17.0 MB)"
echo "   • ultralytics/ (97.8 MB)"
echo "   • venv/ (54.6 MB)"
echo "   • __pycache__/"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 显示当前git状态
echo "📊 当前Git状态:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
git status --short
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 询问是否继续
read -p "是否继续提交? (y/N): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]
then
    echo "❌ 已取消"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 开始提交..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 添加新文件
echo "📦 1/3 添加新文件..."
git add output_model_templates_cleaned/
git add test_utils/ tests/ test_results/
git add *.md *.py *.sh
git add requirements.txt
git add mock_dataset/ 2>/dev/null || true

echo "✅ 文件已添加"
echo ""

# 显示将要提交的内容
echo "📋 将要提交的文件列表:"
git diff --cached --name-status
echo ""

# 提交
echo "💾 2/3 提交更改..."
git commit -m "Add cleaned YOLO parameter templates with comprehensive testing framework

- Add output_model_templates_cleaned/ with 8 fixes applied
- Add complete testing framework (test_utils/, tests/, test_results/)
- Add comprehensive documentation (CLEANED_VERSION_SUMMARY.md, etc.)
- Add utility scripts for template fixing and validation
- Update requirements.txt with testing dependencies
- Remove intermediate validation reports

Total: 115 YOLO parameters (v5/v8/v10) with accurate types and constraints
Repository size: < 1MB (large files excluded via .gitignore)"

if [ $? -eq 0 ]; then
    echo "✅ 提交成功"
else
    echo "❌ 提交失败"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 完成！"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📤 3/3 推送到远程 (可选):"
echo ""
echo "   git push"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

