"""
整理 YOLO 数据集脚本
将图片和标注文件整理成标准 YOLO 格式
"""

import os
import shutil
import random

# ============ 配置 ============
IMG_SRC = "/media/gan/SDCARD/animal_images"  # 图片源目录
LABEL_SRC = "/home/gan/K230/data/animal_classfiy"  # 标注源目录
OUTPUT_DIR = "/home/gan/K230/data/animal_dataset"  # 输出目录

TRAIN_RATIO = 0.8  # 训练集比例
CLASSES = ["elephant", "monkey", "tiger", "peacoke", "wolf"]  # 类别列表（保持和标注一致）
# ==============================

def main():
    # 创建输出目录
    dirs = [
        f"{OUTPUT_DIR}/images/train",
        f"{OUTPUT_DIR}/images/val",
        f"{OUTPUT_DIR}/labels/train",
        f"{OUTPUT_DIR}/labels/val",
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)

    # 收集所有图片-标注配对
    pairs = []

    for cls_name in CLASSES:
        img_dir = os.path.join(IMG_SRC, cls_name)
        if not os.path.exists(img_dir):
            print(f"警告: 目录不存在 {img_dir}")
            continue

        for img_file in os.listdir(img_dir):
            if not img_file.endswith('.jpg'):
                continue

            # 对应的标注文件
            label_name = img_file.replace('.jpg', '.txt')
            label_path = os.path.join(LABEL_SRC, label_name)

            if os.path.exists(label_path):
                pairs.append({
                    'img_src': os.path.join(img_dir, img_file),
                    'label_src': label_path,
                    'name': img_file.replace('.jpg', '')
                })
            else:
                print(f"警告: 没有标注文件 {label_name}")

    print(f"找到 {len(pairs)} 对图片-标注配对")

    # 随机打乱
    random.seed(42)
    random.shuffle(pairs)

    # 分割训练集和验证集
    train_count = int(len(pairs) * TRAIN_RATIO)
    train_pairs = pairs[:train_count]
    val_pairs = pairs[train_count:]

    print(f"训练集: {len(train_pairs)} 张")
    print(f"验证集: {len(val_pairs)} 张")

    # 复制文件
    def copy_pairs(pair_list, split_name):
        for p in pair_list:
            # 复制图片
            img_dst = f"{OUTPUT_DIR}/images/{split_name}/{p['name']}.jpg"
            shutil.copy2(p['img_src'], img_dst)

            # 复制标注
            label_dst = f"{OUTPUT_DIR}/labels/{split_name}/{p['name']}.txt"
            shutil.copy2(p['label_src'], label_dst)

    print("复制训练集...")
    copy_pairs(train_pairs, "train")

    print("复制验证集...")
    copy_pairs(val_pairs, "val")

    # 创建 data.yaml
    yaml_content = f"""# 动物检测数据集配置
path: {OUTPUT_DIR}
train: images/train
val: images/val

names:
  0: elephant
  1: monkey
  2: tiger
  3: peacock
  4: wolf

nc: 5
"""

    yaml_path = f"{OUTPUT_DIR}/data.yaml"
    with open(yaml_path, 'w') as f:
        f.write(yaml_content)

    print(f"\n完成！")
    print(f"数据集位置: {OUTPUT_DIR}")
    print(f"配置文件: {yaml_path}")

if __name__ == "__main__":
    main()
