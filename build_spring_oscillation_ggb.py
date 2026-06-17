"""Create a horizontal spring-mass SHM demo .ggb from a verified GeoGebra template."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).with_name("弹簧简谐运动.ggb")
TEMPLATE_URL = (
    "https://www.geogebra.org/material/download/format/file/id/qMkzUMSh"
)

STEP_BUTTONS = """
<element type="button" label="button4">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelOffset x="760" y="535"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<ggbscript val="StartAnimation[t, false]&#10;SetValue[t, Max[0, t - 0.05]]"/>
\t<font serif="false" sizeM="2" size="12" style="0"/>
\t<caption val="◀ 后退"/>
</element>
<element type="button" label="button5">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelOffset x="835" y="535"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<ggbscript val="StartAnimation[t, false]&#10;SetValue[t, Min[per, t + 0.05]]"/>
\t<font serif="false" sizeM="2" size="12" style="0"/>
\t<caption val="前进 ▶"/>
</element>
"""


def download_template_bytes() -> bytes:
    return urlopen(TEMPLATE_URL, timeout=30).read()


def customize_xml(xml: str) -> str:
    xml = re.sub(
        r'<construction title="[^"]*"',
        '<construction title="弹簧简谐运动"',
        xml,
        count=1,
    )

    replacements = {
        '<startAnimation val="true"/>': '<startAnimation val="false"/>',
        '<value val="0.15"/>': '<value val="0.0"/>',
        '<ggbscript val="StartAnimation[]"/>': '<ggbscript val="StartAnimation[t, true]"/>',
        '<ggbscript val="StartAnimation[false]"/>': '<ggbscript val="StartAnimation[t, false]"/>',
        'SetValue[t,0]&#10;StartAnimation[false]':
        'SetValue[t,0]&#10;StartAnimation[t, false]',
        '<caption val="Show Energy Pie Graph"/>': '<caption val="显示能量饼图"/>',
        '<caption val="Show Energy Graph"/>': '<caption val="显示能量图"/>',
        '<caption val="Time Graphs"/>': '<caption val="显示时间图"/>',
        '<caption val="Show Numerical Values"/>': '<caption val="显示数值"/>',
        '<caption val="Start"/>': '<caption val="运行"/>',
        '<caption val="Stop"/>': '<caption val="暂停"/>',
        '<caption val="Reset"/>': '<caption val="重置"/>',
        '<caption val="Spring Constant (N/m)"/>': '<caption val="弹簧劲度系数 k (N/m)"/>',
        '<caption val="Mass of Block"/>': '<caption val="物块质量 m (kg)"/>',
        '<caption val="Initial Spring Strectch"/>': '<caption val="初始伸长量 A (m)"/>',
        '<caption val="Faster"/>': '<caption val="较快"/>',
        '<caption val="Slower"/>': '<caption val="较慢"/>',
        '<caption val="Animation Speed"/>': '<caption val="动画速度"/>',
        '<caption val="x_m_a_x"/>': '<caption val="x_max"/>',
        '<caption val="-x_m_a_x"/>': '<caption val="-x_max"/>',
        '<caption val="x =0"/>': '<caption val="x = 0"/>',
        'exp="&quot;Oscillation Number:  &quot; + (cycle + 1) + &quot;&quot;"':
        'exp="&quot;振动次数：&quot; + (cycle + 1)"',
        'exp="&quot;Period =  &quot; + per + &quot; s&quot;"':
        'exp="&quot;周期 T = &quot; + per + &quot; s&quot;"',
        'exp="&quot;Position =  &quot; + posx + &quot;m&quot;"':
        'exp="&quot;位置 x = &quot; + posx + &quot; m&quot;"',
        'exp="&quot;Velocity =  &quot; + velx + &quot; m/s&quot;"':
        'exp="&quot;速度 v = &quot; + velx + &quot; m/s&quot;"',
        'exp="&quot;Acceleration = &quot; + accx + &quot;m/s²&quot;"':
        'exp="&quot;加速度 a = &quot; + accx + &quot; m/s²&quot;"',
        'exp="&quot;Kinetic Energy =  &quot; + kex + &quot; Joules&quot;"':
        'exp="&quot;动能 KE = &quot; + kex + &quot; J&quot;"',
        'exp="&quot;Spring Potential Energy =  &quot; + pex + &quot; Joules&quot;"':
        'exp="&quot;弹性势能 PE = &quot; + pex + &quot; J&quot;"',
        'exp="&quot;Position&quot;"': 'exp="&quot;位置&quot;"',
        'exp="&quot;Energy&quot;"': 'exp="&quot;能量&quot;"',
        'exp="&quot;Time&quot;"': 'exp="&quot;时间&quot;"',
    }
    for old, new in replacements.items():
        xml = xml.replace(old, new)

    # onUpdate scripts on sliders also use StartAnimation[false]
    xml = xml.replace("StartAnimation[false]", "StartAnimation[t, false]")

    if 'label="button4"' not in xml:
        xml = xml.replace(
            '<element type="button" label="button3">',
            STEP_BUTTONS + '<element type="button" label="button3">',
        )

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
