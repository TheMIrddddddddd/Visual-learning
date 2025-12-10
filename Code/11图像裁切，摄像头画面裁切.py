import time
import os
import sys

from media.sensor import*
from media.display import*
from media.media import*
from time import ticks_ms

sensor = None


try:
    print("camera_test")
    sensor = Sensor(width=320,height=240)
    sensor.reset()

    sensor.set_framesize(width=320,height=240)
    sensor.set_pixformat(Sensor.RGB565)
    clock = time.clock()

    sensor.set_hmirror(True)  # 水平镜像
    sensor.set_vflip(True)    # 垂直翻转

    Display.init(Display.LT9611,to_ide = True)
    MediaManager.init()
    sensor.run()

#
    while True:
        clock.tick()
        os.exitpoint()
        img = sensor.snapshot()
#         img= img.copy(roi=(77,218,320,240))#shexiangtoucaiqie
        blobs = img.find_blobs([(100, 60, 11, 109, -1, 63),(20, 69, 8, 89, -38, 36)], False,
                               x_stride=5, y_stride=5,
                               pixels_threshold=30, margin=True)

        for blob in blobs:
            img.draw_rectangle(blob.x(), blob.y(), blob.w(), blob.h(), color=(0, 255, 0), thickness=6, fill=False)
        img.compressed_for_ide()
        img.draw_string_advanced(0,0,15,"fps:{}".format(clock.fps()),color=(255,0,0))
        
        Display.show_image(img)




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

