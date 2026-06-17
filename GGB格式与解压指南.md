# GeoGebra `.ggb` 文件格式与解压指南

> 适用对象：需要查看、复刻、修改 GeoGebra 作品源码的开发者  
> 工作区示例：`单位圆展开.ggb`、`圆周角定理动画.ggb`、`脚本演示.ggb` 等

---

## 1. 核心结论

| 问题 | 答案 |
|------|------|
| `.ggb` 是什么？ | **ZIP 压缩包**，扩展名改为 `.ggb` |
| 真正的「源码」在哪？ | 包内的 **`geogebra.xml`** |
| 能否用解压软件打开？ | **可以**（7-Zip、WinRAR、系统自带解压） |
| 改完 zip 能当 ggb 用吗？ | **可以**，重新打包为 zip 后改回 `.ggb` 即可 |

GeoGebra Classic / 网页播放器打开 `.ggb` 时，内部就是按 ZIP 解压后读取 XML 与资源文件。

---

## 2. 文件格式概览

```
example.ggb  (ZIP 容器)
├── geogebra.xml                 ← 必需：全部构造、界面、脚本引用
├── geogebra_javascript.js       ← 可选：全局 JavaScript
├── geogebra_defaults2d.xml      ← 常见：2D 默认视图设置
├── geogebra_defaults3d.xml      ← 常见：3D 默认视图设置
├── geogebra_thumbnail.png       ← 可选：缩略图
├── geogebra_macro.xml           ← 可选：自定义工具/宏
└── {hash}/logo.png              ← 可选：嵌入的图片等资源
```

### 2.1 各文件职责

| 文件 | 是否必需 | 内容说明 |
|------|----------|----------|
| `geogebra.xml` | **是** | 点、线、圆、滑块、按钮、公式、动画、显示条件、`ggbscript` / `javascript` 绑定等 |
| `geogebra_javascript.js` | 否 | 全局 JS，常见入口 `function ggbOnInit(name, api) { ... }` |
| `geogebra_defaults2d.xml` | 通常有 | 2D 坐标系、网格、样式默认值 |
| `geogebra_defaults3d.xml` | 通常有 | 3D 视图默认值 |
| `geogebra_thumbnail.png` | 否 | 材料缩略图，不影响几何逻辑 |
| `geogebra_macro.xml` | 否 | 用户自定义工具 |
| 子目录内图片 | 否 | 构造中 `<element type="image">` 引用的 PNG 等 |

### 2.2 工作区内实际样例

本仓库中几个 `.ggb` 解压后的文件列表：

**单位圆展开.ggb**（约 11 KB）

```
868c5e11c4dcc792a18be76d5e8f150a/logo.png
geogebra_javascript.js
geogebra_defaults2d.xml
geogebra_defaults3d.xml
geogebra.xml
```

**圆周角定理动画.ggb**（约 27 KB）

```
geogebra_thumbnail.png
geogebra_defaults2d.xml
geogebra_defaults3d.xml
geogebra_javascript.js
geogebra.xml
```

**弹簧简谐运动.ggb**（约 149 KB，含额外图片）

```
geogebra_defaults2d.xml
geogebra_defaults3d.xml
geogebra_javascript.js
geogebra.xml
cea4c7e034f46842ac8059d5f8c6a19a/rtbiboard.png
geogebra_thumbnail.png
```

---

## 3. `geogebra.xml` 结构（简图）

```xml
<?xml version="1.0" encoding="utf-8"?>
<geogebra format="5.0" version="5.0.803.0" app="classic" ...>
  <gui>...</gui>                    <!-- 窗口、工具栏、视图布局 -->
  <euclidianView>...</euclidianView> <!-- 2D 坐标系、背景色 -->
  <euclidianView3D>...</euclidianView3D> <!-- 3D 时 -->
  <algebraView>...</algebraView>
  <kernel>...</kernel>              <!-- 小数位、角度单位 degree/radian -->
  <scripting blocked="false" disabled="false"/>
  <construction title="..." author="..." date="...">
    <!-- 几何对象：command + element -->
    <command name="Circle">...</command>
    <element type="conic" label="c">...</element>
    <!-- 脚本 -->
    <ggbscript val="SetValue[n, n+1]"/>
    <javascript val="ggbApplet.getValue('n');"/>
  </construction>
</geogebra>
```

### 3.1 根节点常见属性

| 属性 | 含义 |
|------|------|
| `format="5.0"` | 文件格式主版本 |
| `version="5.0.803.0"` | 创建/保存时的 GeoGebra 版本 |
| `app="classic"` | 应用类型：classic / graphing / geometry 等 |
| `platform="d"` | 平台：d=桌面, w=网页 等 |

### 3.2 构造里常见 XML 模式

**自由点（正确写法）**

```xml
<expression label="P" exp="(0, 0)" type="point" />
<element type="point" label="P">...</element>
```

**滑块**

```xml
<element type="numeric" label="l">
  <value val="0"/>
  <slider min="0" max="5.2" .../>
  <animation step="0.01" speed="2" type="1" playing="true"/>
</element>
```

