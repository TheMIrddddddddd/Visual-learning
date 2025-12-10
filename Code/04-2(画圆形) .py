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
#    
    MediaManager.init()

    sensor.run()
    for i in range(10):
        sensor.snapshot()
    clock = time.clock()

    while True:
        clock.tick()
        os.exitpoint()
        img = sensor.snapshot()
        

        # ===== 圆形识别 =====
        # 第1步：转灰度图（copy=True 创建副本，不破坏原图）
        img_gray = img.to_grayscale(copy = True)
        # 第2步：二值化（阈值 63-235 在 CanMV IDE 的 工具 -> 机器视觉 -> 阈值编辑器 里调）
        img_binary = img_gray.binary([(49, 199)])
        circles = img_binary.find_circles(threshold = 3500, x_margin = 10, y_margin= 10,
                                r_margin = 5,r_min =15, r_max = 50, r_step = 15)
        for c in circles[:2]:
            img.draw_circle(c.x(),c.y(),c.r(),color=(0,255,0),thickness=2)
            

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

