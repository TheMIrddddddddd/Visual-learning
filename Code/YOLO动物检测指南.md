# YOLO 动物检测完整指南 (K230 平台)

## 用户需求
- 检测动物并框出来，显示名字
- 有图片但未标注
- 需要训练自定义动物类别
- 部署到 K230 开发板

---

## 一、YOLO 版本选择与对比

### 推荐版本：**YOLOv8** 或 **YOLO11**

| 版本 | 特点 | 精度 (COCO mAP) | 推荐度 |
|------|------|-----------------|--------|
| YOLOv5 | 经典稳定，anchor-based，教程多 | ~50% | 新手友好 |
| YOLOv8 | anchor-free，更现代，API简洁 | 52.9% | **强烈推荐** |
| YOLO11 | 最新版本，参数少22%，速度更快 | 更高 | **首选** |

### 版本核心差异

1. **YOLOv5 → YOLOv8**：
   - 从 anchor-based 变为 anchor-free（不需要预设锚框）
   - 新的 C2f 模块替代 C3
   - 解耦头设计，分类和回归分开处理

2. **YOLOv8 → YOLO11**：
   - 参数量减少 22%（更轻量）
   - 相同精度下推理更快
   - 架构更模块化

### 对于 K230：三个版本都支持！
- 项目已有 YOLOv5、YOLOv8、YOLO11 示例
- 位置：`/home/gan/K230/Code/20-YOLO-Module-Examples/`

---

## 二、完整工作流程

```
[步骤1] 收集图片 → [步骤2] 标注数据 → [步骤3] PC端训练 → [步骤4] 模型转换 → [步骤5] K230部署
```

---

## 三、步骤详解

### 步骤 1：收集图片

**数量建议**：每个类别 300-500 张图片
- 避免过拟合
- 保证多样性（不同角度、光照、背景）

**可以用 K230 收集**：参考 `/home/gan/K230/Code/MD/09AI识别与数据集训练.md`

### 步骤 2：标注数据（重要！）

#### 推荐工具

| 工具 | 特点 | 下载 |
|------|------|------|
| **LabelImg** | 简单易用，本地运行 | `pip install labelimg` |
| **Roboflow** | 在线标注，支持自动增强 | https://roboflow.com |
| **CVAT** | 功能强大，适合大型项目 | https://cvat.ai |

#### YOLO 数据集格式

目录结构：
```
dataset/
├── images/
│   ├── train/
│   │   ├── img001.jpg
│   │   └── ...
│   └── val/
│       └── ...
├── labels/
│   ├── train/
│   │   ├── img001.txt  ← 同名txt文件
│   │   └── ...
│   └── val/
│       └── ...
└── data.yaml           ← 配置文件
```

标注文件格式（每行一个目标）：
```
<类别索引> <中心x> <中心y> <宽度> <高度>
```
- 所有值都是 **0-1 归一化** 的
- 例如：`0 0.5 0.5 0.3 0.4` 表示类别0的物体在图片正中央

data.yaml 配置：
```yaml
path: /path/to/dataset
train: images/train
val: images/val

names:
  0: cat
  1: dog
  2: bird
```

### 步骤 3：PC 端训练

#### 安装 Ultralytics

```bash
pip install ultralytics
```

#### 训练命令

```python
from ultralytics import YOLO

# 加载预训练模型（推荐 yolov8n 或 yolo11n，n=nano 最轻量）
model = YOLO('yolov8n.pt')  # 或 'yolo11n.pt'

# 开始训练
results = model.train(
    data='path/to/data.yaml',  # 数据集配置文件
    epochs=100,                 # 训练轮数
    imgsz=320,                  # 输入尺寸（K230 推荐 320）
    batch=16,                   # 批次大小
    device=0,                   # GPU编号，CPU用 'cpu'
    project='runs/detect',
    name='animal_detect'
)
```

#### 模型大小选择