**GGBScript（GeoGebra 内置脚本）**

```xml
<ggbscript val="SetValue[counter, counter + 1]"/>
<ggbscript onUpdate="SetColor[P, &quot;red&quot;]"/>
```

**JavaScript（对象脚本）**

```xml
<javascript val="var v = ggbApplet.getValue(&apos;k&apos;); alert(v);"/>
```

---

## 4. `.ggb` 从哪里来

### 4.1 GeoGebra 官网材料（有直接下载）

材料 ID 在 URL 末尾，例如 `ty3JP9wa`：

```
https://www.geogebra.org/classic/ty3JP9wa
https://www.geogebra.org/m/ty3JP9wa
```

下载地址：

```
https://www.geogebra.org/material/download/format/file/id/{材料ID}
```

示例：

```bash
curl -o animation12.ggb "https://www.geogebra.org/material/download/format/file/id/ty3JP9wa"
```

### 4.2 自建 HTML 页面（Base64 内嵌）

部分站点（如 Daniel Mentrard 的页面）把整份 `.ggb` 编成 Base64 放在 HTML 里：

```javascript
var parameters = {
  "ggbBase64": "UEsDBBQACAgIACSBIVo...",
  ...
};
```

提取方式：

```python
import base64, re
from urllib.request import urlopen

html = urlopen("http://example.com/page.html").read().decode("utf-8")
b64 = re.search(r'"ggbBase64":"([^"]+)"', html).group(1)
open("out.ggb", "wb").write(base64.b64decode(b64))
```

解码后的二进制即为标准 `.ggb`（ZIP）。

### 4.3 本地创建

- GeoGebra Classic：**文件 → 保存** / **另存为** → `*.ggb`
- 本仓库多个 `build_*.py` 脚本：下载模板 → 改 `geogebra.xml` → 重新打包 ZIP

---

## 5. 解压方法（详细）

### 5.1 方法一：改扩展名为 `.zip`（最直观）

1. 复制 `单位圆展开.ggb` → `单位圆展开.zip`
2. 双击或右键 **解压到…**
3. 得到文件夹，内含 `geogebra.xml` 等

适用：Windows 资源管理器、7-Zip、WinRAR。

### 5.2 方法二：7-Zip 直接打开（不改名）

1. 右键 `.ggb` → **7-Zip → 打开压缩包**
2. 多数情况下可直接浏览；若失败，改用方法一

### 5.3 方法三：PowerShell

```powershell
# 若 Expand-Archive 不认 .ggb，先复制为 .zip
Copy-Item "单位圆展开.ggb" "单位圆展开.zip"
Expand-Archive -Path "单位圆展开.zip" -DestinationPath "单位圆展开_extracted" -Force
```

### 5.4 方法四：Python（推荐，跨平台）

**解压整个包**

```python
import zipfile
from pathlib import Path

ggb = Path("单位圆展开.ggb")
out = Path("单位圆展开_extracted")
out.mkdir(exist_ok=True)

with zipfile.ZipFile(ggb, "r") as z:
    z.extractall(out)
    print("files:", z.namelist())
```

**只读取 XML，不写磁盘**

```python
import zipfile

with zipfile.ZipFile("单位圆展开.ggb", "r") as z:
    xml = z.read("geogebra.xml").decode("utf-8")
    print(xml[:500])
```

**列出包内文件**

```python
import zipfile

with zipfile.ZipFile("单位圆展开.ggb", "r") as z:
    for info in z.infolist():
        print(f"{info.filename:40} {info.file_size:8} bytes")
```

### 5.5 方法五：命令行 `unzip`（Git Bash / WSL / Linux）

```bash
unzip -l 单位圆展开.ggb
unzip 单位圆展开.ggb -d 单位圆展开_extracted
```

---

## 6. 修改后如何重新打包为 `.ggb`

### 6.1 Python 打包

```python
import io
import zipfile
from pathlib import Path

files = {
    "geogebra.xml": Path("geogebra.xml").read_bytes(),
    "geogebra_javascript.js": Path("geogebra_javascript.js").read_bytes(),
    "geogebra_defaults2d.xml": Path("geogebra_defaults2d.xml").read_bytes(),
    "geogebra_defaults3d.xml": Path("geogebra_defaults3d.xml").read_bytes(),
}

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        z.writestr(name, data)

Path("modified.ggb").write_bytes(buf.getvalue())
```

### 6.2 7-Zip 打包

1. 选中解压出的所有文件（保持在 zip 根目录，不要多套一层文件夹）
2. 右键 → 7-Zip → 添加到压缩包
3. 格式选 **zip**
4. 将生成的 `.zip` 改名为 `.ggb`

### 6.3 注意事项

- 压缩格式须为 **ZIP**（GeoGebra 不使用 RAR/7z 作为主格式）
- `geogebra.xml` 必须在 zip **根目录**，不要嵌套在子文件夹里
- 修改 XML 时注意转义：`&lt;` `<`，`&apos;` `'`，`&quot;` `"`
- 嵌入图片时保持 XML 里 `<file name="..."/>` 路径与 zip 内路径一致

