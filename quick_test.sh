#!/bin/bash
# 快速测试启动脚本

echo "========================================="
echo "YOLO参数测试 - 快速启动"
echo "========================================="

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 虚拟环境不存在，正在创建..."
    python3 -m venv venv
    ./venv/bin/pip install --upgrade pip
    ./venv/bin/pip install -r requirements.txt
    echo "✅ 虚拟环境创建完成"
fi

# 检查Mock数据集
if [ ! -d "mock_dataset" ]; then
    echo ""
    echo "生成Mock数据集..."
    ./venv/bin/python test_utils/generate_mock_dataset.py
fi

# 运行测试
echo ""
echo "========================================="
echo "开始运行参数测试..."
echo "========================================="
./venv/bin/python run_all_tests.py

# 显示结果
echo ""
echo "========================================="
echo "测试完成！查看报告:"
echo "  • Markdown: test_results/summary.md"
echo "  • JSON详情: test_results/test_summary.json"
echo "========================================="

