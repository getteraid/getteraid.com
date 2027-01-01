"""Only notify Bing once the production files match this revision."""
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError

host = "getteraid.com"
base = "https://" + host + "/"
keyfile, = Path(".").glob("[0-9a-f]" * 32 + ".txt")
key = keyfile.stem
paths = [lang + page for lang in ("", "fr/", "es/") for page in ("", "releases/")]


def deployed(path):
    local = Path(path + "index.html" if path in paths else path)
    with urlopen(base + path, timeout=12) as response:
        return response.read().replace(b"\r\n", b"\n") == local.read_bytes().replace(b"\r\n", b"\n")


for attempt in range(35):
    try:
        if all(deployed(path) for path in [keyfile.name, "sitemap.xml", "releases/archive.css", *paths]):
            break
    except URLError as exc:
        print(exc, flush=True)
    time.sleep(20)
else:
    raise SystemExit("Live pages did not match the build. Rerun after deployment.")

payload = dict(host=host, key=key, keyLocation=base + keyfile.name, urlList=[base + path for path in paths])
request = Request("https://www.bing.com/indexnow", data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json; charset=utf-8"})
with urlopen(request, timeout=30) as response:
    print("Bing IndexNow", response.status, payload["urlList"])
    if response.status not in (200, 202):
        raise SystemExit("Unexpected IndexNow response")