---

## 7. 如何阅读解压后的内容

### 7.1 用文本编辑器

直接用 VS Code / Notepad++ 打开 `geogebra.xml`。

### 7.2 用 GeoGebra Classic

1. 打开 `.ggb`
2. **视图 → 代数区 / 作图记录**
3. 右键对象 → **属性**，可看定义与脚本

### 7.3 用本仓库脚本

| 脚本 | 作用 |
|------|------|
| `build_unroll_circle_ggb.py` | 从 HTML Base64 提取并生成 ggb |
| `build_animation12_ggb.py` | 从官网 ID 下载并定制 |
| `build_scripting_demo_ggb.py` | 从零定制脚本演示 |

### 7.4 在 XML 中快速搜索

| 搜索关键词 | 找什么 |
|------------|--------|
| `ggbscript` | GGBScript 脚本 |
| `javascript` | 对象级 JavaScript |
| `playing="true"` | 自动播放的滑块/动画 |
| `slider` | 滑块定义 |
| `Translate` / `Rotate` | 几何变换 |
| `condition showObject` | 条件显示 |
| `pi` / `°` | 与 π、角度单位相关 |

---

## 8. 与网页播放的关系

```
┌─────────────────────────────────────────────────────────┐
│  用户看到的网页 / GeoGebra Classic                        │
│  （播放器，不显示 XML）                                   │
└───────────────────────────┬─────────────────────────────┘
                            │
            ┌───────────────┴───────────────┐
            ▼                               ▼
    官网：下载 .ggb                  HTML：ggbBase64 解码
            │                               │
            └───────────────┬───────────────┘
                            ▼
                    ZIP 解压（.ggb）
                            ▼
                    geogebra.xml + 资源
```

网页链接**不能**直接当源码看；必须先得到 `.ggb` 再解压。

---

## 9. 常见问题

### Q1：`.ggb` 和 `.ggb.zip` 有区别吗？

没有本质区别。`.ggb` 就是 ZIP；有些系统下载时会显示为 `.ggb.zip`。

### Q2：解压后改 XML，GeoGebra 打不开怎么办？

常见原因：

- XML 语法错误（标签未闭合、非法字符未转义）
- 几何定义错误（如误用 `Point((0,0))` 创建自由点）
- 缺少引用的资源文件（图片路径不存在）

用 GeoGebra 打开时查看报错提示中的对象名或命令。

### Q3：`geogebra_javascript.js` 是必需的吗？

不是。许多作品只有空的 `function ggbOnInit() {}`，或文件存在但几乎无内容。

### Q4：能否用 Excel / Word 打开？

不能。请用 ZIP 工具或 Python `zipfile`。

### Q5：Base64 和 ZIP 是什么关系？

HTML 里的 `ggbBase64` 是 **整个 ZIP 字节的 Base64 编码**。解码后得到的就是 `.ggb` 文件内容。

---

## 10. 一键解压脚本（可保存为 `extract_ggb.py`）

```python
"""Extract any .ggb file to a folder and print geogebra.xml summary."""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path


def extract(ggb_path: Path) -> Path:
    out = ggb_path.with_suffix("")  # foo.ggb -> foo/
    out.mkdir(exist_ok=True)
    with zipfile.ZipFile(ggb_path, "r") as z:
        z.extractall(out)
        names = z.namelist()
    print(f"Extracted: {ggb_path} -> {out}")
    print("Files:", names)
    xml_path = out / "geogebra.xml"
    if xml_path.exists():
        xml = xml_path.read_text(encoding="utf-8")
        title = re.search(r'<construction title="([^"]*)"', xml)
        print("XML size:", len(xml), "chars")
        if title:
            print("Title:", title.group(1))
        print("ggbscript:", xml.count("ggbscript"))
        print("javascript tags:", xml.count("<javascript"))
    return out


if __name__ == "__main__":
    for arg in sys.argv[1:] or ["单位圆展开.ggb"]:
        extract(Path(arg))
```

用法：

```bash
python extract_ggb.py 单位圆展开.ggb
python extract_ggb.py 圆周角定理动画.ggb
```

---

## 11. 相关文档（本仓库）

| 文件 | 内容 |
|------|------|
| `Unroll1MD_分析过程.md` | 单位圆展开：HTML Base64 提取与动画原理 |
| `Animation12_ty3JP9wa_分析过程.md` | 官网材料 ID 下载与滑块动画 |
| `build_unroll_circle_ggb.py` | 自动下载/打包单位圆展开 ggb |
| `_unroll_pi.xml` | 已解压的 `geogebra.xml` 示例（可对照阅读） |

---

## 12. 参考链接

- [GeoGebra Scripting 手册](https://geogebra.github.io/docs/manual/en/Scripting/)
- [GeoGebra Apps API](https://geogebra.github.io/docs/reference/en/GeoGebra_Apps_API/)
- [官网材料下载示例](https://www.geogebra.org/material/download/format/file/id/ty3JP9wa)
