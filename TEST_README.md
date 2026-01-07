# YOLO参数测试工具

自动化测试工具，用于验证YOLOv5、YOLOv8、YOLOv10的所有训练参数配置。

## 功能特性

- ✅ **100%参数覆盖**: 测试所有115个训练参数 (YOLOv5: 36, YOLOv8: 40, YOLOv10: 39)
- ✅ **问题参数检测**: 自动识别并修复9个已知的参数问题
- ✅ **CPU支持**: 完全支持无GPU环境运行
- ✅ **Mock数据集**: 自动生成测试数据，无需真实数据集
- ✅ **详细报告**: JSON和Markdown格式的测试报告

## 项目结构

```
├── test_utils/                 # 测试工具
│   ├── param_validator.py      # 参数验证器
│   ├── generate_mock_dataset.py # Mock数据集生成器
│   └── base_tester.py          # 测试基类
├── tests/                      # 测试脚本
│   ├── test_yolov5_params.py   # YOLOv5参数测试
│   ├── test_yolov8_params.py   # YOLOv8参数测试
│   └── test_yolov10_params.py  # YOLOv10参数测试
├── run_all_tests.py            # 主测试运行器
├── mock_dataset/               # Mock数据集（自动生成）
├── test_results/               # 测试报告输出
│   ├── yolov5_test_report.json
│   ├── yolov8_test_report.json
│   ├── yolov10_test_report.json
│   ├── test_summary.json
│   └── summary.md              # 汇总报告
└── venv/                       # Python虚拟环境
```

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 生成Mock数据集

```bash
# 使用默认配置（10张320x320图像）
./venv/bin/python test_utils/generate_mock_dataset.py

# 自定义配置
./venv/bin/python test_utils/generate_mock_dataset.py 20 640  # 20张640x640图像
```

### 3. 运行测试

#### 运行所有版本测试

```bash
./venv/bin/python run_all_tests.py
```

#### 运行单个版本测试

```bash
# YOLOv5
./venv/bin/python tests/test_yolov5_params.py

# YOLOv8
./venv/bin/python tests/test_yolov8_params.py

# YOLOv10
./venv/bin/python tests/test_yolov10_params.py
```

### 4. 查看报告

```bash
# 查看Markdown汇总
cat test_results/summary.md

# 查看JSON详情
cat test_results/yolov8_test_report.json | python -m json.tool
```

## 测试说明

### 测试类型

1. **参数验证测试**: 验证每个参数的格式、类型和取值范围
2. **参数转换测试**: 测试问题参数的自动转换和修复
3. **配置生成测试**: 验证参数能正确组合成训练配置

### 已识别的问题参数

测试工具会自动处理以下9个问题参数：

#### 高优先级 (类型不匹配)
- **YOLOv5**: `resume` (type=text但值为bool)
- **YOLOv8**: `pretrained`, `compile` (type=text但值为bool)
- **YOLOv10**: `pretrained` (type=text但值为bool), `lr0` (有描述性choices)

#### 中等优先级 (特殊值)
- **YOLOv5**: `freeze` (值为字符串"[0]"), `resume_evolve` (None值)
- **YOLOv8/v10**: `freeze` (None值)

### CPU环境说明

- ✅ **完全支持**: 所有测试都可以在CPU环境运行
- ⚡ **优化配置**: 自动使用小模型、小图像、小batch
- ⏱️ **预期时间**: 每个版本测试约5-10秒（仅参数验证）

如需实际训练测试：
- 需要安装torch和ultralytics
- CPU训练较慢（每个版本10-30分钟）
- 建议使用GPU加速

## 测试报告说明

### 状态说明

- ✅ **通过**: 参数格式正确，值在有效范围内
- ⚠️ **警告**: 参数可用但存在类型不匹配或值超出建议范围
- ❌ **失败**: 参数格式错误或导致测试失败
- ⏭️ **跳过**: 参数被跳过（如缺少依赖）

### 报告示例

```json
{
  "version": "yolov8",
  "total_params": 40,
  "tested_params": 40,
  "passed": 38,
  "warnings": 2,
  "failed": 0,
  "test_duration": "0.15s"
}
```

## 高级用法

### 只验证参数转换

```python
from test_utils.param_validator import ParamValidator

validator = ParamValidator('yolov8')
template_data = validator.load_template('output_model_templates/yolov8_train_template.json')
converted, issues = validator.validate_and_convert_params(template_data['hyperparameter'])

print(f"发现 {len(issues)} 个问题参数")
```

### 自定义测试配置

```python
from tests.test_yolov8_params import YOLOv8Tester

tester = YOLOv8Tester(template_path, dataset_path)

# 只测试特定参数
for key in ['lr0', 'epochs', 'batch']:
    status, msg = tester.test_param(key, tester.params[key]['default'])
    print(f"{key}: {status} - {msg}")
```

## 常见问题

### Q1: 虚拟环境激活失败？
**A**: 直接使用`./venv/bin/python`运行脚本，无需激活。

### Q2: PIL/numpy安装失败？
**A**: 确保使用Python 3.8+，或尝试：`pip install --upgrade pip setuptools wheel`

### Q3: 测试报告在哪？
**A**: 所有报告都在`test_results/`目录：
- JSON详情: `*_test_report.json`
- 汇总: `summary.md`

### Q4: 如何添加实际训练测试？
**A**: 
1. 安装`torch`和`ultralytics`
2. 修改测试脚本的`run_mock_training()`方法
3. 添加实际的训练调用

### Q5: CPU测试太慢？
**A**: 调整测试配置：
```python
# 在测试脚本中
cpu_config = {
    'epochs': 1,      # 减少epoch
    'batch': 1,       # 减小batch
    'imgsz': 160,     # 更小的图像
}
```

## 贡献指南

欢迎贡献！可以：
- 报告问题参数
- 优化测试逻辑
- 添加新的测试场景
- 改进文档

## 许可

MIT License

## 联系方式

如有问题，请提交Issue或参考项目文档。

