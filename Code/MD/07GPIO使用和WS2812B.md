# K230 GPIO 使用教程

---

## 1. FPIOA() - 创建引脚功能配置对象

```python
fpioa = FPIOA()
```

**作用**：创建一个 FPIOA（现场可编程IO阵列）对象，用于配置引脚的功能。

**为什么需要它**：K230有64个引脚，但每个引脚可以当作多种功能使用（GPIO、UART、I2C、SPI、PWM等）。FPIOA就是用来告诉芯片"这个引脚我要用作什么功能"。

**使用方法**：

```python
from machine import FPIOA
fpioa = FPIOA()

# 查看所有引脚当前配置
fpioa.help()

# 查看某个引脚的详细配置
fpioa.help(19)
```

---

## 2. set_function() - 设置引脚功能

```python
fpioa.set_function(19, FPIOA.GPIO19)
```

**作用**：把物理引脚19配置为GPIO19功能。

**参数说明**：

| 参数     | 说明                                        |
| ------ | ----------------------------------------- |
| `pin`  | 引脚编号，范围 0-63                              |
| `func` | 功能代码，如 `FPIOA.GPIO19`、`FPIOA.UART0_TXD` 等 |

**完整参数**：

```python
fpioa.set_function(pin, func, ie=-1, oe=-1, pu=-1, pd=-1, st=-1, sl=-1, ds=-1)
```

| 参数   | 说明     | 可选值                    |
| ---- | ------ | ---------------------- |
| `ie` | 输入使能   | -1(默认) / 0(禁用) / 1(启用) |
| `oe` | 输出使能   | -1(默认) / 0(禁用) / 1(启用) |
| `pu` | 上拉使能   | -1(默认) / 0(禁用) / 1(启用) |
| `pd` | 下拉使能   | -1(默认) / 0(禁用) / 1(启用) |
| `st` | 施密特触发器 | -1(默认) / 0(禁用) / 1(启用) |
| `ds` | 驱动能力   | -1(默认) / 0-15          |

**常用功能代码**：

- `FPIOA.GPIO0` ~ `FPIOA.GPIO63` - 普通GPIO
- `FPIOA.UART0_TXD` / `FPIOA.UART0_RXD` - 串口
- `FPIOA.IIC0_SCL` / `FPIOA.IIC0_SDA` - I2C
- `FPIOA.PWM0` ~ `FPIOA.PWM5` - PWM输出

---

## 3. Pin() - 创建GPIO对象

```python
pin = Pin(19, Pin.OUT)
```

**作用**：创建一个GPIO控制对象，并设置为输出模式。

**完整参数**：

```python
Pin(index, mode, pull=Pin.PULL_NONE, drive=7)
```

| 参数      | 说明   | 可选值                                   |
| ------- | ---- | ------------------------------------- |
| `index` | 引脚编号 | 0-63                                  |
| `mode`  | 模式   | `Pin.OUT`(输出) / `Pin.IN`(输入)          |
| `pull`  | 上下拉  | `PULL_NONE` / `PULL_UP` / `PULL_DOWN` |
| `drive` | 驱动能力 | 0-15，越大驱动力越强                          |

---

## 4. value() - 读写电平

```python
pin.value(1)  # 输出高电平（3.3V）
pin.value(0)  # 输出低电平（0V）
level = pin.value()  # 读取当前电平
```

**等效方法**：

```python
pin.high()  # 等同于 pin.value(1)
pin.low()   # 等同于 pin.value(0)
pin.on()    # 等同于 pin.value(1)
pin.off()   # 等同于 pin.value(0)
```

---

## 5. 其他 Pin 方法

### init() - 重新初始化

```python
pin.init(mode, pull=Pin.PULL_NONE, drive=7)
```

### mode() - 获取/设置模式

```python
pin.mode(Pin.IN)   # 设置为输入模式
pin.mode(Pin.OUT)  # 设置为输出模式
current = pin.mode()  # 获取当前模式
```

### pull() - 获取/设置上下拉

```python
pin.pull(Pin.PULL_UP)  # 设置上拉
current = pin.pull()   # 获取当前配置
```

### drive() - 获取/设置驱动能力

```python
pin.drive(15)       # 设置最大驱动能力
current = pin.drive()  # 获取当前值
```

---

