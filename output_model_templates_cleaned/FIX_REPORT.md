# 模板修复报告

**修复日期**: 2026-01-07 16:16:26

**总修复数**: 8


## 修复统计

### 按版本

- **YOLOV5**: 2个修复
- **YOLOV8**: 2个修复
- **YOLOV10**: 4个修复

### 按问题类型


#### type_mismatch
修复了 4 个参数:
- `yolov5.resume`
- `yolov8.pretrained`
- `yolov8.compile`
- `yolov10.pretrained`

#### special_string_value
修复了 1 个参数:
- `yolov5.freeze`

#### string_boolean_choices
修复了 1 个参数:
- `yolov10.amp`

#### descriptive_choices
修复了 1 个参数:
- `yolov10.lr0`

#### string_none
修复了 1 个参数:
- `yolov10.freeze`

## 修复详情


### yolov5.resume
**问题类型**: type_mismatch
- 原类型: `text`
- 修复为: `choice`
- 添加choices: `[True, False]`

### yolov5.freeze
**问题类型**: special_string_value
- 原默认值: `'[0]'`
- 修复为: `None`

### yolov8.pretrained
**问题类型**: type_mismatch
- 原类型: `text`
- 修复为: `choice`
- 添加choices: `[True, False]`

### yolov8.compile
**问题类型**: type_mismatch
- 原类型: `text`
- 修复为: `choice`
- 添加choices: `[True, False]`

### yolov10.pretrained
**问题类型**: type_mismatch
- 原类型: `text`
- 修复为: `choice`
- 添加choices: `[True, False]`

### yolov10.amp
**问题类型**: string_boolean_choices
- 原choices: `['True', 'False']`
- 修复为: `[True, False]`

### yolov10.lr0
**问题类型**: descriptive_choices
- 原类型: `choice`
- 原choices: `['SGD=1E-2', 'Adam=1E-3)']`
- 修复为: `number`
- 添加约束: `{'min': 0.0, 'max': 1.0}`

### yolov10.freeze
**问题类型**: string_none
- 原默认值: `'None'`
- 修复为: `None`

---

*此报告由自动化修复工具生成*