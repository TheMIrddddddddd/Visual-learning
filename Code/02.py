import time
import os
import sys

from media.sensor import*
from media.display import*
from media.media import*


sensor = None
Display.init(Display.LT9611,to_ide = True)
MediaManager.init()
try:
    print("camera_test")
    sensor = Sensor()
    sensor.reset()

    sensor.set_framesize(Sensor.FHD,chn=CAM_CHN_ID_0)
    sensor.set_pixformat(Sensor.RGB565,chn=CAM_CHN_ID_0)


#    Display.init(Display.VIRT, width=1920, height=1080, to_ide=True)


    sensor.run()

    while True:
        os.exitpoint()
        img = sensor.snapshot(chn=CAM_CHN_ID_0)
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

