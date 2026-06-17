"""Create a fixed-pulley inclined-plane force demo .ggb from a verified GeoGebra template."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).with_name("定滑轮受力演示.ggb")
TEMPLATE_URL = (
    "https://www.geogebra.org/material/download/format/file/id/zp3n6ejf"
)

FORMULA_BLOCK = """
<expression label="formulaTitle" exp="&quot;受力与运动公式&quot;" />
<element type="text" label="formulaTitle">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="0" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.5" size="6" style="1"/>
\t<absoluteScreenLocation x="880" y="230"/>
</element>
<expression label="formula1" exp="&quot;m₁（悬挂）：m₁g - T = m₁a&quot;" />
<element type="text" label="formula1">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="258"/>
</element>
<expression label="formula2" exp="&quot;m₂（斜面）：T - m₂g sinα - f = m₂a&quot;" />
<element type="text" label="formula2">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="280"/>
</element>
<expression label="formula3" exp="&quot;动摩擦力：f = μ m₂g cosα&quot;" />
<element type="text" label="formula3">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="302"/>
</element>
<expression label="formula4" exp="&quot;加速度：&quot;" />
<element type="text" label="formula4">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="328"/>
</element>
<expression label="formula5" exp="&quot;a = [m₁g - m₂g sinα ± f] / (m₁ + m₂)&quot;" />
<element type="text" label="formula5">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="350"/>
</element>
<expression label="formula6" exp="&quot;若 |m₁g - m₂g sinα| &lt; f，则 a = 0&quot;" />
<element type="text" label="formula6">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="372"/>
</element>
<expression label="formula7" exp="&quot;绳张力：T = m₁(g - a)&quot;" />
<element type="text" label="formula7">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="398"/>
</element>
<expression label="formula8" exp="&quot;速度：v = a t&quot;" />
<element type="text" label="formula8">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="420"/>
</element>
<expression label="formulaValTitle" exp="&quot;【当前计算结果】&quot;" />
<element type="text" label="formulaValTitle">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.25" size="5" style="1"/>
\t<absoluteScreenLocation x="880" y="452"/>
</element>
<expression label="formulaVal1" exp="&quot;a = &quot; + a + &quot; m/s²&quot;" />
<element type="text" label="formulaVal1">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="476"/>
</element>
<expression label="formulaVal2" exp="&quot;T = &quot; + tension + &quot; N&quot;" />
<element type="text" label="formulaVal2">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="498"/>
</element>
<expression label="formulaVal3" exp="&quot;v = &quot; + v + &quot; m/s&quot;" />
<element type="text" label="formulaVal3">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="520"/>
</element>
<expression label="formulaVal4" exp="&quot;f_k = &quot; + fk + &quot; N&quot;" />
<element type="text" label="formulaVal4">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.15" size="5" style="0"/>
\t<absoluteScreenLocation x="880" y="542"/>
</element>
"""


def download_template_bytes() -> bytes:
    return urlopen(TEMPLATE_URL, timeout=30).read()


def customize_xml(xml: str) -> str:
    xml = re.sub(
        r'<construction title="[^"]*"',
        '<construction title="定滑轮受力演示"',
        xml,
        count=1,
    )

    replacements = {
        # Rope segments j/m are hidden when b_1=true in the template; always show rope
        '<element type="segment" label="m">\n\t<show object="true" label="false" ev="4"/>\n\t<condition showObject="b_1 ≟ false"/>':
        '<element type="segment" label="m">\n\t<show object="true" label="false" ev="4"/>',
        '<element type="segment" label="j">\n\t<show object="false" label="false"/>\n\t<condition showObject="b_1 ≟ false"/>':
        '<element type="segment" label="j">\n\t<show object="true" label="false"/>\n\t<objColor r="30" g="30" b="30" alpha="0"/>',
        '<element type="segment" label="m">\n\t<show object="true" label="false" ev="4"/>':
        '<element type="segment" label="m">\n\t<show object="true" label="false" ev="4"/>\n\t<objColor r="30" g="30" b="30" alpha="0"/>',
        # Make rope easier to see
        '<element type="segment" label="n">\n\t<show object="true" label="false" ev="4"/>\n\t<objColor r="0" g="0" b="0" alpha="0"/>':
        '<element type="segment" label="n">\n\t<show object="true" label="false" ev="4"/>\n\t<objColor r="30" g="30" b="30" alpha="0"/>',
        '<element type="segment" label="p">\n\t<show object="true" label="false"/>\n\t<objColor r="0" g="0" b="0" alpha="0"/>':
        '<element type="segment" label="p">\n\t<show object="true" label="false"/>\n\t<objColor r="30" g="30" b="30" alpha="0"/>',
        '<element type="segment" label="q">\n\t<show object="true" label="false"/>\n\t<objColor r="0" g="0" b="0" alpha="0"/>':
        '<element type="segment" label="q">\n\t<show object="true" label="false"/>\n\t<objColor r="30" g="30" b="30" alpha="0"/>',
        # Keep FBD checkbox state when running (rope no longer depends on b_1)
        '<ggbscript val="b_1=false&#xa;StartAnimation[t,true]&#xa;"/>':
        '<ggbscript val="StartAnimation[t,true]"/>',
        # Slider captions
        '<element type="numeric" label="m_2">\n\t<value val="10"/>':
        '<element type="numeric" label="m_2">\n\t<value val="10"/>',
        '<animation step="0.1" speed="1" type="0" playing="false"/>\n\t<ggbscript onUpdate="t=0"/>\n</element>\n<expression label="fk"':
        '<animation step="0.1" speed="1" type="0" playing="false"/>\n\t<caption val="m₂ 质量 (kg)"/>\n\t<ggbscript onUpdate="t=0"/>\n</element>\n<expression label="fk"',
        '<element type="numeric" label="m_1">\n\t<value val="7.5"/>':
        '<element type="numeric" label="m_1">\n\t<value val="7.5"/>',
        '<animation step="0.1" speed="1" type="0" playing="false"/>\n\t<ggbscript onUpdate="t=0"/>\n</element>\n<element type="numeric" label="m_2">':
        '<animation step="0.1" speed="1" type="0" playing="false"/>\n\t<caption val="m₁ 质量 (kg)"/>\n\t<ggbscript onUpdate="t=0"/>\n</element>\n<element type="numeric" label="m_2">',
        '<animation step="0.01" speed="1" type="0" playing="false"/>\n\t<ggbscript onUpdate="StartAnimation[t,false]&#xa;t=0"/>':
        '<animation step="0.01" speed="1" type="0" playing="false"/>\n\t<caption val="摩擦系数 μ"/>\n\t<ggbscript onUpdate="StartAnimation[t,false]&#xa;t=0"/>',
        # Buttons and checkboxes
        '<caption val="Run"/>': '<caption val="运行"/>',
        '<caption val="Pause"/>': '<caption val="暂停"/>',
        '<caption val="Reset"/>': '<caption val="重置"/>',
        '<caption val="Show Numerical Values"/>': '<caption val="显示数值"/>',
        '<caption val="Show Free Body Digrams"/>': '<caption val="显示受力分析图"/>',
        # Dynamic readouts
        'exp="&quot;Acceleration = &quot; + a + &quot; m/s²&quot;"':
        'exp="&quot;加速度 a = &quot; + a + &quot; m/s²&quot;"',
        'exp="&quot;Tension in String = &quot; + tension + &quot; N&quot;"':
        'exp="&quot;绳张力 T = &quot; + tension + &quot; N&quot;"',
        'exp="&quot;Velocity = &quot; + v + &quot; m/s&quot;"':
        'exp="&quot;速度 v = &quot; + v + &quot; m/s&quot;"',
        'exp="&quot;Time = &quot; + t + &quot; s &quot;"':
        'exp="&quot;时间 t = &quot; + t + &quot; s&quot;"',
        'exp="&quot;Δh = &quot; + dh + &quot; m&quot;"':
        'exp="&quot;高度变化 Δh = &quot; + dh + &quot; m&quot;"',
        'exp="&quot;Mass of m_1 = &quot; + m_1 + &quot; kg&quot;"':
        'exp="&quot;m₁ 质量 = &quot; + m_1 + &quot; kg&quot;"',
        'exp="&quot;Mass of m_2 = &quot; + m_2 + &quot; kg&quot;"':
        'exp="&quot;m₂ 质量 = &quot; + m_2 + &quot; kg&quot;"',
        'exp="&quot;Force of Kinetic Friction = &quot; + fk + &quot; N&quot;"':
        'exp="&quot;动摩擦力 f_k = &quot; + fk + &quot; N&quot;"',
        'exp="&quot;Force of Static Friction = &quot; + fs + &quot; N&quot;"':
        'exp="&quot;静摩擦力 f_s = &quot; + fs + &quot; N&quot;"',
        'exp="&quot;Coefficient of Friction &#xa;between m_2 and Surface&quot;"':
        'exp="&quot;m₂ 与斜面摩擦系数 μ&quot;"',
        # Vector labels (optional clarity)
        '<caption val="m_1g"/>': '<caption val="m₁g"/>',
        '<caption val="m_2g"/>': '<caption val="m₂g"/>',
        '<caption val="n"/>': '<caption val="N"/>',
    }
    for old, new in replacements.items():
        xml = xml.replace(old, new)

    # Thicker rope lines (j,m,n,p,q)
    for label in ("j", "m", "n", "p", "q"):
        xml = re.sub(
            rf'(<element type="segment" label="{label}"[\s\S]*?<lineStyle thickness=")2(")',
            r"\g<1>5\2",
            xml,
            count=1,
        )

    # Undo any prior broken animation script rewrites
    xml = xml.replace("StartAnimation[t, true]", "StartAnimation[t,true]")
    xml = xml.replace("StartAnimation[t, false]", "StartAnimation[t,false]")

    if 'label="formulaTitle"' not in xml:
        xml = xml.replace("</construction>", FORMULA_BLOCK + "</construction>")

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
