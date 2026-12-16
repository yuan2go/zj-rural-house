# 浙东乡居 · ZJ_3.7

一座五层主楼、两层东副楼和一处阳光小院。用同一份毫米坐标生成平立剖、CAD、离线看房器和 Blender 场景。

[查看 10 张 A3 图纸](releases/ZJ_3.7/drawings/ZJ_3.7.pdf) · [摄影图册](releases/ZJ_3.7/photo/ZJ37_Album.pdf) · [厨房与烟道详图](releases/ZJ_3.7/drawings/K2N_Detail.png) · [设计依据与待核项](docs/design.md)

![南偏东视角，左为主楼，右为小院和东副楼](releases/ZJ_3.7/photo/images/01_Hero_SSE.jpg)

## 直接看图

在 GitHub 打开下列 HTML 文件后选择 **Download raw file**，保存到电脑并用支持 WebGL2 的浏览器打开。两个页面均可离线使用。GitHub 文件页只展示源码。

| 内容 | 入口 |
|---|---|
| 二维审图、分层、测距 | [ZJ_3.7.html](releases/ZJ_3.7/drawings/ZJ_3.7.html) |
| 七机位、餐厨与后桥特写、临时菜园和老虎窗开关 | [ZJ_3.7_3D.html](releases/ZJ_3.7/render3d/ZJ_3.7_3D.html) |
| 分张图纸 | [PNG](releases/ZJ_3.7/drawings/png) · [SVG](releases/ZJ_3.7/drawings/svg) · [DXF](releases/ZJ_3.7/drawings/dxf) |
| 尺寸与统计 | [分区面积](releases/ZJ_3.7/drawings/areas.csv) · [门窗表](releases/ZJ_3.7/drawings/openings.csv) |
| 三维与摄影 | [七机位总览](releases/ZJ_3.7/ZJ_3.7_Views.jpg) · [摄影拼图](releases/ZJ_3.7/photo/ZJ_3.7_Photo_Views.jpg) · [九张单图及无菜园对照](releases/ZJ_3.7/photo/images) |

## 设计基准

[spec.json](spec.json) 是当前方案的唯一几何输入。X 向东，Y 向北，Z 向上，单位 mm。主楼首层南墙为 Y=0，室内完成面为 Z=0。

- 三个 4000 开间，场地控制框 12000 × 10000。主楼在西侧 8000，三至五层南沿至 Y=−1000。东侧 4000 南院北厨，副楼顶为三层晒衣露台。
- 二层西添柴、东炒菜，柴堆 350 × 600。烟管从二层北墙 +4840 出，转至 +5050，沿主楼北墙升至 +15400。
- 全栋 57 个洞口，含六扇西窗与四扇北侧平台窗。全栋无电梯井，五层无卫生间。临时菜园在宅基地外，排水不向东侧借地排放。

这些图用于方案沟通与深化。结构、消防、烟道、燃气、边坡及排水接驳还需现场与专业核实。几何测试不构成施工许可或安全认证。

## 从干净环境开始

建议 Linux、Python 3.12、Node.js 22。安装系统 Cairo 和中文字体。Three.js 已随仓库提供，[上游许可证](render3d/web_viewer/LICENSE)随附。常规出图无需 Blender。

```bash
git clone https://github.com/yuan2go/zj-rural-house.git
cd zj-rural-house
# Debian / Ubuntu
sudo apt-get install -y libcairo2 fonts-noto-cjk
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium
python project.py check
python project.py baseline
```

已有 Chromium 时可用环境变量 CHROME 指定可执行文件绝对路径。Windows 用户可在 WSL2 中运行。不要以 Python 优化模式运行，测试需要启用断言。

| 命令 | 用途 |
|---|---|
| `python project.py verify` | 几何、故障注入、Node 网格与门窗一致性 |
| `python project.py build` | 先 verify，再生成 10 张图、详图、PDF 和两个单文件 HTML |
| `python project.py check` | 先 build，再用浏览器检查排版、离线三维与开关 |
| `python project.py baseline` | 复核当前源与封板的 SHA-256、门窗记录、摄影网格及封板文件完整性。设计变更后预期会报告差异 |

## 工程目录与迭代

| 路径 | 职责 |
|---|---|
| [src/](src) | 平立剖场景、坐标转换、面积、DXF、排版与回归测试 |
| [render3d/](render3d) | 共用网格、WebGL、七机位 Blender 及场景验收 |
| [photo/](photo) | 独立摄影材质、灯光、远山、降噪和图册 |
| [releases/ZJ_3.7/](releases/ZJ_3.7) | 不随日常编辑变化的历史交付及校验清单 |
| build/ | 本地源码副本与生成物，不提交 |

先读 [AGENTS.md](AGENTS.md)。修改根目录源文件后重新执行命令。新图在 `build/ZJ_3.7/ZJ_3.7/`，新三维页面在 `build/ZJ_3.7/render3d/ZJ_3.7_3D.html`。两级同名目录用于兼容原出图程序。重现封板环境时请先移走旧 build 目录，避免复用旧渲染帧。

### 可选渲染

先完成 build，另装 Blender 4.3.2 和 ImageMagick。七机位方案预览与 [摄影渲染](photo/README.md) 分开运行。后者需要额外的降噪依赖和较长的计算时间。

在根目录执行 `python -m pip install -r requirements-render.txt` 安装两套渲染脚本共用的降噪依赖。

```bash
cd build/ZJ_3.7/render3d
python preview.py
sh run_blender.sh --width 2048 --samples 5 --pass-type color --garden true --dormer true
python pack.py
cd ..
python src/deliver.py
```

如需下载完整工程，在 GitHub 选择 Code → Download ZIP。源码、离线页面和封板图纸都随仓库提供。
