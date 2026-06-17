"""Extract and customize Daniel Mentrard's 'Unroll unit circle' GeoGebra applet.

Source page: http://dmentrard.free.fr/GEOGEBRA/Maths/Unroll1MD.html
The .ggb is embedded as ggbBase64 inside the HTML (not a separate .ggb URL).
"""

from __future__ import annotations

import base64
import io
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).with_name("单位圆展开.ggb")
SOURCE_URL = "http://dmentrard.free.fr/GEOGEBRA/Maths/Unroll1MD.html"

HINT_BLOCK = """
<expression label="hint_cn" exp="&quot;拖动红色滑块 Extend（0→1）展开单位圆&#10;m = 圆周分割数；A 可沿 x 轴移动&#10;原理：弧段与分点沿 u 方向平移 Extend·u&quot;"/>
<element type="text" label="hint_cn">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="80" g="0" b="0" alpha="0"/>
\t<layer val="9"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.0" size="5" style="0"/>
\t<absoluteScreenLocation x="12" y="56"/>
</element>
"""


def download_ggb_bytes() -> bytes:
    html = urlopen(SOURCE_URL, timeout=30).read().decode("utf-8", errors="replace")
    match = re.search(r'"ggbBase64":"([^"]+)"', html)
    if not match:
        raise RuntimeError("ggbBase64 not found in HTML — page structure may have changed")
    return base64.b64decode(match.group(1))


def customize_xml(xml: str) -> str:
    xml = re.sub(
        r'<construction title="[^"]*"',
        '<construction title="单位圆展开（Unroll unit circle）"',
        xml,
        count=1,
    )
    replacements = {
        'exp="&quot;Unroll&quot;"': 'exp="&quot;展开 Unroll&quot;"',
        'exp="&quot;Roll&quot;"': 'exp="&quot;卷起 Roll&quot;"',
        'exp="&quot;You can move the point A&quot;"':
        'exp="&quot;可拖动点 A 改变圆心位置&quot;"',
        '<labelMode val="2"/>\n\t<animation step="0.0001" speed="2" type="0" playing="false"/>\n</element>\n<command name="Min">':
        '<labelMode val="2"/>\n\t<caption val="展开进度 Extend"/>\n\t<animation step="0.0001" speed="2" type="0" playing="false"/>\n</element>\n<command name="Min">',
    }
    for old, new in replacements.items():
        xml = xml.replace(old, new)

    if 'label="hint_cn"' not in xml:
        xml = xml.replace("</construction>", HINT_BLOCK + "</construction>")

    return xml


def build_ggb(output_path: Path) -> None:
    raw = download_ggb_bytes()
    with zipfile.ZipFile(io.BytesIO(raw), "r") as source:
        files = {name: source.read(name) for name in source.namelist()}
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
        xml = archive.read("geogebra.xml").decode("utf-8")
        print("author:", "Daniel Mentrard" if "Daniel Mentrard" in xml else "?")
        print("Extend slider:", "label=\"Extend\"" in xml)
        print("Translate count:", xml.count("Translate"))


if __name__ == "__main__":
    main()
