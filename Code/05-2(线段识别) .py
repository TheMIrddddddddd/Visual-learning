import time
import os
import sys

from media.sensor import*
from media.display import*
from media.media import*


sensor = None

try:
    print("camera_test")
    sensor = Sensor(id=2,width=320,height=240)
    sensor.reset()

    # 摄像头旋转 180 度
    sensor.set_hmirror(True)  # 水平镜像
    sensor.set_vflip(True)    # 垂直翻转

    # sensor.set_framesize(width=320,height=240)
    sensor.set_framesize(width=640,height=480)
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



        img_line = img.to_rgb565(copy=True)
        img_line.midpoint_pool(2,2)


        lines = img_line.find_line_segments((0,0,640//2,480//2),15,15)
        # lines = img.find_line_segments((0,0,320,240),15,15)
        for line in lines:
            if line.length()>100:
                img.draw_line(line.x1()*2,line.y1()*2,line.x2()*2,line.y2()*2,
                              color=(0,255,0),thickness=4)
                #  img.draw_line(line.x1(),line.y1(),line.x2(),line.y2(),
                #                color=(0,255,0),thickness=4)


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

