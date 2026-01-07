#!/usr/bin/env python3
"""
Mock数据集生成器
为YOLO测试生成符合格式的小型数据集
"""

from pathlib import Path
import yaml
import random

try:
    import numpy as np
    from PIL import Image, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("警告: PIL/numpy不可用，将生成简化的数据集")


def generate_random_bbox(img_width, img_height, num_boxes=None):
    """
    生成随机边界框 (YOLO格式)
    
    Args:
        img_width: 图像宽度
        img_height: 图像高度
        num_boxes: 边界框数量，None则随机3-5个
    
    Returns:
        List of [class_id, x_center, y_center, width, height] (归一化坐标)
    """
    if num_boxes is None:
        num_boxes = random.randint(3, 5)
    
    boxes = []
    for _ in range(num_boxes):
        # 随机类别 (0-79, COCO数据集)
        class_id = random.randint(0, 79)
        
        # 随机中心点 (归一化 0-1)
        x_center = random.uniform(0.1, 0.9)
        y_center = random.uniform(0.1, 0.9)
        
        # 随机宽高 (归一化 0.05-0.3)
        width = random.uniform(0.05, 0.3)
        height = random.uniform(0.05, 0.3)
        
        # 确保不超出边界
        x_center = max(width/2, min(1-width/2, x_center))
        y_center = max(height/2, min(1-height/2, y_center))
        
        boxes.append([class_id, x_center, y_center, width, height])
    
    return boxes


def generate_random_image(width=320, height=320, with_boxes=True):
    """
    生成带有彩色矩形的随机图像
    
    Args:
        width: 图像宽度
        height: 图像高度
        with_boxes: 是否绘制边界框可视化
    
    Returns:
        PIL Image对象 或 None (如果PIL不可用)
    """
    if not PIL_AVAILABLE:
        return None
    
    # 创建随机背景
    img_array = np.random.randint(0, 256, (height, width, 3), dtype=np.uint8)
    img = Image.fromarray(img_array)
    
    if with_boxes:
        draw = ImageDraw.Draw(img)
        
        # 绘制3-5个随机矩形
        num_shapes = random.randint(3, 5)
        for _ in range(num_shapes):
            # 随机颜色
            color = tuple(random.randint(0, 255) for _ in range(3))
            
            # 随机矩形
            x1 = random.randint(0, width - 50)
            y1 = random.randint(0, height - 50)
            x2 = x1 + random.randint(20, 100)
            y2 = y1 + random.randint(20, 100)
            
            x2 = min(x2, width)
            y2 = min(y2, height)
            
            draw.rectangle([x1, y1, x2, y2], fill=color, outline=(255, 255, 255), width=2)
    
    return img


