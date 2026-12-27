# 光格 LumaCube

把三阶魔方的转动变成灯光流动。六个面各有 9 颗 RGB 灯，中央格分成左右两枚按键。正对一面，按左键顺时针转 90°，按右键逆时针转 90°。操作面更新颜色，周围四条边的 12 格沿转动方向滚动。

**[在线试玩双魔方教室](https://miluu2333.github.io/LumaCube/)** · [离线下载](https://github.com/miluu2333/LumaCube/archive/refs/heads/main.zip) · [教学说明](docs/教学说明.md)

![左边示范、右边跟练的光格教室](media/Classroom.png)

## 跟着练

下载后解压，打开 [docs/index.html](docs/index.html) 即可离线使用。点“自动演示”看打乱和复原过程，可以暂停、回退和重播。点“跟着练”从同一局开始。按错时，课堂会指出反向按键，也可以从当前颜色重新规划。

连接实体后，右侧实时显示收到的灯面状态。点“讲解当前局”，左侧从当前 54 格出发逐步演示。实体上长按绿面双键打乱，白面双键开关灯光提示。六个面的操作见[按键说明](docs/操作说明.md)。

## 制作一台光格

![墨黑外壳与中心双键的设计渲染](hardware/structure/Ink.png)

- [原理图与 PCB](hardware/Face6/LumaCubeFace.eprj3) 使用嘉立创 EDA 专业版打开。六面共用 68.58 mm 方板，12 键组成 3×4 矩阵，占 7 个 IO。灯链占 1 个 IO。
- [物料清单](hardware/BOM.csv) · [接线表](docs/接线表.csv) · [装配说明](hardware/structure/装配说明.md) · [FreeCAD 装配](hardware/structure/Luma_R5.FCStd) · [STEP](hardware/structure/Luma_R5.step)。
- [单面试片](hardware/structure/TrialWall.3mf) 和[透光件](hardware/structure/TrialLights.3mf) 可先试装一面。整机打印工程、STL、参数脚本都在 [结构目录](hardware/structure/)。
- [Nano 固件](LumaCube.hex) 适用于 ATmega328P 16 MHz。[ESP32-C3 网关镜像](Bridge/ESP32C3-4MB.bin) 适用于 4 MB Flash，合并镜像从 0x0 烧写。接线、供电、烧录与 USB 调试见 [WiFi 说明](docs/WiFi.md)。

### 接线要点

每面正视时 J1 在下，左起 1 到 7。U 的 J1 靠 F，D 的 J1 靠 B，其余四面 J1 靠 D。LED 从左上开始，第一排向右，第二排向左，第三排向右。SW1 对应左键，二极管条纹侧接 K1/K2。

Nano D8 串 330 Ω 接 U 的 DIN，再按 U、R、F、D、L、B 顺序串接灯板。各面 4 脚接下一面 3 脚，末端悬空。D2、D3、D4 逐行拉低，D5、D6、D7、D9 内部上拉。电源和地星形并联，入口并 470 µF。外部稳压 5V 接 Nano 5V 和灯板 V5，WiFi 版建议 2A。先烧录再接外部电源，避免同时从 USB 和外部供电。

## 软件与构建

浏览器使用 [min2phase.js](https://github.com/cs0x7f/min2phase.js) 的双阶段求解，按 90° 按键计步。Nano 使用三步内搜索和压缩操作记录。可选的 [LED Cube 投屏适配器](led_teacher.py) 调用 [François Georgy 的项目](https://github.com/francoisgeorgy/led-cube-python) 显示教学动作。安装与启动方法见[教学说明](docs/教学说明.md)。

在仓库根目录运行以下命令。界面在浏览器中运行，生成的网页同时嵌入 ESP32-C3 固件。编译网关需要 Arduino ESP32 3.2.1。

```sh
python bundle.py
avr-g++ -Os -std=c++11 -mmcu=atmega328p -DF_CPU=16000000UL nano.cpp -o cube.elf
avr-objcopy -O ihex -R .eeprom cube.elf LumaCube.hex
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc Bridge
```

### 验证

```sh
g++ -std=c++11 -O2 test.cpp -o test-cube
./test-cube
node benchmark.js
python -m pip install playwright pillow
python -m playwright install chromium
python testLesson.py
```

已完成原理图和 PCB 的 DRC、装配干涉检查、Bambu Studio 试切片、两套固件编译和浏览器教学测试。与上游模型比对了 100 个局面的 12 种按键，共 1200 次转动。**当前为数字样机，尚未实际打板、打印或联机测试。** 图中发光效果为渲染示意。

## 许可

项目原创部分按 [GPL-3.0-or-later](LICENSE) 发布。第三方 min2phase.js 使用 [MIT 许可](vendor/min2phase.MIT.txt)，作者 Chen Shuang，固定版本 [0ba83a6](https://github.com/cs0x7f/min2phase.js/tree/0ba83a6177d816f72af1a45c9015349da597456a)。LED Cube 适配器调用独立安装的上游项目。
