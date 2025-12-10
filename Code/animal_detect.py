"""
K230 动物检测推理脚本
使用官方 YOLO11 模块进行实时检测
"""

from libs.PipeLine import PipeLine
from libs.YOLO import YOLOv8
from libs.Utils import *
import os
import gc

if __name__ == "__main__":
    # ============ 配置 ============
    # 模型路径（放在 TF 卡上）
    kmodel_path = "/sdcard/app/kmodel/best.kmodel"

    # 类别标签
    labels = ["elephant", "monkey", "tiger", "peacock", "wolf"]

    # 模型输入尺寸
    model_input_size = [320, 320]

    # 检测参数
    confidence_threshold = 0.5
    nms_threshold = 0.45
    max_boxes_num = 50

    # 显示设置
    display_mode = "hdmi"  # 可选 "hdmi" 或 "lcd"
    rgb888p_size = [320, 320]  # 和模型输入尺寸一致
    # ==============================

    # 初始化 PipeLine
    pl = PipeLine(rgb888p_size=rgb888p_size, display_mode=display_mode)
    pl.create()
    display_size = pl.get_display_size()

    # 初始化 YOLOv8 检测器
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
        max_boxes_num=max_boxes_num,
        debug_mode=0
    )
    yolo.config_preprocess()

    print("动物检测程序启动！")
    print(f"类别: {labels}")
    print("按 Ctrl+C 退出")

    try:
        while True:
            with ScopedTiming("total", 1):
                # 获取图像
                img = pl.get_frame()

                # 推理 + 后处理
                res = yolo.run(img)

                # 绘制结果
                yolo.draw_result(res, pl.osd_img)

                # 显示
                pl.show_image()

                gc.collect()

    except KeyboardInterrupt:
        print("程序退出")
    except Exception as e:
        print(f"异常: {e}")
    finally:
        yolo.deinit()
        pl.destroy()
        print("资源已释放")
