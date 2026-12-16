# House OS · 浙东乡居 ZJ_3.7

**[在线看房 · GitHub Pages](https://yuan2go.github.io/zj-rural-house/)**　[3D 漫游](https://yuan2go.github.io/zj-rural-house/ZJ_3.7_3D.html) · [2D 测距](https://yuan2go.github.io/zj-rural-house/ZJ_3.7.html) · [工程量摘要](procurement/boq_summary.md) · [结构交底](engineering/structural-handoff.md)

五层主楼、两层东副楼和一处阳光小院。从同一份毫米坐标生成平立剖、CAD、离线看房器、共享网格与比价工程量。在线入口在首次 Pages 部署成功后生效。

**当前处于方案深化阶段。** 先确认乡镇能否批准五层、屋脊 15.1 m、烟帽 15.4 m 和南挑 1 m，再由专业单位复核。约 392㎡ 采用阳台半计的方案口径。柱网仍在试排，平台梁底待实测，北沟最终接驳未定，禁止向东侧借地排水。禁止按效果图、程序通过记录或报价表直接施工。

[查看 10 张 A3 图纸](releases/ZJ_3.7/drawings/ZJ_3.7.pdf) · [摄影图册](releases/ZJ_3.7/photo/ZJ37_Album.pdf) · [厨房与烟道详图](releases/ZJ_3.7/drawings/K2N_Detail.png) · [设计依据与待核项](docs/design.md)

![南偏东视角，左为主楼，右为小院和东副楼](releases/ZJ_3.7/photo/images/01_Hero_SSE.jpg)

## 全周期工作台

|阶段|工作入口|进入下一步前确认|
|---|---|---|
|报建与决策|[四份 ADR](decisions/README.md) · [报建四至](research/01-permits-and-site.md)|批准指标、权界、邻里与高差|
|动工前研究|[八项专题状态](research/README.md)|勘察、专项节点、合同和保险记录|
|专业交底|[五条结构红线](engineering/structural-handoff.md) · [机电点位](engineering/mep-points-schedule.csv) · [门窗深化](engineering/window-door-schedule.csv) · [封样板](engineering/exterior-finish-board.md)|签章图、孔洞与专业会签|
|造价采购|[BOQ](procurement/boq.csv) · [预算](procurement/budget.csv) · [比价](procurement/vendors.md) · [增减项](procurement/change-orders.csv)|统一量价口径，书面签证|
|施工验收|[排期](construction/schedule.md) · [六份检查表](construction/checklists) · [施工日志](construction/site-log/README.md)|隐蔽记录、偏差与复检|
|竣工运维|[蓝图回填](engineering/as-built-blueprints/README.md) · [暗管](maintenance/as-built-pipes-wires.md) · [质保](maintenance/equipment-warranty.csv) · [维护日历](maintenance/periodic-tasks.md)|实测竣工图、移交与复查日期|

运行 `python project.py boq` 刷新 BOQ 和门窗几何。由同一个 openings.csv 导出器生成几何列，原备注列名为“图纸备注”。采购列按序号匹配，输出恢复图纸顺序，估算面积随尺寸重算。遇到行数、身份或列结构冲突先人工核对映射。价格空白代表未报价。金额、现场进度与质保台账由人维护。

**隐私**　证照、合同、真实姓名电话、地址和现场影像只放仓库根目录 `private/`。表格及交底只用角色、代号和脱敏结论。不要强制添加忽略文件。公开门户仅复制冻结图纸、看房器、指定图像与脱敏结构交底。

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
| `python project.py boq` | 按参数提取面积、洞口、防水、屋面、立面、栏杆和烟道，同步门窗深化表 |
| `python project.py build` | 先 verify，再生成 10 张 A3、DXF、详图、PDF、两个单文件 HTML 及 BOQ |
| `python project.py check` | 先 build，再用浏览器检查排版、离线三维与开关 |
| `python project.py baseline` | 复核当前源与封板的 SHA-256、门窗记录、摄影网格及封板文件完整性。设计变更后预期会报告差异 |
| `python project.py pages` | 校验封板，按白名单生成 build/pages/index.html 并检查链接，无需重渲 |
| `python project.py release-pack` | 按完整清单核对帧包与核心原件，生成 dist/ZJ_3.7-complete.zip |

## 发布与恢复

1. [Pages 设置](https://github.com/yuan2go/zj-rural-house/settings/pages) 的 Build and deployment → Source 选 **GitHub Actions**。推送 main 自动部署，也可在 Actions 手动运行 House OS Pages。站点只发布 build/pages/。CI 在 push、拉取请求与手动触发时另跑五项验收。
2. [GitHub Releases](https://github.com/yuan2go/zj-rural-house/releases) 创建或编辑 **v3.7**，上传 `dist/ZJ_3.7-render3d-frames.zip`（23 张过程 PNG），按需附完整包。新克隆需先将原帧包下载到 dist/ 再运行 release-pack。两份 ZIP 均不入库。

核心 SHA256SUMS 校验仓库中 59 个保留文件，SHA256SUMS.full 对应原始 82 项。完整包解压至独立空目录后可在该目录运行 `sha256sum -c SHA256SUMS`。不向冻结目录解压。瘦身针对当前文件树，保留 Git 历史。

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

## 许可

[代码采用 MIT](LICENSE)。建筑方案、图纸、模型与原创视觉成果保留所有权利，仅供学习交流，未经许可不得商业转售。Three.js 沿用其 MIT 许可。
