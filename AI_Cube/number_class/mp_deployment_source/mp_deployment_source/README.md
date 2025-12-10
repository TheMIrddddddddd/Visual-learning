# 目录结构

部署包mp_deployment_source.zip解压后得到如下目录及文件：

```
mp_deployment_source # micropython部署资源根目录
|—— *.kmodel # kmodel文件
|—— deploy_config.json # 部署配置文件
|—— *_image.py # 静态图推理micropython脚本
|—— *_video.py # 视频流推理micropython脚本
|—— *** # 任务相关文件，比如ocr识别需要字典文件dict.txt
```
# 开发板推理流程
## 环境安装
下载CANMV-IDE并安装，下载地址 : <https://github.com/kendryte/canmv_ide/releases>
## 文件拷贝
将kmodel文件和deploy_config.json文件拷贝到SDCard中的自定义目录下,推荐使用读卡器离线拷贝。
## 脚本运行
在CANMV-IDE中打开静态图或者视频流的micropython的推理脚本，链接开发板，点击运行。部分任务的静态图推理结果会在IDE左上方小窗口显示，并保存为图片存储在当前目录下。视频流推理结果会实时显示在屏幕上。


*注意：ocr识别任务不支持视频流推理操作，但支持ocr检测和识别双模型视频流推理。*

