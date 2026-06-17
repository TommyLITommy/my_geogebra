import io
import re
import zipfile
from urllib.request import urlopen

d = urlopen(
    "https://www.geogebra.org/material/download/format/file/id/XQeFtDnX",
    timeout=30,
).read()
x = zipfile.ZipFile(io.BytesIO(d)).read("geogebra.xml").decode()
open("_coll.xml", "w", encoding="utf-8").write(x)
print("t points", len(re.findall('a1="t"', x)))
m = re.search(
    r'<command name="Point">\s*<input a0="[^"]+" a1="t"/>.*?</element>',
    x,
    re.S,
)
print(m.group(0)[:1200] if m else "no point on t")