def generate_mock_dataset(output_dir, num_images=10, img_size=320):
    """
    生成完整的YOLO格式mock数据集
    
    Args:
        output_dir: 输出目录
        num_images: 图像数量
        img_size: 图像尺寸 (正方形)
    
    Returns:
        数据集配置字典
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n生成Mock数据集到: {output_dir}")
    print(f"图像数量: {num_images}, 尺寸: {img_size}x{img_size}")
    
    # 创建目录结构
    for split in ['train', 'val']:
        (output_dir / 'images' / split).mkdir(parents=True, exist_ok=True)
        (output_dir / 'labels' / split).mkdir(parents=True, exist_ok=True)
    
    # 生成训练集 (80%)
    num_train = int(num_images * 0.8)
    num_val = num_images - num_train
    
    print(f"\n生成训练集: {num_train}张图像...")
    for i in range(num_train):
        # 生成图像
        img = generate_random_image(img_size, img_size, with_boxes=True)
        if img:
            img_path = output_dir / 'images' / 'train' / f'image_{i:04d}.jpg'
            img.save(img_path, quality=85)
        else:
            # 创建空占位文件
            img_path = output_dir / 'images' / 'train' / f'image_{i:04d}.jpg'
            img_path.touch()
        
        # 生成标签
        boxes = generate_random_bbox(img_size, img_size)
        label_path = output_dir / 'labels' / 'train' / f'image_{i:04d}.txt'
        with open(label_path, 'w') as f:
            for box in boxes:
                # YOLO格式: class_id x_center y_center width height
                f.write(f"{box[0]} {box[1]:.6f} {box[2]:.6f} {box[3]:.6f} {box[4]:.6f}\n")
        
        if (i + 1) % 5 == 0:
            print(f"  已生成: {i + 1}/{num_train}")
    
    print(f"\n生成验证集: {num_val}张图像...")
    for i in range(num_val):
        # 生成图像
        img = generate_random_image(img_size, img_size, with_boxes=True)
        if img:
            img_path = output_dir / 'images' / 'val' / f'image_{i:04d}.jpg'
            img.save(img_path, quality=85)
        else:
            # 创建空占位文件
            img_path = output_dir / 'images' / 'val' / f'image_{i:04d}.jpg'
            img_path.touch()
        
        # 生成标签
        boxes = generate_random_bbox(img_size, img_size)
        label_path = output_dir / 'labels' / 'val' / f'image_{i:04d}.txt'
        with open(label_path, 'w') as f:
            for box in boxes:
                f.write(f"{box[0]} {box[1]:.6f} {box[2]:.6f} {box[3]:.6f} {box[4]:.6f}\n")
    
    # 生成dataset.yaml
    dataset_config = {
        'path': str(output_dir.absolute()),
        'train': 'images/train',
        'val': 'images/val',
        'test': 'images/val',  # 使用val作为test
        
        # COCO数据集类别数
        'nc': 80,
        'names': [f'class_{i}' for i in range(80)]
    }
    
    yaml_path = output_dir / 'dataset.yaml'
    with open(yaml_path, 'w') as f:
        yaml.dump(dataset_config, f, default_flow_style=False)
    
    print(f"\n✅ 数据集生成完成!")
    print(f"  训练图像: {num_train}张")
    print(f"  验证图像: {num_val}张")
    print(f"  配置文件: {yaml_path}")
    print(f"  总大小: ~{(num_images * img_size * img_size * 3) / (1024*1024):.1f} MB")
    
    return dataset_config


def verify_dataset(dataset_dir):
    """
    验证数据集完整性
    
    Args:
        dataset_dir: 数据集目录
    
    Returns:
        验证是否通过
    """
    dataset_dir = Path(dataset_dir)
    
    print(f"\n验证数据集: {dataset_dir}")
    
    # 检查目录结构
    required_dirs = [
        'images/train',
        'images/val',
        'labels/train',
        'labels/val'
    ]
    
    for dir_path in required_dirs:
        full_path = dataset_dir / dir_path
        if not full_path.exists():
            print(f"  ❌ 缺少目录: {dir_path}")
            return False
        print(f"  ✓ {dir_path}")
    
    # 检查yaml文件
    yaml_path = dataset_dir / 'dataset.yaml'
    if not yaml_path.exists():
        print(f"  ❌ 缺少配置文件: dataset.yaml")
        return False
    print(f"  ✓ dataset.yaml")
    
    # 统计文件数
    train_images = list((dataset_dir / 'images/train').glob('*.jpg'))
    train_labels = list((dataset_dir / 'labels/train').glob('*.txt'))
    val_images = list((dataset_dir / 'images/val').glob('*.jpg'))
    val_labels = list((dataset_dir / 'labels/val').glob('*.txt'))
    
    print(f"\n文件统计:")
    print(f"  训练图像: {len(train_images)}")
    print(f"  训练标签: {len(train_labels)}")
    print(f"  验证图像: {len(val_images)}")
    print(f"  验证标签: {len(val_labels)}")
    
    if len(train_images) != len(train_labels):
        print(f"  ⚠️  训练集图像和标签数量不匹配")
    
    if len(val_images) != len(val_labels):
        print(f"  ⚠️  验证集图像和标签数量不匹配")
    
    print(f"\n✅ 数据集验证通过")
    return True


if __name__ == '__main__':
    import sys
    
    # 默认参数
    output_dir = Path(__file__).parent.parent / 'mock_dataset'
    num_images = 10
    img_size = 320
    
    # 命令行参数
    if len(sys.argv) > 1:
        num_images = int(sys.argv[1])
    if len(sys.argv) > 2:
        img_size = int(sys.argv[2])
    
    print("="*70)
    print("Mock数据集生成器")
    print("="*70)
    
    # 生成数据集
    dataset_config = generate_mock_dataset(output_dir, num_images, img_size)
    
    # 验证数据集
    verify_dataset(output_dir)
    
    print("\n" + "="*70)
    print("使用方法:")
    print(f"  数据集路径: {output_dir.absolute()}")
    print(f"  配置文件: {(output_dir / 'dataset.yaml').absolute()}")
    print("="*70)

