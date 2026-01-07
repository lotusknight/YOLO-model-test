#!/usr/bin/env python3
"""
Convert YOLO Training Parameters to Chinese Model Template Format
Generates backend-compatible JSON files with Chinese labels and descriptions
"""

import json
from pathlib import Path
from typing import Dict, Any, List


# Chinese translation mappings
CHINESE_LABELS = {
    # Basic Training
    "epochs": "训练轮次",
    "batch": "批处理大小",
    "imgsz": "输入图像尺寸",
    "pretrained": "使用预训练权重",
    "patience": "早停轮次",
    "resume": "恢复训练",
    "amp": "自动混合精度训练",
    "fraction": "数据集使用比例",
    "single_cls": "单类别训练",
    "rect": "矩形训练模式",
    "time": "最大训练时长",
    "save_period": "模型保存周期",
    
    # Optimizer
    "optimizer": "优化器算法",
    "lr0": "初始学习率",
    "lrf": "最终学习率系数",
    "momentum": "动量系数",
    "weight_decay": "权重衰减系数",
    
    # Warmup
    "warmup_epochs": "预热训练轮次",
    "warmup_momentum": "预热动量系数",
    "warmup_bias_lr": "预热偏置学习率",
    
    # Loss Functions
    "box": "边界框损失权重",
    "cls": "分类损失权重",
    "dfl": "分布焦点损失权重",
    "obj": "目标损失权重",
    "obj_pw": "目标损失正样本权重",
    "cls_pw": "分类损失正样本权重",
    "label_smoothing": "标签平滑系数",
    "iou_t": "IoU训练阈值",
    "anchor_t": "锚框匹配阈值",
    "nbs": "标称批处理大小",
    "pose": "姿态损失权重",
    "kobj": "关键点目标损失权重",
    "fl_gamma": "焦点损失Gamma参数",
    
    # Data Augmentation
    "hsv_h": "HSV色调偏移范围",
    "hsv_s": "HSV饱和度偏移范围",
    "hsv_v": "HSV明度偏移范围",
    "degrees": "随机旋转角度范围",
    "translate": "随机平移比例",
    "scale": "随机缩放比例",
    "shear": "随机剪切角度范围",
    "perspective": "透视变换强度",
    "flipud": "上下翻转概率",
    "fliplr": "左右翻转概率",
    "mosaic": "Mosaic数据增强概率",
    "mixup": "MixUp数据增强概率",
    "copy_paste": "复制粘贴增强概率",
    "cutmix": "CutMix数据增强概率",
    "bgr": "BGR通道交换概率",
    "erasing": "随机擦除概率",
    "auto_augment": "自动增强策略",
    "crop_fraction": "图像裁剪比例",
    
    # System Runtime
    "device": "训练设备",
    "workers": "数据加载线程数",
    "project": "项目输出路径",
    "name": "实验名称",
    "exist_ok": "覆盖已有实验",
    "cache": "数据缓存模式",
    "seed": "随机种子",
    "deterministic": "确定性训练",
    "half": "半精度推理",
    "profile": "性能分析",
    "verbose": "详细输出",
    "save": "保存模型",
    "plots": "生成可视化图表",
    
    # Advanced Training
    "freeze": "冻结层数配置",
    "multi_scale": "多尺度训练",
    "cos_lr": "余弦学习率调度",
    "close_mosaic": "关闭Mosaic训练轮次",
    "compile": "模型编译优化",
    "overlap_mask": "掩码重叠模式",
    "mask_ratio": "掩码下采样比例",
    "dropout": "Dropout比例",
}

