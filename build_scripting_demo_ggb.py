"""Build a GeoGebra demo showcasing GGBScript and JavaScript scripting."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path(__file__).with_name("脚本演示.ggb")
# Minimal classic template with scripting enabled
TEMPLATE_URL = (
    "https://www.geogebra.org/material/download/format/file/id/w29FHQkR"
)

GLOBAL_JAVASCRIPT = """\
function ggbOnInit(name, api) {
    api.setValue("jsReady", 1);
}

function jsReadCounter() {
    var c = ggbApplet.getValue("counter");
    alert("JavaScript 全局函数读取 counter = " + c);
}
"""

CONSTRUCTION = """
<expression label="listColors" exp="{&quot;red&quot;, &quot;orange&quot;, &quot;yellow&quot;, &quot;green&quot;, &quot;blue&quot;}"/>
<element type="list" label="listColors">
\t<show object="false" label="false"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<symbolic val="true" />
</element>
<expression label="P" exp="(0, 0)" type="point" />
<element type="point" label="P">
\t<show object="true" label="true"/>
\t<objColor r="255" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<coords x="0" y="0" z="1"/>
\t<pointSize val="7"/>
\t<pointStyle val="0"/>
</element>
<element type="numeric" label="k">
\t<value val="1"/>
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0.1"/>
\t<layer val="0"/>
\t<labelMode val="2"/>
\t<caption val="颜色索引 k"/>
\t<slider min="1" max="5" absoluteScreenLocation="true" width="180" x="24" y="118" fixed="true" horizontal="true" showAlgebra="true"/>
\t<lineStyle thickness="10" type="0" typeHidden="1"/>
\t<animation step="1" speed="1" type="0" playing="false"/>
\t<ggbscript onUpdate="SetColor[P, Element[listColors, k]]"/>
</element>
<element type="numeric" label="counter">
\t<value val="0"/>
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="1"/>
\t<caption val="计数器"/>
</element>
<element type="numeric" label="updateCount">
\t<value val="0"/>
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="1"/>
\t<caption val="OnUpdate 次数"/>
</element>
<element type="numeric" label="changeCount">
\t<value val="0"/>
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="1"/>
\t<caption val="OnChange 次数"/>
</element>
<element type="numeric" label="jsReady">
\t<value val="0"/>
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="1"/>
\t<caption val="全局 JS 就绪"/>
</element>
<element type="textfield" label="inputBox">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<bgColor r="255" g="255" b="255" alpha="255"/>
\t<layer val="0"/>
\t<labelOffset x="24" y="300"/>
\t<labelMode val="3"/>
\t<fixed val="true"/>
\t<auxiliary val="true"/>
\t<ggbscript onUpdate="SetValue[updateCount, updateCount + 1]"/>
\t<ggbscript onChange="SetValue[changeCount, changeCount + 1]"/>
\t<caption val="输入框（测试 OnChange / OnUpdate）"/>
\t<symbolic val="true" />
</element>
<element type="button" label="btnGgbInc">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<bgColor r="173" g="216" b="230" alpha="255"/>
\t<layer val="0"/>
\t<labelOffset x="24" y="168"/>
\t<labelMode val="3"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<ggbscript val="SetValue[counter, If[counter &lt; 9, counter + 1, 0]]"/>
\t<font serif="false" sizeM="2" size="14" style="0"/>
\t<caption val="GGB：计数 +1"/>
</element>
<element type="button" label="btnGgbMove">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<bgColor r="173" g="216" b="230" alpha="255"/>
\t<layer val="0"/>
\t<labelOffset x="24" y="208"/>
\t<labelMode val="3"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<ggbscript val="SetCoords[P, x(P) + 0.5, y(P)]"/>
\t<font serif="false" sizeM="2" size="14" style="0"/>
\t<caption val="GGB：右移点 P"/>
</element>
<element type="button" label="btnGgbReset">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<bgColor r="173" g="216" b="230" alpha="255"/>
\t<layer val="0"/>
\t<labelOffset x="24" y="248"/>
\t<labelMode val="3"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<ggbscript val="SetCoords[P, 0, 0]&#10;SetValue[k, 1]&#10;SetValue[counter, 0]&#10;SetColor[P, &quot;red&quot;]"/>
\t<font serif="false" sizeM="2" size="14" style="0"/>
\t<caption val="GGB：重置"/>
</element>
<element type="button" label="btnJsValue">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<bgColor r="255" g="228" b="196" alpha="255"/>
\t<layer val="0"/>
\t<labelOffset x="24" y="368"/>
\t<labelMode val="3"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<javascript val="var v = ggbApplet.getValue(&apos;k&apos;); alert(&quot;JavaScript getValue：k = &quot; + v);"/>
\t<font serif="false" sizeM="2" size="14" style="0"/>
\t<caption val="JS：读取 k"/>
</element>
<element type="button" label="btnJsString">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<bgColor r="255" g="228" b="196" alpha="255"/>
\t<layer val="0"/>
\t<labelOffset x="24" y="408"/>
\t<labelMode val="3"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<javascript val="var s = ggbApplet.getValueString(&apos;textTitle&apos;); alert(&quot;JavaScript getValueString：\\n&quot; + s);"/>
\t<font serif="false" sizeM="2" size="14" style="0"/>
\t<caption val="JS：读取标题文本"/>
</element>
<element type="button" label="btnJsEval">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<bgColor r="255" g="228" b="196" alpha="255"/>
\t<layer val="0"/>
\t<labelOffset x="24" y="448"/>
\t<labelMode val="3"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<javascript val="ggbApplet.evalCommand(&apos;SetCoords[P, random()*4 - 2, random()*2 - 1]&apos;); alert(&quot;JavaScript evalCommand：已随机移动点 P&quot;);"/>
\t<font serif="false" sizeM="2" size="14" style="0"/>
\t<caption val="JS：随机移动 P"/>
</element>
<element type="button" label="btnJsGlobal">
\t<show object="true" label="true"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<bgColor r="255" g="228" b="196" alpha="255"/>
\t<layer val="0"/>
\t<labelOffset x="24" y="488"/>
\t<labelMode val="3"/>
\t<fixed val="true"/>
\t<isShape val="false"/>
\t<auxiliary val="true"/>
\t<javascript val="jsReadCounter();"/>
\t<font serif="false" sizeM="2" size="14" style="0"/>
\t<caption val="JS：调用全局函数"/>
</element>
<expression label="textTitle" exp="&quot;GGBScript 与 JavaScript 脚本演示&quot;"/>
<element type="text" label="textTitle">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="0" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.6" size="10" style="1"/>
\t<absoluteScreenLocation x="16" y="16"/>
</element>
<expression label="textGgbHelp" exp="&quot;【GGBScript】GeoGebra 内置脚本&#10;• 滑块 k 的 OnUpdate：按索引改点 P 颜色&#10;• 按钮 OnClick：SetValue / SetCoords / SetColor&#10;• 输入框 OnChange / OnUpdate 计数&quot;"/>
<element type="text" label="textGgbHelp">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="0" g="51" b="102" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.1" size="6" style="0"/>
\t<absoluteScreenLocation x="16" y="48"/>
</element>
<expression label="textJsHelp" exp="&quot;【JavaScript】通过 ggbApplet API&#10;• getValue / getValueString 读取对象&#10;• evalCommand 执行 GeoGebra 命令&#10;• 全局 JS（ggbOnInit）定义可复用函数&quot;"/>
<element type="text" label="textJsHelp">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="102" g="51" b="0" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.1" size="6" style="0"/>
\t<absoluteScreenLocation x="16" y="340"/>
</element>
<expression label="statusText" exp="&quot;状态：counter = &quot; + counter + &quot;，k = &quot; + k + &quot;，P = (&quot; + x(P) + &quot;, &quot; + y(P) + &quot;)&quot;"/>
<element type="text" label="statusText">
\t<show object="true" label="false" ev="40"/>
\t<objColor r="40" g="40" b="40" alpha="0"/>
\t<layer val="0"/>
\t<labelMode val="0"/>
\t<fixed val="true"/>
\t<font serif="false" sizeM="1.2" size="6" style="0"/>
\t<absoluteScreenLocation x="260" y="16"/>
</element>
"""


def download_template_bytes() -> bytes:
    return urlopen(TEMPLATE_URL, timeout=30).read()


def customize_xml(xml: str) -> str:
    xml = re.sub(
        r"<construction[^>]*>.*?</construction>",
        '<construction title="GGBScript 与 JavaScript 脚本演示" author="" date="">'
        f"{CONSTRUCTION}\n</construction>",
        xml,
        flags=re.S,
        count=1,
    )
    xml = xml.replace(
        '<evSettings axes="false" grid="false"',
        '<evSettings axes="true" grid="true"',
    )
    xml = xml.replace('<axis id="0" show="false"', '<axis id="0" show="true"')
    xml = xml.replace('<axis id="1" show="false"', '<axis id="1" show="true"')
    xml = xml.replace('<window width="700" height="400"', '<window width="900" height="560"')
    xml = xml.replace('<size  width="504" height="398"/>', '<size  width="560" height="520"/>')
    xml = xml.replace('<input show="false"', '<input show="true"')
    xml = xml.replace('<dockBar show="false"', '<dockBar show="true"')
    xml = xml.replace('<font  size="20"/>', '<font  size="12"/>')
    xml = xml.replace(
        '<view id="2" visible="true" inframe="false" stylebar="true" location="3" size="186"',
        '<view id="2" visible="true" inframe="false" stylebar="true" location="3" size="300"',
    )
    return xml


def build_ggb(output_path: Path) -> None:
    raw = download_template_bytes()
    with zipfile.ZipFile(io.BytesIO(raw), "r") as template:
        files = {name: template.read(name) for name in template.namelist()}
        xml = files["geogebra.xml"].decode("utf-8")
        files["geogebra.xml"] = customize_xml(xml).encode("utf-8")
        files["geogebra_javascript.js"] = GLOBAL_JAVASCRIPT.encode("utf-8")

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
        print("ggbscript count:", xml.count("ggbscript"))
        print("javascript count:", xml.count("<javascript"))


if __name__ == "__main__":
    main()
