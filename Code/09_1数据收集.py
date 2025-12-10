# 搜索学不会电磁场看教程
# 第九课，AI识别数字，电赛题目智能送药小车需要识别数字，现在，我们先收集数据
# 自动模式：无需按键，自动依次收集所有类别

import time
import os

from media.sensor import *
from media.display import *
from media.media import *

sensor = None

# ============ 配置参数（可修改）============
save_folder = "/sdcard/animal_images/"  # 保存到TF卡，方便电脑查看
class_lst = ["elephant", "monkey", "tiger", "peacoke", "wolf",]
prefix = "batch_1_"              # 第二批数据，改个前缀区分
photos_per_class = 200           # 每个类别拍摄 300 张
prepare_time = 3                 # 准备时间 3 秒

# ★★★ 失误重来：修改这个数字 ★★★
# 0=one, 1=two, 2=three, 3=four, 4=five
# 5=six, 6=seven, 7=eight, 8=nine, 9=zero
start_from = 0  # 从第几个类别开始（0-9）
# ==========================================

try:
    print("=== 数据收集程序（自动模式）===")

    sensor = Sensor(width=320, height=240)
    sensor.reset()
    sensor.set_hmirror(True)
    sensor.set_vflip(True)
    sensor.set_framesize(width=320, height=240)
    sensor.set_pixformat(Sensor.RGB565)

    Display.init(Display.ST7701, width=800, height=480, to_ide=True)
    MediaManager.init()
    sensor.run()

    print("类别列表: {}".format(class_lst))
    print("从第 {} 个类别 ({}) 开始".format(start_from, class_lst[start_from]))
    print("每个类别 {} 张，准备时间 {} 秒".format(photos_per_class, prepare_time))
    print("-" * 40)

   
    try:
        os.mkdir("/sdcard/animal_images")
    except:
        pass  # 已存在则忽略

    # 从 start_from 开始遍历
    for class_id in range(start_from, len(class_lst)):
        class_name = class_lst[class_id]

        # 创建文件夹（已存在则跳过）
        folder_path = save_folder + class_name
        try:
            os.mkdir(folder_path)
        except:
            pass

        # 倒计时准备
        print("\n【准备】数字 {} ({})，请放到摄像头前".format(class_id + 1, class_name))
        for i in range(prepare_time, 0, -1):
            print("  {} 秒后开始...".format(i))
            for _ in range(20):  # 50ms * 20 = 1秒
                os.exitpoint()
                img = sensor.snapshot(chn=CAM_CHN_ID_0)
                img.draw_string_advanced(0, 0, 30, "准备: {} ({}s)".format(class_name, i), color=(255, 255, 0))
                img.compressed_for_ide()
                Display.show_image(img, x=(800-320)//2, y=(480-320)//2)
                time.sleep_ms(50)  # 倒计时刷新间隔

        # 拍摄
        print("【拍摄】{} ...".format(class_name))
        for counter in range(photos_per_class, 0, -1):
            os.exitpoint()
            img = sensor.snapshot(chn=CAM_CHN_ID_0)

            file_name = "{}_{}_{}.jpg".format(prefix, class_name, counter)
            save_img = img.compress(95)
            file_path = folder_path + "/" + file_name
            with open(file_path, 'wb') as f:
                f.write(save_img)

            progress = photos_per_class - counter + 1
            img.draw_string_advanced(0, 0, 30, "{}: {}/{}".format(class_name, progress, photos_per_class), color=(0, 255, 0))
            img.compressed_for_ide()
            Display.show_image(img, x=(800-320)//2, y=(480-320)//2)

            if counter % 20 == 0:
                print("  {}/{}".format(progress, photos_per_class))
            time.sleep_ms(20)  # 拍摄间隔 20ms

        print("【完成】{} 收集完毕！".format(class_name))

    print("\n" + "=" * 40)
    print("全部完成！保存位置: {}".format(save_folder))
    print("=" * 40)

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
