import io
import re
import zipfile
from urllib.request import urlopen

IDS = ["J9nrrpQH", "wMhXpBRR", "kdvb95kx", "mMvN8B9J", "R2Au7rbe", "p7tx8m3n"]

for mid in IDS:
    try:
        d = urlopen(
            f"https://www.geogebra.org/material/download/format/file/id/{mid}",
            timeout=15,
        ).read()
        z = zipfile.ZipFile(io.BytesIO(d))
        x = z.read("geogebra.xml").decode()
        print(mid, "Spline", "Spline" in x, "curve", 'type="curve"' in x, "len", len(x))
        if "Spline" in x:
            m = re.search(r'<command name="Spline">.*?</element>', x, re.S)
            print(m.group(0)[:3500] if m else "no match")
            print("---")
    except Exception as e:
        print(mid, "ERR", e)
