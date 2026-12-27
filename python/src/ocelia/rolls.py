"""Phone photo libraries from YFCC100M, for an interim test set. See docs/test-set.md.

`python -m ocelia.rolls` lists every openly licensed photo of each owner who has enough phone
photos, and resumes where it stopped. Nothing it writes belongs in the repository.
"""

import csv
import io
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import batched
from threading import Lock
from urllib.parse import unquote_plus

from ocelia import data

FOLDER = data.CACHE / "rolls"
SOURCE = (
    "https://huggingface.co/datasets/thaoshibe/YFCC100M-Albums/resolve/"
    "2fe8a72bbc55c144e6c2edd78fce3db3d84a6f85/"
)
OPEN = {"Attribution License", "Public Domain Dedication (CC0)", "Public Domain Mark"}
PHONE = re.compile(
    r"iphone|ipod|ipad|android|nexus|galaxy|htc|nokia|blackberry|motorola|droid|xperia"
    r"|sony.?ericsson|samsung.?(gt|sgh|sch|sph)|\blg.?(ls|vs|p)\d",
    re.IGNORECASE,
)
ENOUGH = 100  # Phone photos that make an owner's library worth keeping.
PER_SECOND = 5  # Requests. The host allows 3,000 in 5 minutes.
FIELDS = ("photoid", "datetaken", "capturedevice", "title", "description", "usertags",
          "longitude", "latitude", "accuracy", "pageurl", "downloadurl", "licensename")  # fmt: skip


def usable(row: dict) -> bool:
    """An openly licensed photo. Videos carry marker 1."""
    return row["licensename"] in OPEN and row["marker"] in ("0", "0.0")


def phone(row: dict) -> bool:
    return bool(PHONE.search(unquote_plus(row["capturedevice"] or "")))


def main() -> None:
    import urllib3

    web = urllib3.PoolManager(
        maxsize=8,
        timeout=60,
        retries=urllib3.Retry(5, backoff_factor=2, status_forcelist=[429, 500, 502, 503]),
        headers={"User-Agent": "dataset-client"},
    )
    csv.field_size_limit(10**8)

    turn = Lock()

    def table(path):
        with turn:
            time.sleep(1 / PER_SECOND)
        reply = web.request("GET", SOURCE + path)
        if reply.status != 200:
            raise RuntimeError(f"{path}: {reply.status}")
        return list(csv.DictReader(io.StringIO(reply.data.decode("utf8", "replace"))))

    def library(user):
        rows = {}
        for path in user["csv_paths"].split(";"):
            rows |= {r["photoid"]: {f: r[f] for f in FIELDS} for r in table(path) if usable(r)}
        return user["user_id"], list(rows.values())

    FOLDER.mkdir(parents=True, exist_ok=True)
    start, kept = time.time(), 0
    users = sorted(table("users.csv"), key=lambda u: u["user_id"])
    with ThreadPoolExecutor(8) as pool:
        for number, chunk in enumerate(batched(users, 500)):
            out = FOLDER / f"{number:03}.jsonl"
            if not out.exists():
                part = out.with_suffix(".part")
                with part.open("w") as file:
                    for owner, rows in pool.map(library, chunk):
                        if sum(map(phone, rows)) >= ENOUGH:
                            file.write(json.dumps({"owner": owner, "photos": rows}) + "\n")
                part.rename(out)
            kept += sum(1 for _ in out.open())
            print(
                f"{(number + 1) * 500} owners, {kept} kept {time.time() - start:.0f}s", flush=True
            )


if __name__ == "__main__":
    main()