CHINESE_DESCRIPTIONS = {
    # Basic Training
    "epochs": "模型训练的总轮数，更多轮次可提高模型精度但增加训练时间",
    "batch": "每批次处理的图像数量，较大批次可加速训练但需要更多显存",
    "imgsz": "训练和验证时使用的输入图像尺寸，需为32的倍数",
    "pretrained": "是否加载预训练权重进行迁移学习，建议启用以获得更好的收敛效果",
    "patience": "验证指标无改善时的早停等待轮次，防止过拟合",
    "resume": "从上次中断的检查点恢复训练",
    "amp": "启用自动混合精度训练以加速训练并减少显存占用",
    "fraction": "使用训练数据集的比例，1.0表示使用全部数据",
    "single_cls": "将多类别数据作为单类别训练",
    "rect": "使用矩形训练模式以减少填充",
    "time": "最大训练时长（小时），达到后自动停止训练",
    "save_period": "每隔N个epoch保存一次模型，-1表示仅保存最佳模型",
    
    # Optimizer
    "optimizer": "用于更新模型权重的优化算法，auto表示自动选择最优算法",
    "lr0": "优化器的初始学习率，影响模型训练速度和收敛效果",
    "lrf": "最终学习率相对于初始学习率的比例系数",
    "momentum": "SGD优化器的动量系数或Adam优化器的beta1参数",
    "weight_decay": "L2正则化权重衰减系数，防止模型过拟合",
    
    # Warmup
    "warmup_epochs": "学习率预热的训练轮次，在此期间学习率从较小值逐渐增加到初始值",
    "warmup_momentum": "预热期间使用的初始动量系数",
    "warmup_bias_lr": "预热期间偏置项的学习率",
    
    # Loss Functions
    "box": "边界框回归损失的权重系数",
    "cls": "分类损失的权重系数",
    "dfl": "分布焦点损失的权重系数，用于提高边界框定位精度",
    "obj": "目标置信度损失的权重系数（YOLOv5特有）",
    "obj_pw": "目标损失中正样本的权重（YOLOv5特有）",
    "cls_pw": "分类损失中正样本的权重（YOLOv5特有）",
    "label_smoothing": "标签平滑系数，防止模型过度自信",
    "iou_t": "训练时的IoU匹配阈值",
    "anchor_t": "锚框与真实框的宽高比匹配阈值",
    "nbs": "用于损失归一化的标称批处理大小",
    "pose": "姿态估计任务的损失权重",
    "kobj": "关键点目标损失的权重",
    "fl_gamma": "焦点损失的gamma参数，用于调节难易样本的权重",
    
    # Data Augmentation
    "hsv_h": "HSV色彩空间中色调通道的随机偏移范围",
    "hsv_s": "HSV色彩空间中饱和度通道的随机偏移范围",
    "hsv_v": "HSV色彩空间中明度通道的随机偏移范围",
    "degrees": "图像随机旋转的角度范围（度）",
    "translate": "图像随机平移的比例范围",
    "scale": "图像随机缩放的比例范围",
    "shear": "图像随机剪切变换的角度范围（度）",
    "perspective": "透视变换的强度系数",
    "flipud": "图像上下翻转的概率",
    "fliplr": "图像左右翻转的概率",
    "mosaic": "Mosaic数据增强的应用概率，将4张图像拼接为1张以增强模型鲁棒性",
    "mixup": "MixUp数据增强的应用概率，混合两张图像及其标签",
    "copy_paste": "实例分割的复制粘贴增强概率",
    "cutmix": "CutMix数据增强的应用概率",
    "bgr": "BGR与RGB通道顺序交换的概率",
    "erasing": "随机擦除增强的应用概率",
    "auto_augment": "自动数据增强策略类型",
    "crop_fraction": "用于分类任务的图像裁剪比例",
    
    # System Runtime
    "device": "训练使用的设备，如cuda:0表示第一块GPU，cpu表示使用CPU",
    "workers": "数据加载的并行工作线程数",
    "project": "训练结果的输出项目路径",
    "name": "当前实验的名称标识",
    "exist_ok": "是否允许覆盖已存在的同名实验",
    "cache": "数据缓存模式，ram表示缓存到内存，disk表示缓存到磁盘",
    "seed": "随机数生成器的种子值，用于结果复现",
    "deterministic": "启用确定性训练模式以保证结果可复现",
    "half": "推理时使用半精度（FP16）以加速",
    "profile": "启用性能分析以记录各部分耗时",
    "verbose": "是否输出详细的训练日志信息",
    "save": "是否保存训练检查点和预测结果",
    "plots": "是否生成训练过程的可视化图表",
    
    # Advanced Training
    "freeze": "冻结模型前N层或指定层的权重不参与训练",
    "multi_scale": "启用多尺度训练以提高模型对不同尺寸目标的检测能力",
    "cos_lr": "使用余弦退火学习率调度策略",
    "close_mosaic": "在训练最后N个epoch关闭Mosaic增强",
    "compile": "使用torch.compile优化模型以加速训练",
    "overlap_mask": "实例分割任务中是否允许掩码重叠",
    "mask_ratio": "分割掩码的下采样比例",
    "dropout": "分类头的Dropout比例",
}

SECTION_MAPPING = {
    "基础训练配置": [
        "epochs", "batch", "imgsz", "pretrained", "patience", "resume", 
        "amp", "fraction", "single_cls", "rect", "time", "save_period",
        "save", "plots"
    ],
    "优化器配置": [
        "optimizer", "lr0", "lrf", "momentum", "weight_decay"
    ],
    "学习率预热策略": [
        "warmup_epochs", "warmup_momentum", "warmup_bias_lr"
    ],
    "损失函数权重": [
        "box", "cls", "dfl", "obj", "obj_pw", "cls_pw", "label_smoothing", 
        "iou_t", "anchor_t", "nbs", "pose", "kobj", "fl_gamma"
    ],
    "锚框配置": [
        "anchor_t"
    ],
    "数据增强策略": [
        "hsv_h", "hsv_s", "hsv_v", "degrees", "translate", "scale", 
        "shear", "perspective", "flipud", "fliplr", "mosaic", "mixup", 
        "copy_paste", "cutmix", "bgr", "erasing", "auto_augment", "crop_fraction"
    ],
    "系统运行环境": [
        "device", "workers", "project", "name", "exist_ok", "cache", 
        "seed", "deterministic", "half", "profile", "verbose"
    ],
    "高级训练策略": [
        "freeze", "multi_scale", "cos_lr", "close_mosaic", "compile",
        "overlap_mask", "mask_ratio", "dropout"
    ]
}


