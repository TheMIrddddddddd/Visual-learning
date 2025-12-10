# 数字识别推理程序 - 适配 CanMV v1.4 固件
# 第二次训练版本

import os
import ujson
from media.sensor import *
from media.display import *
from media.media import *
import nncase_runtime as nn
import ulab.numpy as np
import time
import gc
import sys

# 摄像头和显示分辨率
CAM_WIDTH = 320
CAM_HEIGHT = 240
DISPLAY_WIDTH = 800
DISPLAY_HEIGHT = 480

root_path = "/sdcard/number_classify2/"  # 第二次训练的模型路径
config_path = root_path + "deploy_config.json"
debug_mode = 1

class ScopedTiming:
    def __init__(self, info="", enable_profile=True):
        self.info = info
        self.enable_profile = enable_profile

    def __enter__(self):
        if self.enable_profile:
            self.start_time = time.time_ns()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if self.enable_profile:
            elapsed_time = time.time_ns() - self.start_time
            print(f"{self.info} took {elapsed_time / 1000000:.2f} ms")

def read_deploy_config(config_path):
    with open(config_path, 'r') as json_file:
        try:
            config = ujson.load(json_file)
        except ValueError as e:
            print("JSON 解析错误:", e)
    return config

def softmax(x):
    exp_x = np.exp(x - np.max(x))
    return exp_x / np.sum(exp_x)

def classification():
    print("=== 数字识别推理程序 v2 ===")
    sensor = None
    kpu = None
    ai2d = None

    # 读取配置
    deploy_conf = read_deploy_config(config_path)
    kmodel_name = deploy_conf["kmodel_path"]
    labels = deploy_conf["categories"]
    confidence_threshold = deploy_conf["confidence_threshold"]
    img_size = deploy_conf["img_size"]
    cls_idx = -1

    try:
        # 初始化摄像头
        sensor = Sensor(width=CAM_WIDTH, height=CAM_HEIGHT)
        sensor.reset()
        sensor.set_hmirror(True)
        sensor.set_vflip(True)
        sensor.set_framesize(width=CAM_WIDTH, height=CAM_HEIGHT)
        sensor.set_pixformat(Sensor.RGB565)

        # 初始化显示
        Display.init(Display.ST7701, width=DISPLAY_WIDTH, height=DISPLAY_HEIGHT, to_ide=True)
        MediaManager.init()
        sensor.run()

        # 初始化 KPU 和加载模型
        kpu = nn.kpu()
        ai2d = nn.ai2d()
        kpu.load_kmodel(root_path + kmodel_name)
        print("模型加载成功: {}".format(kmodel_name))
        print("类别: {}".format(labels))
        print("模型输入尺寸: {}".format(img_size))

        # 配置 ai2d 预处理
        ai2d.set_dtype(nn.ai2d_format.RGB_packed,
                       nn.ai2d_format.NCHW_FMT,
                       np.uint8, np.uint8)
        ai2d.set_resize_param(True, nn.interp_method.tf_bilinear, nn.interp_mode.half_pixel)
        ai2d_builder = ai2d.build([1, CAM_HEIGHT, CAM_WIDTH, 3], [1, 3, img_size[0], img_size[1]])

        # 初始化输出 tensor
        data = np.ones((1, 3, img_size[0], img_size[1]), dtype=np.uint8)
        ai2d_output_tensor = nn.from_numpy(data)

        print("开始识别...")

        while True:
            os.exitpoint()

            with ScopedTiming("total", debug_mode > 0):
                # 拍照
                img = sensor.snapshot(chn=CAM_CHN_ID_0)

                # 转换为 RGB888 并获取 numpy 数据
                img_rgb = img.to_rgb888()
                ai2d_input = img_rgb.to_numpy_ref()
                ai2d_input_tensor = nn.from_numpy(ai2d_input)
                ai2d_builder.run(ai2d_input_tensor, ai2d_output_tensor)

                # 直接使用 ai2d 输出，不做归一化
                # 运行模型
                kpu.set_input_tensor(0, ai2d_output_tensor)
                kpu.run()

                # 获取输出
                results = []
                for i in range(kpu.outputs_size()):
                    output_data = kpu.get_output_tensor(i)
                    result = output_data.to_numpy()
                    del output_data
                    results.append(result)

                # 后处理
                softmax_res = softmax(results[0][0])
                res_idx = np.argmax(softmax_res)
                max_score = softmax_res[res_idx]

                # 每次都打印预测结果
                print("预测: {} 置信度: {:.3f}".format(labels[res_idx], max_score))

                if max_score > confidence_threshold:
                    cls_idx = res_idx
                    print(">>> 识别成功: {} <<<".format(labels[res_idx]))
                else:
                    cls_idx = -1

                # 在图像上显示结果
                if cls_idx >= 0:
                    img.draw_string_advanced(10, 10, 40, labels[res_idx], color=(0, 255, 0))
                    img.draw_string_advanced(10, 60, 20, "{:.2f}".format(max_score), color=(0, 255, 0))

                img.compressed_for_ide()
                Display.show_image(img, x=(DISPLAY_WIDTH-CAM_WIDTH)//2, y=(DISPLAY_HEIGHT-CAM_HEIGHT)//2)

                del ai2d_input_tensor
                gc.collect()

    except KeyboardInterrupt as e:
        print("用户停止: ", e)
    except BaseException as e:
        print("异常: {}".format(e))
        sys.print_exception(e)
    finally:
        if sensor:
            sensor.stop()
        Display.deinit()
        if ai2d:
            del ai2d
        if kpu:
            del kpu
        gc.collect()
        nn.shrink_memory_pool()
        os.exitpoint(os.EXITPOINT_ENABLE_SLEEP)
        time.sleep_ms(100)
        MediaManager.deinit()

    print("结束")
    return 0


if __name__ == "__main__":
    os.exitpoint(os.EXITPOINT_ENABLE)
    nn.shrink_memory_pool()
    classification()