## 6. 完整使用流程

```python
from machine import FPIOA, Pin

fpioa = FPIOA()                       # ① 创建引脚配置器
fpioa.set_function(19, FPIOA.GPIO19)  # ② 把19号引脚设为GPIO功能
pin = Pin(19, Pin.OUT)                # ③ 把GPIO19设为输出模式
pin.value(1)                          # ④ 输出高电平
```

**执行顺序必须是**：先配置功能(FPIOA) → 再设置模式(Pin) → 最后操作电平(value)

---

## 7. LED闪烁示例

```python
from machine import Pin, FPIOA
import time

fpioa = FPIOA()
fpioa.set_function(62, FPIOA.GPIO62)

LED = Pin(62, Pin.OUT, pull=Pin.PULL_NONE, drive=7)

while True:
    LED.low()        # 点亮（共阳LED低电平亮）
    time.sleep(0.5)
    LED.high()       # 熄灭
    time.sleep(0.5)
```

---

## 8. 按键输入示例

```python
from machine import Pin, FPIOA

fpioa = FPIOA()
fpioa.set_function(53, FPIOA.GPIO53)

button = Pin(53, Pin.IN, Pin.PULL_DOWN)

while True:
    if button.value() == 1:
        print("按键按下")
```

---

## 参考文档

**官方文档**：

