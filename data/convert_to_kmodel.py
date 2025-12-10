"""
ONNX 转 K230 kmodel 脚本 (nncase 2.9 API)
"""

import nncase
import numpy as np
import os
from PIL import Image
import glob

# ============ 配置 ============
ONNX_PATH = "/home/gan/runs/detect/train3/weights/best.onnx"
OUTPUT_PATH = "/home/gan/runs/detect/train3/weights/best.kmodel"
CALIB_DIR = "/home/gan/K230/data/animal_dataset/images/train"  # 校准图片目录
INPUT_SHAPE = [1, 3, 320, 320]  # NCHW 格式
# ==============================

def read_calib_images(calib_dir, input_shape, max_images=20):
    """读取校准图片，返回 numpy 数组列表"""
    images = []
    img_files = glob.glob(os.path.join(calib_dir, "*.jpg"))[:max_images]

    for img_path in img_files:
        img = Image.open(img_path).convert('RGB')
        img = img.resize((input_shape[3], input_shape[2]))  # W, H
        img_data = np.array(img).astype(np.float32)
        # HWC -> CHW -> NCHW
        img_data = np.transpose(img_data, (2, 0, 1))
        img_data = np.expand_dims(img_data, 0)  # [1, 3, 320, 320]
        images.append(img_data)

    return images

def main():
    print(f"ONNX 模型: {ONNX_PATH}")
    print(f"输出路径: {OUTPUT_PATH}")

    # 读取 ONNX 模型
    with open(ONNX_PATH, 'rb') as f:
        onnx_model = f.read()

    # 编译选项
    compile_options = nncase.CompileOptions()
    compile_options.target = "k230"  # 目标芯片
    compile_options.quant_type = "uint8"  # 量化类型

    # 创建编译器
    compiler = nncase.Compiler(compile_options)

    # 导入选项
    import_options = nncase.ImportOptions()

    # 导入 ONNX 模型
    print("导入 ONNX 模型...")
    compiler.import_onnx(onnx_model, import_options)

    # 读取校准图片
    print("读取校准图片...")
    calib_images = read_calib_images(CALIB_DIR, INPUT_SHAPE)
    print(f"读取了 {len(calib_images)} 张校准图片")
    print(f"每张图片形状: {calib_images[0].shape}")

    # 设置 PTQ 量化选项
    ptq_options = nncase.PTQTensorOptions()
    ptq_options.samples_count = len(calib_images)

    # 转换为元组列表格式: [(img1,), (img2,), ...]
    calib_data = [(img,) for img in calib_images]
    ptq_options.set_tensor_data(calib_data)

    compiler.use_ptq(ptq_options)

    # 编译
    print("正在编译...")
    compiler.compile()

    # 保存 kmodel
    kmodel = compiler.gencode_tobytes()
    with open(OUTPUT_PATH, 'wb') as f:
        f.write(kmodel)

    print(f"\n转换完成！")
    print(f"kmodel 保存到: {OUTPUT_PATH}")
    print(f"文件大小: {os.path.getsize(OUTPUT_PATH) / 1024 / 1024:.2f} MB")

if __name__ == "__main__":
    main()
