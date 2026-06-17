# GeoGebra Animation 12（ty3JP9wa）分析过程

> 目标链接：[https://www.geogebra.org/classic/ty3JP9wa](https://www.geogebra.org/classic/ty3JP9wa)  
> 材料页：[https://www.geogebra.org/m/ty3JP9wa](https://www.geogebra.org/m/ty3JP9wa)  
> 分析日期：2026-06-16  
> 工作区产出：`build_animation12_ggb.py`、`圆周角定理动画.ggb`

---

## 1. 问题与目标

用户希望：

1. **复刻** 该网页展示的 GeoGebra 动画；
2. **理解** 粉色扇形是如何动起来的；
3. 澄清网页链接与底层 `.ggb` 代码的关系。

本文档记录从 URL 到可复现 `.ggb` 文件的完整分析流程。

---

## 2. 从网页链接到材料 ID

GeoGebra 在线作品的 URL 末尾即为 **材料 ID（material id）**：

```
https://www.geogebra.org/classic/ty3JP9wa
                                    ^^^^^^^^
                                    材料 ID = ty3JP9wa
```

该 ID 可用于：

| 用途 | URL 模板 |
|------|----------|
| 在线播放（Classic） | `https://www.geogebra.org/classic/{id}` |
| 材料信息页 | `https://www.geogebra.org/m/{id}` |
| **下载 .ggb 文件** | `https://www.geogebra.org/material/download/format/file/id/{id}` |

**重要结论：** 网页链接只能**运行**作品，不能直接查看 XML 源码。源码在下载后的 `.ggb` 压缩包内的 `geogebra.xml` 中。

---

## 3. 下载 .ggb 并查看包结构

### 3.1 下载命令（Python）

```python
from urllib.request import urlopen
import zipfile, io

MID = "ty3JP9wa"
url = f"https://www.geogebra.org/material/download/format/file/id/{MID}"
raw = urlopen(url, timeout=30).read()

z = zipfile.ZipFile(io.BytesIO(raw))
print(z.namelist())
```

### 3.2 实际包内文件

```
geogebra_thumbnail.png
geogebra_defaults2d.xml
geogebra_defaults3d.xml
geogebra_javascript.js
geogebra.xml          ← 核心构造文件
```

### 3.3 基本信息

| 字段 | 值 |
|------|-----|
| 作品标题 | Animation 12 |
| XML 大小 | 约 26 KB |
| 主题（材料页） | Angles, Circle（角、圆） |
| 教学目标 | 圆周角定理可视化 |

---

## 4. 快速关键词扫描

对 `geogebra.xml` 做字符串计数，判断动画实现方式：

| 关键词 | 出现次数 | 含义 |
|--------|----------|------|
| `ggbscript` | 0 | 未使用 GGBScript |
| `javascript` | 0 | 按钮/对象未绑 JS |
| `StartAnimation` | 0 | 未用脚本启停动画 |
| `Locus` | 0 | 未用轨迹 |
| `Rotate` | 3 | 旋转变换（核心） |
| `CircleSector` | 2 | 扇形定义 |
| `slider` | 1 | 存在滑块配置 |
| `angle` | 10+ | 大量角度对象 |

**初步判断：** 动画由**几何构造 + 自动播放滑块**驱动，而非脚本。

---

## 5. 阅读材料页与作品结构

### 5.1 页面上可见的交互

- 白点 C、D：在圆上，可拖动，决定弧 CD；
- 粉点 E：在弧 CD 上，可拖动，为圆周角顶点；
- 白点 B：调节圆半径；
- 蓝色粗弧：圆心角所对弧；
- 粉色半透明扇形：圆周角区域，随隐藏变量 `l` 自动运动。

### 5.2 核心几何对象（按构造顺序摘要）

```
A     圆心（自由点）
B     半径控制点 → Circle(A, B) = 圆 c
C, D  圆 c 上的点 → 弧 d = CircleArc(A, D, C)
E     弧 d 上的点（圆周角顶点）
e     圆心角所对弧 CircleArc(A, C, D)
α     圆心角 Angle(C, A, D)
β     α/2
q     粉色扇形 CircleSector(E, G, H)
l     隐藏滑块，驱动整个动画
```

---

## 6. 动画驱动机制：滑块 l

### 6.1 XML 原始配置

```xml
<kernel>
    ...
    <startAnimation val="true"/>
</kernel>

<element type="numeric" label="l">
    <value val="3.33"/>
    <show object="false" label="true"/>
    <slider min="0" max="5.2" .../>
    <animation step="0.01" speed="2" type="1" playing="true"/>
    <caption val="Slide Me!"/>
</element>
```

### 6.2 含义说明

| 配置项 | 作用 |
|--------|------|
| `label="l"` | 变量名为 `l` |
| `slider min="0" max="5.2"` | 动画时间轴范围 |
| `show object="false"` | **画面上隐藏滑块**（用户不易察觉） |
| `playing="true"` | 滑块数值**自动递增** |
| `startAnimation val="true"` | 内核允许全局自动动画 |

**结论：`l` 就是一个自动播放的隐藏滑块，相当于动画的「时间」参数。**

---

## 7. 扇形如何运动：四阶段分解

粉色扇形 `q` 通过 **平移（Translate）** 和 **旋转（Rotate）** 派生出多个副本，并用 **`l` 的区间** 控制显示与插值。

### 7.1 时间轴总览

```
l:  0 -------- 1 -------- 2 -------- 3 -------- 4 -------- 5.2
    │  阶段1   │  阶段2   │  阶段3   │  阶段4   │  (缓冲)  │
    │  平移    │  旋转    │  再平移  │  再旋转  │          │
    对象 q'    对象 q''    对象 q'_1   对象 s
```

### 7.2 阶段 1：0 < l ≤ 1（平移向圆心）

```xml
<!-- E 沿半径向圆心 A 收缩 -->
<command name="Dilate">
    <input a0="E" a1="If[0 < l ≤ 1, 1 - l, 0]" a2="A"/>
    <output a0="E'"/>
</command>

<!-- 向量 u = E → E' -->
<command name="Vector">
    <input a0="E" a1="E'"/>
    <output a0="u"/>
</command>

<!-- 扇形 q 平移得到 q' -->
<command name="Translate">
    <input a0="q" a1="u"/>
    <output a0="q'"/>
</command>
```

显示条件：`0 < l ≤ 1 ∧ (g ≥ 1)`（`g` 为线段 ED，条件保证几何有效）

| l 值 | E' 位置 | 视觉效果 |
|------|---------|----------|
| 0 | E | 扇形在原位 |
| 0.5 | E 与 A 中点附近 | 扇形滑向圆心一半 |
| 1 | A | 扇形推到圆心处 |

### 7.3 阶段 2：1 < l ≤ 2（绕 A 旋转）

```xml
<command name="Rotate">
    <input a0="q'" a1="If[1 < l ≤ 2, (-(l - 1)) * γ, (-γ)]" a2="A"/>
    <output a0="q''"/>
</command>
```

- `γ` = `Angle(L, E, G)`，与 E 处几何有关；
- `l` 从 1→2 时，旋转角从 0 线性增至 `-γ`。

显示条件：`l > 1`

### 7.4 阶段 3：2 < l ≤ 3（再次平移）

```xml
<command name="Dilate">
    <input a0="E" a1="If[2 < l ≤ 3, 3 - l, 0]" a2="A"/>
    <output a0="E'_1"/>
</command>

<command name="Translate">
    <input a0="q" a1="v"/>
    <output a0="q'_1"/>
</command>
```

显示条件：`2 < l ≤ 3`

### 7.5 阶段 4：3 < l ≤ 4（旋转与圆心角弧对齐）

```xml
<command name="Rotate">
    <input a0="q'_1" a1="If[3 < l ≤ 4, (l - 3) * (360° - δ), (-δ)]" a2="A"/>
    <output a0="s"/>
</command>
```

- `δ` = `Angle(M, E, G)`；
- `l` 从 3→4 时，旋转补角，使 `s` 与圆心角弧 `c_1` 重合。

显示条件：`l > 3`

### 7.6 动画本质（一句话）

> **`l` 自动变化 → 各阶段公式算出扇形位置 → 条件显示对应副本 → 人眼看到连续运动。**

不是脚本逐帧播放，也不是单个扇形 morph，而是 **参数化几何 + 条件可见性**。

---

## 8. 几何意义

该动画演示 **圆周角定理**：

- 粉色扇形 = 圆周角 ∠CED；
- 蓝色弧 = 同弧所对的圆心角；
- 通过平移 + 绕圆心旋转，粉色区域可与蓝色弧重合；
- 故圆周角 = 圆心角的一半（β = α/2）。

---

## 9. 复刻实现

### 9.1 策略

因构造复杂、对象依赖链长，采用 **下载原文件 + 轻量定制**，而非从零手写 XML。

### 9.2 构建脚本

文件：`build_animation12_ggb.py`

```bash
python build_animation12_ggb.py
```

输出：`圆周角定理动画.ggb`

### 9.3 定制内容

| 项目 | 原版 | 复刻版 |
|------|------|--------|
| 标题 | Animation 12 | 圆周角定理动画（Animation 12） |
| 窗口 | 300×300 | 720×520 |
| 滑块 l | 隐藏 | 可见，标注「动画进度 l」 |
| 代数区 | 隐藏 | 显示 |
| 说明文字 | 无 | 增加四阶段原理 hint |

---

## 10. 如何自行验证分析结论

### 10.1 下载并解压

```bash
# 下载
curl -o ty3JP9wa.ggb "https://www.geogebra.org/material/download/format/file/id/ty3JP9wa"

# 解压（.ggb 即 zip）
unzip ty3JP9wa.ggb geogebra.xml
```

### 10.2 在 GeoGebra Classic 中

1. 打开 `.ggb`；
2. 视图 → 开启 **代数区**、**作图记录**；
3. 找到变量 `l`，观察其是否自动变化；
4. 暂停动画，手动设 `l = 0.5 / 1.5 / 3.8`，观察扇形位置；
5. 右键粉色扇形 → 属性 → 查看定义与显示条件。

### 10.3 在 XML 中搜索

```bash
grep -E "label=\"l\"|CircleSector|Translate|Rotate|showObject" geogebra.xml
```

---

## 11. 分析流程图（总览）

```mermaid
flowchart TD
    A[网页 URL ty3JP9wa] --> B[提取材料 ID]
    B --> C[下载 .ggb 文件]
    C --> D[解压得到 geogebra.xml]
    D --> E[关键词扫描]
    E --> F{有脚本?}
    F -->|否| G[定位滑块 l + 几何变换]
    F -->|是| H[分析 ggbscript/JS]
    G --> I[按 l 区间分解四阶段]
    I --> J[理解圆周角定理演示]
    J --> K[编写 build_animation12_ggb.py]
    K --> L[输出圆周角定理动画.ggb]
```

---

## 12. 常见问题

### Q1：网页链接能直接看代码吗？

**不能。** 链接是播放器；代码在 `.ggb` → `geogebra.xml` 中。

### Q2：`l` 是滑块吗？

**是。** 隐藏、自动播放的数值滑块，范围 0～5.2。

### Q3：扇形是一个在变形吗？

**不完全是。** 同一扇形 `q` 派生出 `q'`、`q''`、`q'_1`、`s` 多个副本，由 `l` 决定显示哪一个，并在区间内用 `l` 插值位置/角度。

### Q4：用了 JavaScript 吗？

**几乎没有。** `geogebra_javascript.js` 仅含空的 `function ggbOnInit() {}`。

---

## 13. 参考链接

- [Animation 12 在线播放](https://www.geogebra.org/classic/ty3JP9wa)
- [材料页](https://www.geogebra.org/m/ty3JP9wa)
- [GeoGebra 脚本说明](https://geogebra.github.io/docs/manual/en/Scripting/)
- [下载 API（材料 ID）](https://www.geogebra.org/material/download/format/file/id/ty3JP9wa)

---

## 14. 本工作区相关文件

| 文件 | 说明 |
|------|------|
| `build_animation12_ggb.py` | 从 ty3JP9wa 下载并定制生成 ggb |
| `圆周角定理动画.ggb` | 复刻产物，含中文说明与可见滑块 l |
| `build_scripting_demo_ggb.py` | 另：GGBScript/JS 脚本演示（无关本动画） |