| 模型 | 参数量 | 速度 | 精度 | K230推荐 |
|------|--------|------|------|----------|
| yolov8n / yolo11n | 3.2M | 最快 | 较低 | **首选** |
| yolov8s / yolo11s | 11.2M | 快 | 中等 | 可用 |
| yolov8m / yolo11m | 25.9M | 中等 | 较高 | 勉强 |
| yolov8l/x | 更大 | 慢 | 最高 | 不推荐 |

### 步骤 4：模型转换（PyTorch → ONNX → kmodel）

#### 4.1 导出 ONNX

```python
model = YOLO('runs/detect/animal_detect/weights/best.pt')
model.export(format='onnx', imgsz=320, opset=11)
```

#### 4.2 转换为 kmodel

使用嘉楠官方工具 **nncase** 进行转换：

```bash
# 安装 nncase (需要在 Linux 环境)
pip install nncase nncase-k230

# 转换脚本（简化版）
from nncase import *

# 编译配置
compile_options = nncase.CompileOptions()
compile_options.target = "k230"
compile_options.quant_type = "uint8"  # 量化为 uint8

# 详细转换流程参考嘉楠官方文档
```

> **注意**：转换过程较复杂，建议参考 K230 官方文档或使用 AI Cube 工具

### 步骤 5：K230 部署

#### 5.1 文件准备

将以下文件复制到 SD 卡：
```
/sdcard/animal_detect/
├── animal_det.kmodel    # 转换后的模型
└── deploy_config.json   # 配置文件（可选）
```

#### 5.2 运行代码

参考现有示例修改：

```python
from libs.PipeLine import PipeLine
from libs.YOLO import YOLOv8  # 或 YOLO11
import gc

# 配置
kmodel_path = "/sdcard/animal_detect/animal_det.kmodel"
labels = ["cat", "dog", "bird"]  # 你的动物类别
model_input_size = [320, 320]

# 显示配置
display_mode = "lcd"
rgb888p_size = [640, 360]
confidence_threshold = 0.5
nms_threshold = 0.45

# 初始化
pl = PipeLine(rgb888p_size=rgb888p_size, display_mode=display_mode)
pl.create()
display_size = pl.get_display_size()

yolo = YOLOv8(
    task_type="detect",
    mode="video",
    kmodel_path=kmodel_path,
    labels=labels,
    rgb888p_size=rgb888p_size,
    model_input_size=model_input_size,
    display_size=display_size,
    conf_thresh=confidence_threshold,
    nms_thresh=nms_threshold,
    max_boxes_num=50,
    debug_mode=0
)
yolo.config_preprocess()

# 循环检测
while True:
    img = pl.get_frame()
    res = yolo.run(img)
    yolo.draw_result(res, pl.osd_img)  # 自动画框和标签名
    pl.show_image()
    gc.collect()

yolo.deinit()
pl.destroy()
```

---

## 四、关键文件参考

| 文件 | 用途 |
|------|------|
| `/home/gan/K230/Code/20-YOLO-Module-Examples/yolov8_det_video.py` | 视频检测示例 |
| `/home/gan/K230/Code/20-YOLO-Module-Examples/yolo11_det_image.py` | 图片检测示例 |
| `/home/gan/K230/Code/MD/09AI识别与数据集训练.md` | 数据集收集和 AI Cube 使用 |

---

## 五、常见问题

### Q1：检测框不准？
- 检查标注是否正确（用 LabelImg 可视化检查）
- 增加训练数据量
- 调整置信度阈值 `confidence_threshold`

### Q2：识别不出来？
- 确保训练和推理的预处理一致
- 参考 `09AI识别与数据集训练.md` 中的归一化问题说明

### Q3：运行速度慢？
- 使用更小的模型（yolov8n/yolo11n）
- 减小输入尺寸（320x320 或更小）

---

## 六、下一步行动

1. **安装标注工具**：`pip install labelimg`
2. **开始标注数据**：每类至少 100 张作为起步
3. **PC 端训练测试**：先用小数据集验证流程
4. **模型转换**：使用 nncase 或 AI Cube
5. **K230 部署**：修改示例代码运行
