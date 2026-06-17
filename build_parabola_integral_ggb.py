"""Create a parabola area integral demo .ggb from a verified GeoGebra template."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).with_name("抛物线面积积分.ggb")
TEMPLATE_URL = (
    "https://www.geogebra.org/material/download/format/file/id/pBYT7BRx"
)


def download_template_bytes() -> bytes:
    return urlopen(TEMPLATE_URL, timeout=30).read()


def customize_xml(xml: str) -> str:
    xml = re.sub(
        r'<construction title="[^"]*"',
        '<construction title="抛物线面积积分"',
        xml,
        count=1,
    )

    replacements = {
        'exp="f(x) = x^(2)"': 'exp="f(x) = x^2"',
        '<caption val="Uppersum"/>': '<caption val="上矩形和"/>',
        '<caption val="Lowersum"/>': '<caption val="下矩形和"/>',
        '<caption val="Area"/>': '<caption val="积分面积"/>',
        '<element type="boolean" label="c">\n\t<value val="false"/>':
        '<element type="boolean" label="c">\n\t<value val="true"/>',
        '<value val="1.0"/>\n\t<show object="true" label="true"/>\n\t<objColor r="255" g="0" b="0"':
        '<value val="0.0"/>\n\t<show object="true" label="true"/>\n\t<objColor r="255" g="0" b="0"',
        '<value val="2.0"/>\n\t<show object="true" label="true"/>\n\t<objColor r="102" g="0" b="204"':
        '<value val="2.0"/>\n\t<show object="true" label="true"/>\n\t<objColor r="102" g="0" b="204"',
        '<value val="1.0"/>\n\t<show object="true" label="true"/>\n\t<objColor r="0" g="153" b="0"':
        '<value val="10.0"/>\n\t<show object="true" label="true"/>\n\t<objColor r="0" g="153" b="0"',
    }
    for old, new in replacements.items():
        xml = xml.replace(old, new)

    if 'label="hint"' not in xml:
        hint_block = """
<command name="Text">
\t<input a0="&quot;抛物线 y = x²，拖动积分上下限，勾选查看黎曼和与定积分面积&quot;" a1="(0, 6)"/>
\t<output a0="hint"/>
</command>
<element type="text" label="hint">
\t<show object="true" label="false"/>
\t<objColor r="60" g="60" b="60" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<startPoint exp="(0, 6)"/>
</element>
"""
        xml = xml.replace("</construction>", hint_block + "</construction>")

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
