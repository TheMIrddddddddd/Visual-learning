

import time
import os
import sys

from media.sensor import *
from media.display import *
from media.media import *
from time import ticks_ms
from machine import FPIOA
from machine import Pin
import neopixel

sensor = None

GPIO_PIN_19 = 19
NEOPIXEL_PIN = 35
NUM_PIXELS = 1;

try:
    print("camera_test")

    fpioa = FPIOA()
    fpioa.set_function(GPIO_PIN_19,FPIOA.GPIO19)
    fpioa.set_function(NEOPIXEL_PIN,FPIOA.GPIO35)

    np = neopixel.NeoPixel(Pin(NEOPIXEL_PIN),NUM_PIXELS)
    pin = Pin(GPIO_PIN_19,Pin.OUT)

    pin.value(1)

    time.sleep_ms(10)

    np[0] = (255, 0, 0)
    np.write()
    time.sleep(1)

    np[0] = (0, 255, 0)
    np.write()
    time.sleep(1)

    np[0] = (0, 0, 255)
    np.write()
    time.sleep(1)

    np[0] = (0, 0, 0)
    np.write()

    sensor = Sensor(width=320,height=240)
    sensor.reset()

    # 摄像头旋转 180 度
    sensor.set_hmirror(True)  # 水平镜像
    sensor.set_vflip(True)    # 垂直翻转

    # 鼠标悬停在函数上可以查看允许接收的参数
    sensor.set_framesize(width=320,height=240)
    sensor.set_pixformat(Sensor.RGB565)

    Display.init(Display.ST7701,width=800,height=480,to_ide = True)

    # 初始化媒体管理器
    MediaManager.init()
    # 启动 sensor
    sensor.run()
    clock = time.clock()

    while True:
        clock.tick()
        os.exitpoint()
        img = sensor.snapshot(chn=CAM_CHN_ID_0)

        # 寻找色块，参数依次为颜色阈值（在上一节二值化时讲过）, 是否反转，roi, x_stride, y_stride, pixels_threshold, margin(是否合并)
        blobs = img.find_blobs([(22, 61, 15, 80, -8, 58)], False,
                               (0, 0, 640, 640), x_stride=5, y_stride=5,
                               pixels_threshold=3000, margin=True)
        for blob in blobs:
            img.draw_rectangle(blob.x(), blob.y(), blob.w(), blob.h(), color=(0, 255, 0), thickness=6, fill=False)


        img.draw_string_advanced(0,0,30,"fps:{}".format(clock.fps()),color=(255,0,0))

        img.compressed_for_ide()



        Display.show_image(img,x=(800-320)//2,y=(480-320)//2)

except KeyboardInterrupt as e:
    print("用户停止: ", e)
except BaseException as e:
    print(f"异常: {e}")
finally:
    if isinstance(sensor, Sensor):
        sensor.stop()
    Display.deinit()
    os.exitpoint(os.EXITPOINT_ENABLE_SLEEP)
    time.sleep_ms(100)
    MediaManager.deinit()
