"""Replicate GeoGebra Animation 12 (inscribed angle theorem) from ty3JP9wa."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).with_name("圆周角定理动画.ggb")
SOURCE_ID = "ty3JP9wa"
TEMPLATE_URL = (
    f"https://www.geogebra.org/material/download/format/file/id/{SOURCE_ID}"
)

HINT_BLOCK = """
<expression label="hint" exp="&quot;动画原理：隐藏滑块 l 自动从 0→5.2 循环&#10;① 0&lt;l≤1：扇形 q 沿 E→圆心方向平移&#10;② 1&lt;l≤2：平移后的扇形绕 A 旋转 γ&#10;③ 2&lt;l≤3：再次平移&#10;④ 3&lt;l≤4：绕 A 旋转补角，与圆心角重合&quot;"/>
<element type="text" label="hint">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="80" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.0" size="5" style="0"/>
\t<absoluteScreenLocation x="12" y="72"/>
</element>
"""


def download_template_bytes() -> bytes:
    return urlopen(TEMPLATE_URL, timeout=30).read()


def customize_xml(xml: str) -> str:
    xml = re.sub(
        r'<construction title="[^"]*"',
        '<construction title="圆周角定理动画（Animation 12）"',
        xml,
        count=1,
    )
    replacements = {
        '<caption val="Slide Me!"/>': '<caption val="动画进度 l"/>',
        '<caption val="Radius Changer"/>': '<caption val="调节半径"/>',
        '<caption val="Intercepted Arc"/>': '<caption val="所对弧"/>',
        '<window width="300" height="300"': '<window width="720" height="520"',
        '<size  width="298" height="298"/>': '<size  width="680" height="480"/>',
        '<input show="false"': '<input show="true"',
        '<view id="2" visible="false"': '<view id="2" visible="true"',
    }
    for old, new in replacements.items():
        xml = xml.replace(old, new)

    if 'label="hint"' not in xml:
        xml = xml.replace("</construction>", HINT_BLOCK + "</construction>")

    return xml


def build_ggb(output_path: Path) -> None:
    raw = download_template_bytes()
    with zipfile.ZipFile(io.BytesIO(raw), "r") as template:
        files = {name: template.read(name) for name in template.namelist()}
        xml = files["geogebra.xml"].decode("utf-8")
        files["geogebra.xml"] = customize_xml(xml).encode("utf-8")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)

    output_path.write_bytes(buffer.getvalue())


def main() -> None:
    build_ggb(OUTPUT)
    print(f"Created: {OUTPUT}")
    print(f"Size: {OUTPUT.stat().st_size} bytes")
    with zipfile.ZipFile(OUTPUT, "r") as archive:
        print("Files:", archive.namelist())


if __name__ == "__main__":
    main()
