# 摄影渲染复现

先在仓库根目录执行 `python project.py build`。以下命令在独立暂存区运行，使用 Blender 4.3.2、Node.js、Python 3.12、numpy、Pillow、oidn 0.2.1、ImageMagick、Noto Sans CJK SC。

```sh
cd build/photo
blender -b --python-exit-code 1 -P photo.py
OUT=loft SHOTS=6 LOFT=1 blender -b --python-exit-code 1 -P photo.py
OUT=ceiling SHOTS=8 LOFT=1 PATCH=1 blender -b --python-exit-code 1 -P photo.py
blender -b --python-exit-code 1 -P hillside.py
python package.py
```

可设置 SHOTS='1 7' 仅重渲指定编号，10 表示无菜园对照。DRAFT=1 为独立低分辨率试光。正式图按 2560 × 1440、Cycles 自适应阈值 0.015、最高 192 采样，AgX Medium High Contrast，日光仰角 34 度，室内补光按 3000 K 近似色值。CPU 版使用独立 Open Image Denoise 对色彩缓冲降噪后以 JPEG 97 输出。远山坡面和林下植被使用原相机与原建筑遮挡单独经 Cycles 渲染，合成后降噪。渲染时长统计来自 Blender 调用，含写图，不含小样与打包。客厅和厨房的楼板底面单独指定抹灰着色，厨房以同机位上部 28% 边界重算。西立面用正西机位复渲并取代受树冠遮挡的试验帧。

audit.json 记录相机、时间、封板源文件摘要与复用网格哈希。verify.py 复核参数与网格记录。仓库中的封板文件校验见根目录的 python project.py baseline。材质、倒角着色、盆栽叶簇及环境细节不作为结构校验依据。屋面遵循原模型瓦垄及屋脊，仅补充视觉收边。景深以远山分层配色模拟。室内设备保留方案模型简化造型。
