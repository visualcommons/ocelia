"""Training photos from PD12M: small copies, packed into a few large files.

`python -m ocelia.photos <count>` downloads them and resumes where it stopped.
`python -m ocelia.photos squares` then makes the square copies that a photo student reads.
"""

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import batched
from threading import Semaphore

import numpy as np

from ocelia import corpus, data

FOLDER = data.CACHE / "photos"
SHORT = 384  # Pixels on the short side: what the teacher sees.
QUALITY = 90
MEGAPIXELS = 2  # Larger originals are skipped. They take six times as long to download.
SQUARE = 256  # Pixels per side of a photo student's input.
PACK = 5_000  # Photos tried per file.


def listed() -> list[tuple[str, str]]:
    """(id, address) of every photo that fits, in a fixed random order."""
    import pyarrow.parquet as pq

    out = []
    for path in sorted((corpus.FOLDER / "pd12m").glob("*.parquet")):
        table = pq.read_table(path, columns=["id", "url", "width", "height"])
        width, height = (
            np.array(table[c].to_pylist(), dtype=np.int64) for c in ("width", "height")
        )
        fits = (width * height <= MEGAPIXELS * 1e6) & (np.minimum(width, height) >= SHORT)
        chosen = table.filter(fits)
        out += zip(chosen["id"].to_pylist(), chosen["url"].to_pylist(), strict=True)
    out.sort()
    np.random.default_rng(1).shuffle(out)
    return [(str(i), str(url)) for i, url in out]


def download(count: int) -> None:
    import ocelia_native
    import urllib3

    web = urllib3.PoolManager(
        maxsize=48, timeout=20, retries=2, headers={"User-Agent": "dataset-client"}
    )

    decoding = Semaphore(4)  # A decoded original takes up to 12 MB.

    def fetch(item):
        try:
            reply = web.request("GET", item[1])
            if reply.status == 200:
                with decoding:
                    return item[0], ocelia_native.shrink_jpeg(reply.data, SHORT, QUALITY)
        except (urllib3.exceptions.HTTPError, ValueError):
            pass  # Gone, or not a JPEG. The next photo takes its place.
        return item[0], None

    FOLDER.mkdir(parents=True, exist_ok=True)
    have, start = 0, time.time()
    with ThreadPoolExecutor(48) as pool:
        for number, chunk in enumerate(batched(listed(), PACK)):
            index = FOLDER / f"{number:04}.json"
            if not index.exists():
                rows, offset = [], 0
                with index.with_suffix(".bin").open("wb") as pack:
                    for name, jpeg in pool.map(fetch, chunk):
                        if jpeg:
                            pack.write(jpeg)
                            rows.append([name, offset, len(jpeg)])
                            offset += len(jpeg)
                index.write_text(json.dumps(rows))  # Written last: marks the pack as whole.
                print(f"{number} {len(rows)}/{len(chunk)} {offset / 1e6:.0f} MB", end=" ")
                print(f"{time.time() - start:.0f}s", flush=True)
            have += len(json.loads(index.read_text()))
            if have >= count:
                break
    print(f"{have:,} photos", flush=True)


def packs(squares: bool = False) -> list:
    """The index files of whole packs, in order."""
    return sorted((FOLDER / "squares" if squares else FOLDER).glob("*.json"))


def squares() -> None:
    """Squashes every photo to the student's input size once, as decoding is slow."""
    import ocelia_native

    (FOLDER / "squares").mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        for index in packs():
            out = FOLDER / "squares" / index.name
            if out.exists():
                continue
            rows, offset = [], 0
            names, jpegs = zip(*read(index), strict=True)
            with out.with_suffix(".bin").open("wb") as pack:
                small = pool.map(lambda jpeg: ocelia_native.square_jpeg(jpeg, SQUARE, 95), jpegs)
                for name, jpeg in zip(names, small, strict=True):
                    pack.write(jpeg)
                    rows.append([name, offset, len(jpeg)])
                    offset += len(jpeg)
            out.write_text(json.dumps(rows))
            print(f"squares {index.stem} {offset / 1e6:.0f} MB", flush=True)


def read(index) -> list[tuple[str, bytes]]:
    """(id, JPEG) pairs of one pack."""
    pack = index.with_suffix(".bin").read_bytes()
    return [(i, pack[at : at + size]) for i, at, size in json.loads(index.read_text())]


if __name__ == "__main__":
    squares() if sys.argv[1] == "squares" else download(int(sys.argv[1]))
