# Unroll unit circle（Unroll1MD.html）分析过程

> 目标链接：[http://dmentrard.free.fr/GEOGEBRA/Maths/Unroll1MD.html](http://dmentrard.free.fr/GEOGEBRA/Maths/Unroll1MD.html)  
> 作者：Daniel Mentrard（构造日期：2014-02-24）  
> 分析日期：2026-06-16  
> 工作区产出：`build_unroll_circle_ggb.py`、`单位圆展开.ggb`

---

## 1. 问题与目标

用户希望：

1. **复刻** 该网页展示的「单位圆展开」GeoGebra 动画；
2. **理解** 圆是如何被「展开」的；
3. 了解该页面与 GeoGebra 官网作品在获取源码方式上的差异。

本文档记录从 HTML 页面到可复现 `.ggb` 文件的完整分析流程。

---

## 2. 与 GeoGebra 官网作品的关键区别

| 对比项 | GeoGebra 官网（如 ty3JP9wa） | 本页面（Mentard 自建站） |
|--------|------------------------------|---------------------------|
| 作品载体 | 独立 `.ggb` 材料 ID | HTML 页面内嵌 |
| 获取方式 | `.../material/download/format/file/id/{id}` | 解析 HTML 中的 `ggbBase64` |
| 播放方式 | `deployggb.js` + 材料 ID 或 Base64 | 同左，Base64 写在页面脚本里 |
| 能否直接看代码 | 否，需下载 `.ggb` | 否，需解码 Base64 得 `.ggb` |

**重要结论：** 该链接同样是**播放器页面**，不能直接看到 XML；但源码不是单独文件，而是 **Base64 嵌在 HTML 里**。

---

## 3. 从 HTML 页面提取 .ggb

### 3.1 抓取页面并定位嵌入数据

```python
import base64
import re
from urllib.request import urlopen

URL = "http://dmentrard.free.fr/GEOGEBRA/Maths/Unroll1MD.html"
html = urlopen(URL, timeout=30).read().decode("utf-8", errors="replace")

match = re.search(r'"ggbBase64":"([^"]+)"', html)
if not match:
    raise RuntimeError("ggbBase64 not found")

raw = base64.b64decode(match.group(1))
Path("单位圆展开.ggb").write_bytes(raw)
```

### 3.2 页面中的 GGBApplet 参数（摘要）

HTML 内嵌类似结构：

```javascript
var parameters = {
  "id": "ggbApplet",
  "width": 1150,
  "height": 600,
  "showToolBar": false,
  "showMenuBar": false,
  "ggbBase64": "UEsDBBQACAgIACSBIVo...",
  "language": "fr",
  ...
};
var views = { "is3D": 0, "AV": 0, "SV": 0, "CV": 0, "EV2": 0, "CP": 0, "PC": 0, "DA": 0, "FI": 0, "PV": 0, "macro": 0 };
var applet = new GGBApplet('5.0', parameters, views);
```

- `ggbBase64`：整个 `.ggb` 文件的 Base64 编码（解码后即为 zip）
- 无独立 `.ggb` URL；复刻必须走 **HTML → Base64 解码** 这条路

### 3.3 解码后的包结构

```
868c5e11c4dcc792a18be76d5e8f150a/logo.png   ← 页面角标图片
geogebra_javascript.js                        ← 空壳 ggbOnInit
geogebra_defaults2d.xml
geogebra_defaults3d.xml
geogebra.xml                                  ← 核心构造（约 43 KB）
```

| 字段 | 值 |
|------|-----|
| 作品标题 | Unit circle |
| 作者 | Daniel Mentrard |
| GeoGebra 版本 | 5.0.803.0 |
| 文件大小 | 约 11 KB（压缩后） |

---

## 4. 快速关键词扫描

对 `geogebra.xml` 统计实现手段：

| 关键词 | 次数 | 含义 |
|--------|------|------|
| `ggbscript` | 0 | 未使用 GGBScript |
| `javascript`（对象脚本） | 0 | 未使用按钮/对象 JS |
| `playing="true"` | 0 | **无自动播放滑块** |
| `Extend` | 31 | 核心：展开进度参数 |
| `Translate` | 9 | 平移展开 |
| `Rotate` | 4 | 旋转分点/辅助结构 |
| `Sequence` | 11 | 批量生成分点、圆、线段 |
| `Zip` | 2 | 多圆堆叠 |
| `CircleArc` | 2 | 圆弧 |
| `PolyLine` | 1 | 折线包络 |
| `betaRegularized` | 2 | 缓动函数（高度动画） |

**初步判断：** 动画由用户拖动滑块 **`Extend`（0→1）** 手动驱动，配合大量 **平移 / 序列 / 条件显示** 实现展开效果，不用脚本。

---

## 5. 页面上可见的交互元素

| 元素 | 类型 | 作用 |
|------|------|------|
| **A** | x 轴上的红点 | 圆心（可拖动） |
| **a** | 圆 `Circle(A, R)` | 单位圆（R 默认 1，滑块隐藏） |
| **B** | 圆上点 | 弧的起点参考 |
| **B'** | 弧终点 | 与旋转、弧长相关 |
| **Extend** | 红色滑块 0→1 | **展开进度**（用户拖动） |
| **m** | 滑块 1→16 | 圆周分割数（点越多越平滑） |
| **liste1** | 点列表 | 圆周一圈的分点 |
| **liste2** | 点列表 | 当前展开弧上的分点 |
| **d'** | 圆弧 | 被平移展开的弧段 |
| 文字 Unroll / Roll | 静态标注 | 展开 / 卷起方向提示 |

---

## 6. 展开动画的核心机制

### 6.1 总体思路（一句话）

> 把圆弧和弧上的分点，沿水平方向 **平移 `Extend · u`**；`Extend` 从 0 到 1，视觉上就像圆被沿直线「铺开」。

其中 **`u = Vector(B, E)`** 是沿 x 轴方向的单位展开向量（E 为原点 (0,0)）。

### 6.2 展开方向向量 u

```xml
<command name="Vector">
    <input a0="B" a1="E"/>
    <output a0="u"/>
</command>
```

- `B` = 圆上点 `A + (R, 0)`
- `E` = `(0, 0)`
- `u` 指向 +x，长度等于半径 R

### 6.3 弧段平移（核心）

原弧 `d = CircleArc(C, B, B')`，平移后：

```xml
<command name="Translate">
    <input a0="d" a1="Vector[(Extend * u)]"/>
    <output a0="d'"/>
</command>
<element type="conicpart" label="d'">
    <condition showObject="Extend > 0"/>
    ...
</element>
```

| Extend | 效果 |
|--------|------|
| 0 | `d'` 与 `d` 重合（未展开） |
| 0.5 | 弧向 +x 平移半个半径 |
| 1 | 弧完全铺开 |

### 6.4 弧上分点同步平移

```xml
<command name="Sequence">
    <input a0="Rotate[B, i, C]" a1="i" a2="0" a3="α" a4="α / ((2 * m))"/>
    <output a0="liste2"/>
</command>

<command name="Translate">
    <input a0="liste2" a1="Vector[(Extend * u)]"/>
    <output a0="liste2'"/>
</command>
```

- `liste2`：在圆心角 α 范围内，用 `m` 等分生成的点
- `liste2'`：随 `Extend` 一起平移，形成「展开后」落在直线上的点列

### 6.5 其他随 Extend 平移的对象

同一向量 `Extend * u` 还作用于：

| 对象 | 说明 |
|------|------|
| `e''` | 水平基线段 |
| `B'_{1}`, `B''` | 弧端点的平移副本 |
| `Sequence[Rotate[...], ...]` | 辅助点列的平移 |

共 **9 处 `Translate`**，保证圆、弧、点、线段 **整体协调移动**。

### 6.6 条件显示（Extend 分段）

部分对象仅在特定进度出现，例如：

| 条件 | 显示内容 |
|------|----------|
| `Extend > 0` | 平移后的弧 `d'`、点列 `liste2'` |
| `Extend ≥ 1` | 展开完成后的标注、辅助线、函数图像 |
| `Extend > 0.12` | 早期分段结构 |
| `Extend > 0.5` | 中期分段结构 |
| `Extend > 0.99` | 接近完全展开时的细节 |
| `Extend ≟ 1` | 仅在完全展开时显示的线段 `h'` |

这是 **分段揭示** 复杂构造，避免未完成时画面混乱。

---

## 7. 多圆堆叠与高度缓动（辅助机制）

除水平展开外，作者还构建了 **竖直方向多圆堆叠** 效果：

### 7.1 缓动：Extend → Animat1 → Animat2

```xml
<command name="Min">
    <input a0="Max[betaRegularized(2, 2.3, Extend), 0.0001]" a1="0.9999"/>
    <output a0="Animat1"/>
</command>

<expression label="f" exp="f(x) = tan((x * pi / 2))" type="function"/>
<expression label="Animat2" exp="f(Animat1)" />
<expression label="C" exp="A + (0, Animat2)" type="point" />
```

- `betaRegularized`：平滑过渡（非线性）
- `tan`：将 [0,1] 映射为快速上升的高度
- `C`：堆叠圆的圆心高度随 `Extend` 变化

### 7.2 Zip 生成多圆

```xml
<command name="Sequence">
    <input a0="A + (i, 0)" a1="i" a2="R" a3="R"/>
    <output a0="Pointdebut"/>
</command>

<command name="Zip">
    <input a0="Circle[C, B]" a1="B" a2="Pointdebut"/>
    <output a0="Cercles"/>
</command>
```

在 A 右侧水平排列多个圆心，每个圆半径联动，形成「圆筒展开」的视觉层次。

### 7.3 圆周分点 liste1

```xml
<command name="Sequence">
    <input a0="Rotate[B, i, A]" a1="i" a2="0" a3="6.283185..." a4="pi / m"/>
    <output a0="liste1"/>
</command>
```

`m` 越大，圆周上红点越密，展开后直线上的点也越密。

---

## 8. 动画驱动方式对比（本作品 vs Animation 12）

| 对比 | Unroll unit circle | Animation 12（ty3JP9wa） |
|------|-------------------|---------------------------|
| 驱动变量 | `Extend` 滑块 | `l` 滑块 |
| 自动播放 | **否**（用户手动拖） | **是**（隐藏自动循环） |
| 主要变换 | `Translate`（平移） | `Translate` + `Rotate`（平移+旋转） |
| 脚本 | 无 | 无 |
| 教学主题 | 单位圆展开、弧长直观 | 圆周角定理 |

---

## 9. 几何意义

该作品直观展示：

1. **圆的弧可以「铺」成直线段**（弧长 ≈ 半径 × 圆心角弧度）；
2. 圆周上的点随弧展开，**等距地落在直线上**；
3. 当 `Extend = 1` 时，可对比展开长度与 `2πR`（单位圆即 `2π`）；
4. 调节 `m` 可理解「分割越细，折线越接近圆弧」。

---

## 10. 复刻实现

### 10.1 策略

构造约 43 KB XML，含 Zip、Sequence、条件显示等，**不宜从零手写**。采用：

```
HTML 页面 → 提取 ggbBase64 → 解码 .ggb → 轻量定制（中文标注）→ 输出
```

### 10.2 构建脚本

文件：`build_unroll_circle_ggb.py`

```bash
python build_unroll_circle_ggb.py
```

输出：`单位圆展开.ggb`

### 10.3 定制内容

| 项目 | 原版 | 复刻版 |
|------|------|--------|
| 标题 | Unit circle | 单位圆展开（Unroll unit circle） |
| Unroll / Roll | 英文 | 展开 Unroll / 卷起 Roll |
| Extend 滑块 | 无标题 | 展开进度 Extend |
| 说明 | You can move point A | 可拖动点 A；增加 hint_cn 原理说明 |

---

## 11. 自行验证分析结论

### 11.1 提取并解压

```python
import base64, io, re, zipfile
from urllib.request import urlopen

html = urlopen("http://dmentrard.free.fr/GEOGEBRA/Maths/Unroll1MD.html").read().decode()
raw = base64.b64decode(re.search(r'"ggbBase64":"([^"]+)"', html).group(1))
zipfile.ZipFile(io.BytesIO(raw)).extractall("unroll_extracted")
```

### 11.2 在 GeoGebra Classic 中

1. 打开 `单位圆展开.ggb`；
2. 拖动红色 **Extend** 从 0 到 1，观察弧 `d'` 与点列 `liste2'`；
3. 在代数区输入 `Extend = 0.3` 等，看平移距离是否为 `0.3 * |u|`；
4. 改变 **m**，观察 `liste1` / `liste2` 密度；
5. 拖动 **A**，圆心位置改变，展开方向仍沿 +x。

### 11.3 在 XML 中搜索

```bash
# 解压后
grep -E "Extend|Translate|liste2|CircleArc|betaRegularized" geogebra.xml
```

---

## 12. 分析流程图（总览）

```mermaid
flowchart TD
    A[Unroll1MD.html] --> B[抓取 HTML 源码]
    B --> C[正则提取 ggbBase64]
    C --> D[Base64 解码]
    D --> E[得到 .ggb zip]
    E --> F[读取 geogebra.xml]
    F --> G{有脚本?}
    G -->|否| H[定位滑块 Extend]
    H --> I[分析 Translate / Sequence]
    I --> J[理解平移展开原理]
    J --> K[编写 build_unroll_circle_ggb.py]
    K --> L[输出 单位圆展开.ggb]
```

---

## 13. 常见问题

### Q1：这个网页能直接下载 .ggb 吗？

**不能。** 没有类似 GeoGebra 官网的 `material/download` 链接；必须从 HTML 的 `ggbBase64` 字段解码。

### Q2：展开是自动动画吗？

**不是。** `Extend` 滑块 `playing="false"`，需要**用户手动拖动**（或右键开启动画）。与 Animation 12 的自动循环 `l` 不同。

### Q3：「展开」在数学上做了什么？

把弧 `d` 和点列 `liste2` 沿向量 **`Extend · u`** 平移；`Extend∈[0,1]` 控制平移比例。

### Q4：为什么有那么多 Sequence 和 Zip？

- `Sequence`：批量生成圆周分点、弧上分点、辅助线段；
- `Zip`：对每个圆心位置生成一个圆，形成多圆堆叠的视觉效果。

### Q5：用了 JavaScript 吗？

**几乎没有。** `geogebra_javascript.js` 仅含 `function ggbOnInit() {}`。

---

## 14. 参考链接

- [Unroll unit circle 原页](http://dmentrard.free.fr/GEOGEBRA/Maths/Unroll1MD.html)
- [Daniel Mentrard GeoGebra 索引](http://dmentrard.free.fr/GEOGEBRA/index.htm)
- [GeoGebra 脚本说明](https://geogebra.github.io/docs/manual/en/Scripting/)
- 本仓库相关：`Animation12_ty3JP9wa_分析过程.md`（同类「滑块驱动几何」分析）

---

## 15. 本工作区相关文件

| 文件 | 说明 |
|------|------|
| `build_unroll_circle_ggb.py` | 从 HTML 提取 Base64 并生成 ggb |
| `单位圆展开.ggb` | 复刻产物（含中文说明） |
| `Animation12_ty3JP9wa_分析过程.md` | 另一则滑块驱动动画的分析 |
