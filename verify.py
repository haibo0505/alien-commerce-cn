"""Check the published archive offline with Python 3."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

bundle = Path(__file__).with_name("外星人带货-交付合集.zip")
data = bundle.read_bytes()
if sha256(data).hexdigest() != "b28aa4eae86528bb9986d7507349f343b18a990952844ff06ea0147dcf6b88ee":
    raise SystemExit("Archive checksum mismatch")
with ZipFile(BytesIO(data)) as z:
    rows = json.loads(z.read("样本榜含时间轴.json"))
    if len(rows) != 80 or len({x["id"] for x in rows}) != 80:
        raise SystemExit("Expected 80 unique videos")
    with ZipFile(BytesIO(z.read("口播时间轴.zip"))) as subs:
        for row in rows:
            name, = [n for n in subs.namelist() if row["id"] in n]
            lines = subs.read(name).decode().strip().split("\n\n")
            if [s.split("\n", 2)[2].strip() for s in lines] != [s[2].strip() for s in row["segments"]]:
                raise SystemExit("Subtitle mismatch in " + name)
    with ZipFile(BytesIO(z.read("X6866测试包.zip"))) as test:
        if sum(n.endswith(".jpg") for n in test.namelist()) != 6:
            raise SystemExit("Expected six product views")
print("OK - SHA-256, 80 transcripts and six product views")
