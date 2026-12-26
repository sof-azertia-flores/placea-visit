# 继续制作榆州大学

[返回漫游说明](../README.md)　·　[校园地图](map.jpg)

使用 Godot 4.7.2 标准版。以下命令均从含有 `project.godot` 的工程根目录执行，假定引擎的命令名为 `godot`。从仓库下载后可以直接导入，按 **F5** 运行。日常编辑和漫游无需安装 Python。

## 先验证一次

```sh
godot --headless --import
godot --headless -s tools/verify.gd
```

测试脚本实例化游戏主场景，逐一走完 16 个地点间的 240 条有向路线，检查每一步的位移、终点距离和校园节点是否保持不变。它还会测试中断路线、在楼梯上改道、手动上下楼、双向过连廊、从桥下穿过、湖岸阻挡、读物件、就座与声控灯。最后一行应为 `Checks failed 0`。检查画面和声音需要启动带图形界面的游戏。

## 场景如何连接

`Main.tscn` 引用 `scenes/Campus.tscn`。后者在同一世界中实例化 20 个分区，运行时只调整灯光、反射和远处细节的可见性。镜头沿道路和楼梯移动，过门时保留当前位置和朝向。地图默认按路径行走，只有主动切换到“直接定位”才会跳到目标坐标。

| 要改的内容 | 主要文件 |
| --- | --- |
| 路网、操场、看台、地标和全校布局 | `tools/site.py` |
| 楼体、门洞、走廊、楼梯与楼层高度 | `tools/buildings.py` |
| 512、图书馆、桌游社、设计专教和二食堂 | `tools/rooms.py`、`tools/inside.py` |
| 三四号楼与连廊、两座场馆、南园 | `tools/teaching.py`、`tools/sport.py`、`tools/garden.py` |
| 植被、岸边、建筑小品、几何体 | `tools/nature.py`、`tools/campus.py`、`tools/mesh.py` |
| 分区规则与场景写入 | `tools/bake.gd` 的 `district()` |
| 位置与交互、镜头、昼夜、声音 | `src/main.gd`、`src/hud.gd`、`src/ambience.gd` |

可以在主场景根节点下单独放置新模型。生成器会覆写 `scenes/Campus.tscn`、生成的分区和天鹅模型，请先将手工修改另存。移动使用预计算的步行网格，编辑器里新加的碰撞体不会自动改变这张网格。要让新家具挡路，建议在相应的 Python 场景函数里创建模型并用 `block()` 指定占地，然后重建。

## 从任意位置检查通行

装好下节列出的 Python 依赖后，可以单独运行 `python tools/check_walk.py`。它只读取游戏实际使用的两份数据，先检查仅沿四个方向移动时所有可行走点是否连成一片，再逐一检查每个点到每个目的地的方向、终点和步数上限。这样能发现某个拐角只能斜穿、楼梯中段断路、导航路线绕圈等问题。

这项检查覆盖地图按钮以外的起点。引擎中的 `verify.gd` 另外测试实际移动时每一步的距离与高度差，以及菜单和物件的交互。

## 修改建筑后重建

推荐使用 Python 3.11 或更高版本和独立虚拟环境。下列命令使用 POSIX shell。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r tools/requirements.txt
python tools/site.py
python tools/walk.py
python tools/check_walk.py
python tools/shadows.py
godot --headless -s tools/bake.gd -- campus swan
godot --headless --import
godot --headless -s tools/verify.gd
```

- `site.py` 将带有材质、法线和顶点颜色的几何数据写到 `tools/campus.bin` 和 `tools/swan.bin`，地点与楼层信息写入 `src/campus.json`。
- `walk.py` 调用 `clearance.py` 核对模型三角面与通行空间，剔除独立区域。它按地图顺序排列地点，计算到各目的地的最短加权路径，生成 `src/paths.dat`。每次运行 `site.py` 后都要重新运行这一步。
- `shadows.py` 烘焙三个时段的地面阴影，供低画质模式使用。随后 `bake.gd` 把模型转为可单独打开的 Godot 场景。临时的两个 `.bin` 文件无需提交。

世界单位为米。步行网格为 780 × 662 × 6，原点在 `(-50, 0.425, -54)`，水平间隔 0.2 米，高度以 0.1 米为单位。每格以相对高度加一表示地面，零表示不可通行。分层索引为 `floor((h + 8) / 36)`，其中 h 为相对于原点的高度格数。坡道连接相邻高度。运行时的 `cell_at()` 和 `trace_path()` 使用同一套坐标。调整网格范围时要同步修改 `src/main.gd` 中的常量和换算公式。

## 标牌、字体和贴图

原有贴图与字体子集已经随工程提交。若需要额外汉字，可在装有 Noto CJK 的 Linux 环境下调整 `tools/fonts.py`、`tools/atlas.py` 和 `tools/textures.py` 中的字体路径。设置环境变量 `YUZHOU_BRUSH` 指向完整的马善政 TTF，再运行 `python tools/fonts.py` 重建子集。缺少源字体时脚本会保留相应的现有字体。

`python tools/atlas.py` 生成楼牌、物件字样和花布图案。默认使用工程内的毛笔字子集。`python tools/textures.py` 重建表面纹理等资源。完成后重新运行 `godot --headless --import`。新加的地名、物件文字和标牌都应在游戏里实际查看。

## 导出与录像

通过 Godot 编辑器安装同版本的导出模板。导出路径在工程目录的上一级。网页启动页由 `shell.py` 在每次 Web 导出后补上。

```sh
mkdir -p ../builds/web ../builds/linux ../builds/windows
godot --headless --export-release Web
python tools/shell.py
godot --headless --export-release Linux
godot --headless --export-release "Windows Desktop"
godot --headless --export-release macOS
```

在工程根目录运行 `python -m http.server 3000 --bind 127.0.0.1 --directory ../builds/web`，用支持 WebGL 2 的浏览器打开 [本机网页](http://127.0.0.1:3000/)。可在地址末尾加 `?quality=low` 降低渲染开销，或用 `?quality=high` 查看实时阴影。桌面程序与同名的 PCK 文件放在一起。macOS 预设使用临时签名，未配置公证。

下面的命令通过 Godot Movie Maker 录制从湖边长椅走到 512 的过程。需要可用的图形环境。最后两个数字分别是起点和终点的地图编号减一。

```sh
godot --write-movie ../campus.avi --fixed-fps 24 --disable-vsync -s tools/walkthrough.gd -- 0 1
```