def get_section_for_param(param_key: str) -> str:
    """Get the section name for a parameter"""
    for section, params in SECTION_MAPPING.items():
        if param_key in params:
            return section
    # Default to advanced if not found
    return "高级训练策略"


def convert_type(param_info: Dict[str, Any]) -> tuple[str, Any]:
    """
    Convert YOLO parameter type to model template type
    Returns: (type, additional_fields_dict)
    """
    param_type = param_info.get("type", "string")
    param_name = param_info.get("name")
    choices = param_info.get("choices")
    
    # Boolean parameters -> choice with [true, false]
    if param_type == "bool":
        return "choice", {"choices": [True, False]}
    
    # Parameters with choices -> choice type
    if choices and len(choices) > 1:
        # Check if it's optimizer or auto_augment (string choices)
        if param_name in ["optimizer", "auto_augment", "cache"]:
            return "choice", {"choices": choices}
        # For boolean-like choices
        if set(choices) == {True, False}:
            return "choice", {"choices": [True, False]}
        # String choices
        if all(isinstance(c, str) for c in choices):
            return "choice", {"choices": choices}
    
    # Numeric types
    if param_type in ["int", "float"]:
        fields = {}
        if param_info.get("min") is not None:
            fields["min"] = param_info["min"]
        if param_info.get("max") is not None:
            fields["max"] = param_info["max"]
        return "number", fields
    
    # String types
    if param_type == "string" or param_type == "choice":
        # Check if it should be text type
        if param_name in ["device", "project", "name", "model", "data", "cfg"]:
            return "text", {}
        # If it has choices, keep as choice
        if choices:
            return "choice", {"choices": choices}
    
    # Default to text for unknown types
    return "text", {}


def convert_parameter(param_name: str, param_info: Dict[str, Any], version: str) -> Dict[str, Any]:
    """Convert a single parameter to model template format"""
    
    # Get section
    section = get_section_for_param(param_name)
    
    # Get label
    label = CHINESE_LABELS.get(param_name, param_name)
    
    # Get description
    description = CHINESE_DESCRIPTIONS.get(param_name, param_info.get("description", ""))
    
    # Convert type
    param_type, extra_fields = convert_type({**param_info, "name": param_name})
    
    # Build parameter object
    template_param = {
        "section": section,
        "key": param_name,
        "label": label,
        "type": param_type,
        "default": param_info.get("default"),
    }
    
    # Add extra fields (choices, min, max)
    template_param.update(extra_fields)
    
    # Add description
    if description:
        template_param["description"] = description
    
    return template_param


def convert_train_json_to_template(
    train_json_path: Path, 
    version: str, 
    output_path: Path
):
    """Convert training parameters JSON to model template format"""
    
    # Load training parameters
    with open(train_json_path, 'r') as f:
        train_data = json.load(f)
    
    parameters = train_data.get("parameters", {})
    
    # Convert each parameter
    hyperparameters = []
    
    # Process parameters in section order
    for section, param_names in SECTION_MAPPING.items():
        for param_name in param_names:
            if param_name in parameters:
                param_info = parameters[param_name]
                template_param = convert_parameter(param_name, param_info, version)
                hyperparameters.append(template_param)
    
    # Add any remaining parameters not in mapping
    processed_keys = set()
    for params in SECTION_MAPPING.values():
        processed_keys.update(params)
    
    for param_name, param_info in parameters.items():
        if param_name not in processed_keys:
            template_param = convert_parameter(param_name, param_info, version)
            hyperparameters.append(template_param)
    
    # Create output structure
    output_data = {
        "version": version,
        "mode": "train",
        "hyperparameter": hyperparameters
    }
    
    # Save to file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Generated: {output_path}")
    print(f"  Parameters: {len(hyperparameters)}")
    print(f"  Sections: {len(set(p['section'] for p in hyperparameters))}")


def main():
    """Main conversion function"""
    base_path = Path(__file__).parent
    input_dir = base_path / "output_by_mode"
    output_dir = base_path / "output_model_templates"
    
    print("=" * 70)
    print("Converting YOLO Training Parameters to Chinese Model Templates")
    print("=" * 70)
    
    versions = [
        ("yolov5", "YOLOv5"),
        ("yolov8", "YOLOv8"),
        ("yolov10", "YOLOv10")
    ]
    
    for version_dir, version_name in versions:
        print(f"\n[{version_name}] Converting training parameters...")
        
        input_file = input_dir / version_dir / "train.json"
        output_file = output_dir / f"{version_dir}_train_template.json"
        
        if not input_file.exists():
            print(f"  ✗ Input file not found: {input_file}")
            continue
        
        convert_train_json_to_template(input_file, version_name, output_file)
    
    print("\n" + "=" * 70)
    print("✓ Conversion complete!")
    print(f"  Output directory: {output_dir}")
    print("=" * 70)


if __name__ == "__main__":
    main()

