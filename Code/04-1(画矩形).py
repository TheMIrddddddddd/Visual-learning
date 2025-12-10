import time
import os
import sys

from media.sensor import*
from media.display import*
from media.media import*


sensor = None

try:
    print("camera_test")
    sensor = Sensor(width=320,height=240)
    sensor.reset()

    # 摄像头旋转 180 度
    sensor.set_hmirror(True)  # 水平镜像
    sensor.set_vflip(True)    # 垂直翻转

    sensor.set_framesize(width=320,height=240)
    sensor.set_pixformat(Sensor.RGB565)

    Display.init(Display.LT9611,to_ide = True)
#    Display.init(Display.VIRT, width=1920, height=1080, to_ide=True)
    MediaManager.init()

    sensor.run()

    clock = time.clock()

    while True:
        clock.tick()
        os.exitpoint()
        img = sensor.snapshot()
        

        # ===== 矩形识别 =====
        # 第1步：转灰度图（copy=True 创建副本，不破坏原图）
        img_rect = img.to_grayscale(copy = True)
        # 第2步：二值化（阈值 63-235 在 CanMV IDE 的 工具 -> 机器视觉 -> 阈值编辑器 里调）
        img_rect = img_rect.binary([(63, 235)])
        # 第3步：查找矩形（threshold=5000 过滤掉面积太小的矩形）
        rects = img_rect.find_rects(threshold=5000)
        # 第4步：遍历每个矩形，画出边框
        for rect in rects:
            corner = rect.corners()  # 获取矩形的4个角点
            # 画4条绿色线连接角点：角0-角1（上边）、角1-角2（右边）、角2-角3（下边）、角3-角0（左边）
            img.draw_line(corner[0][0],corner[0][1],corner[1][0],corner[1][1],color=(0,255,0))
            img.draw_line(corner[2][0],corner[2][1],corner[1][0],corner[1][1],color=(0,255,0))
            img.draw_line(corner[2][0],corner[2][1],corner[3][0],corner[3][1],color=(0,255,0))
            img.draw_line(corner[0][0],corner[0][1],corner[3][0],corner[3][1],color=(0,255,0))

        # 在图像上显示帧率（位置50,50，字号80，红色）
        img.draw_string_advanced(0,0,30,"fps:{}".format(clock.fps()),color=(255,0,0))
        # 将处理后的图像压缩到 IDE 帧缓冲区显示
        img.compressed_for_ide()
        Display.show_image(img)
        print("fps:{}".format(clock.fps()))
        


except KeyboardInterrupt as e:
    print("用户停止: ", e)
except BaseException as e:
    print(f"异常: {e}")
finally:
    if isinstance(sensor,Sensor):
        sensor.stop()
    Display.deinit()
    os.exitpoint(os.EXITPOINT_ENABLE_SLEEP)
    time.sleep_ms(100)
    MediaManager.deinit()

