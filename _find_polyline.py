import io
import re
import zipfile
from urllib.request import urlopen

# brute search: download materials with polyline in title via geogebra search API is hard
# try inspect local + random ids from web
URLS = [
    "https://www.geogebra.org/material/download/format/file/id/zp3n6ejf",
    "https://www.geogebra.org/material/download/format/file/id/J9nrrpQH",
    "https://www.geogebra.org/material/download/format/file/id/wMhXpBRR",
]

for url in URLS:
    d = urlopen(url, timeout=30).read()
    x = zipfile.ZipFile(io.BytesIO(d)).read("geogebra.xml").decode()
    for name in ["Polyline", "CircularArc", "Arc", "Semicircle"]:
        if name in x:
            m = re.search(rf'<command name="{name}">.*?</element>', x, re.S)
            print(url.split("/")[-1], name, "\n", m.group(0)[:2000] if m else "?", "\n---")