- [FPIOA 模块API手册](https://www.kendryte.com/k230_canmv/main/zh/api/machine/K230_CanMV_FPIOA%E6%A8%A1%E5%9D%97API%E6%89%8B%E5%86%8C.html)
- [Pin 模块API手册](https://www.kendryte.com/k230_canmv/zh/main/zh/api/machine/K230_CanMV_Pin%E6%A8%A1%E5%9D%97API%E6%89%8B%E5%86%8C.html)

**CSDN教程**：

- [【K230 CanMV】FPIOA、Pin与GPIO全解析](https://blog.csdn.net/weixin_64593595/article/details/144159226) - 非常详细的入门教程

---

# WS2812B (NeoPixel) RGB LED 使用教程

---

## 1. WS2812B 简介

WS2812B 是一种智能控制 RGB LED，内置控制芯片，使用**单线串行协议**通信。

| 特性   | 说明                      |
| ---- | ----------------------- |
| 通信方式 | 单线串行（非简单高低电平）           |
| 颜色深度 | 24bit (RGB各8bit，1677万色) |
| 可级联  | 多颗LED可串联，统一控制           |
| 供电电压 | 5V                      |

**CanMV-K230-LP4-V3.0 板载 WS2812B**：

| 参数   | 值                         |
| ---- | ------------------------- |
| 数量   | 1颗                        |
| 控制引脚 | **GPIO35** (BANK2_GPIO35) |
| 供电   | VDD_5V                    |

---

## 2. NeoPixel 模块 API

### 2.1 导入模块

```python
from machine import Pin
import neopixel
```

### 2.2 创建 NeoPixel 对象

```python
np = neopixel.NeoPixel(pin, n)
```

| 参数    | 说明                    |
| ----- | --------------------- |
| `pin` | GPIO 引脚对象，如 `Pin(35)` |
| `n`   | LED 数量                |

**示例**：

```python
np = neopixel.NeoPixel(Pin(35), 1)  # GPIO35，1颗LED
```

### 2.3 设置颜色

```python
np[index] = (R, G, B)
```

| 参数      | 说明           | 范围      |
| ------- | ------------ | ------- |
| `index` | LED 索引（从0开始） | 0 ~ n-1 |
| `R`     | 红色分量         | 0-255   |
| `G`     | 绿色分量         | 0-255   |
| `B`     | 蓝色分量         | 0-255   |

**示例**：

```python
np[0] = (255, 0, 0)    # 红色
np[0] = (0, 255, 0)    # 绿色
np[0] = (0, 0, 255)    # 蓝色
np[0] = (255, 255, 0)  # 黄色
np[0] = (255, 255, 255) # 白色
np[0] = (0, 0, 0)      # 关闭
```

### 2.4 发送数据

```python
np.write()
```

**重要**：设置颜色后必须调用 `write()` 才会生效！

### 2.5 填充所有LED

```python
np.fill((R, G, B))
```

将所有 LED 设置为同一颜色。

**示例**：

```python
np.fill((255, 0, 0))  # 所有LED变红
np.write()
```

---

## 3. 基础示例

### 3.1 点亮单颗LED

```python
import time
from machine import Pin
import neopixel

NEOPIXEL_PIN = 35
NUM_PIXELS = 1

np = neopixel.NeoPixel(Pin(NEOPIXEL_PIN), NUM_PIXELS)

# 初始化稳定（解决首次闪烁问题）
time.sleep_ms(1)
for _ in range(3):
    np[0] = (0, 0, 0)
    np.write()

# 依次显示红、绿、蓝
np[0] = (255, 0, 0)  # 红色
np.write()
time.sleep(1)

np[0] = (0, 255, 0)  # 绿色
np.write()
time.sleep(1)

np[0] = (0, 0, 255)  # 蓝色
np.write()
time.sleep(1)

np[0] = (0, 0, 0)    # 关闭
np.write()
```

### 3.2 彩虹渐变效果

```python
import time
from machine import Pin
import neopixel

np = neopixel.NeoPixel(Pin(35), 1)

colors = [
    (255, 0, 0),    # 红
    (255, 128, 0),  # 橙
    (255, 255, 0),  # 黄
    (0, 255, 0),    # 绿
    (0, 255, 255),  # 青
    (0, 0, 255),    # 蓝
    (128, 0, 255),  # 紫
]

while True:
    for color in colors:
        np[0] = color
        np.write()
        time.sleep(0.3)
```

### 3.3 呼吸灯效果

```python
import time
from machine import Pin
import neopixel

np = neopixel.NeoPixel(Pin(35), 1)

while True:
    # 渐亮
    for i in range(0, 256, 5):
        np[0] = (i, 0, 0)
        np.write()
        time.sleep_ms(20)
    # 渐暗
    for i in range(255, -1, -5):
        np[0] = (i, 0, 0)
        np.write()
        time.sleep_ms(20)
```

---

## 4. 多颗 LED 控制（级联）

如果外接多颗 WS2812B LED 灯带：

```python
import time
from machine import Pin
import neopixel

NEOPIXEL_PIN = 35
NUM_PIXELS = 10  # 10颗LED

np = neopixel.NeoPixel(Pin(NEOPIXEL_PIN), NUM_PIXELS)

# 逐个点亮
for i in range(NUM_PIXELS):
    np.fill((0, 0, 0))      # 全部关闭
    np[i] = (0, 255, 128)   # 点亮第i颗
    np.write()
    time.sleep(0.2)

# 全部设为同一颜色
np.fill((255, 0, 0))
np.write()
```

---

## 5. 常见问题

### 5.1 初始化时闪绿色

**问题**：第一次 `write()` 时 LED 闪烁或显示错误颜色

**原因**：GPIO 初始化时产生杂波信号

**解决**：初始化后多次发送清零数据

```python
np = neopixel.NeoPixel(Pin(35), 1)
time.sleep_ms(1)
for _ in range(3):
    np[0] = (0, 0, 0)
    np.write()
```

### 5.2 颜色不对

**问题**：设置红色但显示绿色

**可能原因**：某些 WS2812B 变体使用 GRB 顺序

**解决**：调换 R 和 G 的值

```python
# 如果颜色不对，尝试交换
np[0] = (G, R, B)  # 而不是 (R, G, B)
```

### 5.3 LED 不亮

**检查项**：

1. 引脚号是否正确（板载是 GPIO35）
2. 是否调用了 `np.write()`
3. 供电是否正常（需要 5V）
4. 固件版本是否 ≥ v1.1

---

## 6. API 速查表

| 方法                 | 说明      | 示例                          |
| ------------------ | ------- | --------------------------- |
| `NeoPixel(pin, n)` | 创建对象    | `np = NeoPixel(Pin(35), 1)` |
| `np[i] = (R,G,B)`  | 设置第i颗颜色 | `np[0] = (255, 0, 0)`       |
| `np.write()`       | 发送数据    | `np.write()`                |
| `np.fill((R,G,B))` | 填充所有LED | `np.fill((0, 0, 0))`        |

---

## 参考文档

**官方文档**：

- [NeoPixel 控制示例讲解（K230）](https://www.kendryte.com/k230_canmv/zh/main/zh/example/peripheral/led.html)
- [LED 模块 API 手册](https://www.kendryte.com/k230_canmv/zh/main/zh/api/machine/K230_CanMV_LED%E6%A8%A1%E5%9D%97API%E6%89%8B%E5%86%8C.html)

**GitHub 项目**：

- [kendryte/canmv_k230](https://github.com/kendryte/canmv_k230)



| pin | cur func  | can be func                                       |
| --- | --------- | ------------------------------------------------- |
| 0   | BOOT0     | GPIO0/BOOT0/RESV/RESV/RESV                        |
| 1   | BOOT1     | GPIO1/BOOT1/RESV/RESV/RESV                        |
| 2   | JTAG_TCK  | GPIO2/JTAG_TCK/PULSE_CNTR0/RESV/RESV              |
| 3   | JTAG_TDI  | GPIO3/JTAG_TDI/PULSE_CNTR1/UART1_TXD/RESV         |
| 4   | JTAG_TDO  | GPIO4/JTAG_TDO/PULSE_CNTR2/UART1_RXD/RESV         |
| 5   | JTAG_TMS  | GPIO5/JTAG_TMS/PULSE_CNTR3/UART2_TXD/RESV         |
| 6   | JTAG_RST  | GPIO6/JTAG_RST/PULSE_CNTR4/UART2_RXD/RESV         |
| 7   | IIC4_SCL  | GPIO7/PWM2/IIC4_SCL/RESV/RESV                     |
| 8   | IIC4_SDA  | GPIO8/PWM3/IIC4_SDA/RESV/RESV                     |
| 9   | GPIO9     | GPIO9/PWM4/UART1_TXD/IIC1_SCL/RESV                |
| 10  | GPIO10    | GPIO10/CTRL_IN_3D/UART1_RXD/IIC1_SDA/RESV         |
| 11  | GPIO11    | GPIO11/CTRL_O1_3D/UART2_TXD/IIC2_SCL/RESV         |
| 12  | GPIO12    | GPIO12/CTRL_O2_3D/UART2_RXD/IIC2_SDA/RESV         |
| 13  | M_CLK1    | GPIO13/M_CLK1/RESV/RESV/RESV                      |
| 14  | GPIO14    | GPIO14/OSPI_CS/RESV/QSPI0_CS0/RESV                |
| 15  | GPIO15    | GPIO15/OSPI_CLK/RESV/QSPI0_CLK/RESV               |
| 16  | GPIO16    | GPIO16/OSPI_D0/QSPI1_CS4/QSPI0_D0/RESV            |
| 17  | GPIO17    | GPIO17/OSPI_D1/QSPI1_CS3/QSPI0_D1/RESV            |
| 18  | GPIO18    | GPIO18/OSPI_D2/QSPI1_CS2/QSPI0_D2/RESV            |
| 19  | GPIO19    | GPIO19/OSPI_D3/QSPI1_CS1/QSPI0_D3/RESV            |
| 20  | GPIO20    | GPIO20/OSPI_D4/QSPI1_CS0/PULSE_CNTR0/RESV         |
| 21  | GPIO21    | GPIO21/OSPI_D5/QSPI1_CLK/PULSE_CNTR1/RESV         |
| 22  | GPIO22    | GPIO22/OSPI_D6/QSPI1_D0/PULSE_CNTR2/RESV          |
| 23  | GPIO23    | GPIO23/OSPI_D7/QSPI1_D1/PULSE_CNTR3/RESV          |
| 24  | GPIO24    | GPIO24/OSPI_DQS/QSPI1_D2/PULSE_CNTR4/RESV         |
| 25  | GPIO25    | GPIO25/PWM5/QSPI1_D3/PULSE_CNTR5/RESV             |
| 26  | GPIO26    | GPIO26/MMC1_CLK/RESV/PDM_CLK/RESV                 |
| 27  | GPIO27    | GPIO27/MMC1_CMD/PULSE_CNTR5/PDM_IN0/RESV          |
| 28  | GPIO28    | GPIO28/MMC1_D0/UART3_TXD/PDM_IN1/RESV             |
| 29  | GPIO29    | GPIO29/MMC1_D1/UART3_RXD/CTRL_IN_3D/RESV          |
| 30  | GPIO30    | GPIO30/MMC1_D2/UART3_RTS/CTRL_O1_3D/RESV          |
| 31  | GPIO31    | GPIO31/MMC1_D3/UART3_CTS/CTRL_O2_3D/RESV          |
| 32  | GPIO32    | GPIO32/IIC0_SCL/IIS_CLK/UART3_TXD/RESV            |
| 33  | GPIO33    | GPIO33/IIC0_SDA/IIS_WS/UART3_RXD/RESV             |
| 34  | GPIO34    | GPIO34/IIC1_SCL/IIS_D_IN0_PDM_IN3/UART3_RTS/RESV  |
| 35  | GPIO35    | GPIO35/IIC1_SDA/IIS_D_OUT0_PDM_IN1/UART3_CTS/RESV |
| 36  | IIC3_SCL  | GPIO36/IIC3_SCL/IIS_D_IN1_PDM_IN2/UART4_TXD/RESV  |
| 37  | IIC3_SDA  | GPIO37/IIC3_SDA/IIS_D_OUT1_PDM_IN0/UART4_RXD/RESV |
| 38  | UART0_TXD | GPIO38/UART0_TXD/RESV/QSPI1_CS0/HSYNC0            |
| 39  | UART0_RXD | GPIO39/UART0_RXD/RESV/QSPI1_CLK/VSYNC0            |
| 40  | IIC1_SCL  | GPIO40/UART1_TXD/IIC1_SCL/QSPI1_D0/RESV           |
| 41  | IIC1_SDA  | GPIO41/UART1_RXD/IIC1_SDA/QSPI1_D1/RESV           |
| 42  | GPIO42    | GPIO42/UART1_RTS/PWM0/QSPI1_D2/RESV               |
| 43  | GPIO43    | GPIO43/UART1_CTS/PWM1/QSPI1_D3/RESV               |
| 44  | GPIO44    | GPIO44/UART2_TXD/IIC3_SCL/RESV/SPI2AXI_CK         |
| 45  | GPIO45    | GPIO45/UART2_RXD/IIC3_SDA/RESV/SPI2AXI_CS         |
| 46  | GPIO46    | GPIO46/UART2_RTS/PWM2/IIC4_SCL/RESV               |
| 47  | GPIO47    | GPIO47/UART2_CTS/PWM3/IIC4_SDA/RESV               |
| 48  | IIC0_SCL  | GPIO48/UART4_TXD/RESV/IIC0_SCL/SPI2AXI_DI         |
| 49  | IIC0_SDA  | GPIO49/UART4_RXD/RESV/IIC0_SDA/SPI2AXI_DO         |
| 50  | UART3_TXD | GPIO50/UART3_TXD/IIC2_SCL/QSPI0_CS4/RESV          |
| 51  | UART3_RXD | GPIO51/UART3_RXD/IIC2_SDA/QSPI0_CS3/RESV          |
| 52  | GPIO52    | GPIO52/UART3_RTS/PWM4/IIC3_SCL/RESV               |
| 53  | GPIO53    | GPIO53/UART3_CTS/PWM5/IIC3_SDA/RESV               |
| 54  | MMC1_CMD  | GPIO54/QSPI0_CS0/MMC1_CMD/PWM0/RESV               |
| 55  | MMC1_CLK  | GPIO55/QSPI0_CLK/MMC1_CLK/PWM1/RESV               |
| 56  | MMC1_D0   | GPIO56/QSPI0_D0/MMC1_D0/PWM2/RESV                 |
| 57  | MMC1_D1   | GPIO57/QSPI0_D1/MMC1_D1/PWM3/RESV                 |
| 58  | MMC1_D2   | GPIO58/QSPI0_D2/MMC1_D2/PWM4/RESV                 |
| 59  | MMC1_D3   | GPIO59/QSPI0_D3/MMC1_D3/PWM5/RESV                 |
| 60  | GPIO60    | GPIO60/PWM0/IIC0_SCL/QSPI0_CS2/HSYNC1             |
| 61  | GPIO61    | GPIO61/PWM1/IIC0_SDA/QSPI0_CS1/VSYNC1             |
| 62  | GPIO62    | GPIO62/M_CLK2/UART3_DE/RESV/RESV                  |
| 63  | GPIO63    | GPIO63/M_CLK3/UART3_RE/RESV/RESV                  |
