"""Create a 1D elastic/inelastic collision demo .ggb from a verified GeoGebra template."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).with_name("一维碰撞演示.ggb")
TEMPLATE_URL = (
    "https://www.geogebra.org/material/download/format/file/id/XQeFtDnX"
)

# Formula panel: static definitions + live values from template variables
# ma/voa = red, mb/vob = blue, ivf = v_cm, evfa/evfb = elastic finals, vfa/vfb = actual finals
FORMULA_BLOCK = """
<expression label="formulaTitle" exp="&quot;速度计算公式&quot;" />
<element type="text" label="formulaTitle">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="0" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.6" size="6" style="1"/>
\t<absoluteScreenLocation x="980" y="210"/>
</element>
<expression label="formula1" exp="&quot;动量守恒：m₁u₁ + m₂u₂ = m₁v₁&apos; + m₂v₂&apos;&quot;" />
<element type="text" label="formula1">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="240"/>
</element>
<expression label="formula2" exp="&quot;恢复系数：e = (v₂&apos; - v₁&apos;) / (u₁ - u₂)&quot;" />
<element type="text" label="formula2">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="262"/>
</element>
<expression label="formula3" exp="&quot;质心速度：v_cm = (m₁u₁ + m₂u₂) / (m₁ + m₂)&quot;" />
<element type="text" label="formula3">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="290"/>
</element>
<expression label="formula4" exp="&quot;完全弹性末速度：&quot;" />
<element type="text" label="formula4">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="318"/>
</element>
<expression label="formula5" exp="&quot;v₁e = [2m₂u₂ + (m₁ - m₂)u₁] / (m₁ + m₂)&quot;" />
<element type="text" label="formula5">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="340"/>
</element>
<expression label="formula6" exp="&quot;v₂e = [2m₁u₁ + (m₂ - m₁)u₂] / (m₁ + m₂)&quot;" />
<element type="text" label="formula6">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="362"/>
</element>
<expression label="formula7" exp="&quot;一般碰撞（含 e）：&quot;" />
<element type="text" label="formula7">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="390"/>
</element>
<expression label="formula8" exp="&quot;v₁&apos; = v_cm - e (v_cm - v₁e)&quot;" />
<element type="text" label="formula8">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="412"/>
</element>
<expression label="formula9" exp="&quot;v₂&apos; = v_cm + e (v₂e - v_cm)&quot;" />
<element type="text" label="formula9">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="434"/>
</element>
<expression label="formulaValTitle" exp="&quot;【当前计算结果】&quot;" />
<element type="text" label="formulaValTitle">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.3" size="5" style="1"/>
\t<absoluteScreenLocation x="980" y="468"/>
</element>
<expression label="formulaVal1" exp="&quot;v_cm = &quot; + ivf + &quot; m/s&quot;" />
<element type="text" label="formulaVal1">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="492"/>
</element>
<expression label="formulaVal2" exp="&quot;v₁e = &quot; + evfa + &quot; m/s，v₂e = &quot; + evfb + &quot; m/s&quot;" />
<element type="text" label="formulaVal2">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="514"/>
</element>
<expression label="formulaVal3" exp="&quot;v₁&apos; = &quot; + vfa + &quot; m/s，v₂&apos; = &quot; + vfb + &quot; m/s&quot;" />
<element type="text" label="formulaVal3">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="536"/>
</element>
<expression label="formulaVal4" exp="&quot;动量守恒检验：碰撞前 = &quot; + (ma * voa + mb * vob) + &quot;，碰撞后 = &quot; + (ma * vfa + mb * vfb) + &quot; kg·m/s&quot;" />
<element type="text" label="formulaVal4">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="102" b="0" alpha="0.0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="5" style="0"/>
\t<absoluteScreenLocation x="980" y="558"/>
</element>
"""


def download_template_bytes() -> bytes:
    return urlopen(TEMPLATE_URL, timeout=30).read()


def customize_xml(xml: str) -> str:
    xml = re.sub(
        r'<construction title="[^"]*"',
        '<construction title="一维碰撞演示"',
        xml,
        count=1,
    )

    replacements = {
        # Default parameters matching the reference demo
        '<element type="numeric" label="elasticity">\n\t<value val="1.0"/>':
        '<element type="numeric" label="elasticity">\n\t<value val="0.5"/>',
        '<element type="numeric" label="ma">\n\t<value val="2.4"/>':
        '<element type="numeric" label="ma">\n\t<value val="1.0"/>',
        '<element type="numeric" label="mb">\n\t<value val="2.8"/>':
        '<element type="numeric" label="mb">\n\t<value val="3.0"/>',
        '<element type="numeric" label="voa">\n\t<value val="4.5"/>':
        '<element type="numeric" label="voa">\n\t<value val="5.0"/>',
        '<element type="numeric" label="vob">\n\t<value val="-4.5"/>':
        '<element type="numeric" label="vob">\n\t<value val="-4.0"/>',
        # Do not auto-play on open
        '<animation step="0.1" speed="1" type="0" playing="true"/>':
        '<animation step="0.1" speed="1" type="0" playing="false"/>',
        # Slider captions (template has wrong captions on velocity sliders)
        '<element type="numeric" label="voa">':
        '<element type="numeric" label="voa">',
        '<caption val="Mass of red box (kg)"/>\n</element>\n<element type="numeric" label="vob">':
        '<caption val="红色物块初速度 (m/s)"/>\n</element>\n<element type="numeric" label="vob">',
        '<caption val="Mass of blue box (kg)"/>\n</element>\n<expression label="evfa"':
        '<caption val="蓝色物块初速度 (m/s)"/>\n</element>\n<expression label="evfa"',
        '<caption val="Mass of red box (kg)"/>\n</element>\n<element type="numeric" label="mb">':
        '<caption val="红色物块质量 (kg)"/>\n</element>\n<element type="numeric" label="mb">',
        '<animation step="0.1" speed="1" type="0" playing="false"/>\n</element>\n<element type="numeric" label="voa">':
        '<animation step="0.1" speed="1" type="0" playing="false"/>\n\t<caption val="蓝色物块质量 (kg)"/>\n</element>\n<element type="numeric" label="voa">',
        # Global sliders and buttons
        '<caption val="Animation Speed"/>': '<caption val="动画速度"/>',
        '<caption val="Elasticity"/>': '<caption val="弹性系数 e"/>',
        '<caption val="Run"/>': '<caption val="运行"/>',
        '<caption val="Pause"/>': '<caption val="暂停"/>',
        '<caption val="Reset"/>': '<caption val="重置"/>',
        # Speed / elasticity hints
        'exp="&quot;Slower&quot;"': 'exp="&quot;较慢&quot;"',
        'exp="&quot;Faster&quot;"': 'exp="&quot;较快&quot;"',
        'exp="&quot;Inelastic&quot;"': 'exp="&quot;非弹性&quot;"',
        'exp="&quot;Totally Inelastic&quot;"': 'exp="&quot;完全非弹性&quot;"',
        'exp="&quot;Perfectly Elastic&quot;"': 'exp="&quot;完全弹性&quot;"',
        # Dynamic labels
        'exp="&quot;Initial velocity of blue box =  &quot; + vob + &quot; m/s&quot;"':
        'exp="&quot;蓝色物块初速度 = &quot; + vob + &quot; m/s&quot;"',
        'exp="&quot;Mass of blue box =   &quot; + mb + &quot; kg&quot;"':
        'exp="&quot;蓝色物块质量 = &quot; + mb + &quot; kg&quot;"',
        'exp="&quot;Mass of red box =  &quot; + ma + &quot; kg&quot;"':
        'exp="&quot;红色物块质量 = &quot; + ma + &quot; kg&quot;"',
        'exp="&quot;Initial velocity of red box =  &quot; + voa + &quot; m/s&quot;"':
        'exp="&quot;红色物块初速度 = &quot; + voa + &quot; m/s&quot;"',
        'exp="&quot;Velocity of blue box =  &quot; + vblue + &quot; m/s&quot;"':
        'exp="&quot;蓝色物块速度 = &quot; + vblue + &quot; m/s&quot;"',
        'exp="&quot;Velocity of red box =  &quot; + vred + &quot; m/s&quot;"':
        'exp="&quot;红色物块速度 = &quot; + vred + &quot; m/s&quot;"',
        # Fix swapped box colors: poly1 = blue box (right), poly2 = red box (left)
        '<element type="polygon" label="poly1">\n\t<lineStyle thickness="2" type="0" typeHidden="1"/>\n\t<show object="true" label="false" ev="4"/>\n\t<objColor r="255" g="0" b="0" alpha="1.0"/>':
        '<element type="polygon" label="poly1">\n\t<lineStyle thickness="2" type="0" typeHidden="1"/>\n\t<show object="true" label="false" ev="4"/>\n\t<objColor r="0" g="0" b="255" alpha="1.0"/>',
        '<element type="polygon" label="poly2">\n\t<lineStyle thickness="2" type="0" typeHidden="1"/>\n\t<show object="true" label="false" ev="4"/>\n\t<objColor r="0" g="0" b="255" alpha="1.0"/>':
        '<element type="polygon" label="poly2">\n\t<lineStyle thickness="2" type="0" typeHidden="1"/>\n\t<show object="true" label="false" ev="4"/>\n\t<objColor r="255" g="0" b="0" alpha="1.0"/>',
        # Animate only the time slider t
        '<ggbscript val="StartAnimation[true]"/>': '<ggbscript val="StartAnimation[t, true]"/>',
        '<ggbscript val="StartAnimation[false]"/>': '<ggbscript val="StartAnimation[t, false]"/>',
        'ggbscript val="t=0&#13;&#10;StartAnimation[false]"':
        'ggbscript val="t=0&#13;&#10;StartAnimation[t, false]"',
        # Move control buttons to top-left (stacked vertically)
        '<labelOffset x="538" y="517"/>': '<labelOffset x="60" y="70"/>',
        '<labelOffset x="608" y="517"/>': '<labelOffset x="60" y="105"/>',
        '<labelOffset x="701" y="518"/>': '<labelOffset x="60" y="140"/>',
    }
    for old, new in replacements.items():
        xml = xml.replace(old, new)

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
