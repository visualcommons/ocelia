"""The photo student: a small vision transformer trained to copy a teacher's photo vectors."""

import json
import mmap
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

from ocelia import data, encode, photos, student

SIZE = photos.SQUARE
SPEC = {"size": SIZE, **encode.SIGLIP}


class PhotoStudent(nn.Module):
    """Starts from random weights. No part comes from a teacher."""

    def __init__(self, out: int, width: int = 384, depth: int = 12, patch: int = 16):
        super().__init__()
        self.patches = nn.Conv2d(3, width, patch, patch)
        self.positions = nn.Parameter(torch.zeros((SIZE // patch) ** 2, width))
        layer = nn.TransformerEncoderLayer(
            width, width // 64, 4 * width, 0.0, "gelu", batch_first=True, norm_first=True
        )
        self.layers = nn.TransformerEncoder(layer, depth, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(width)
        self.project = nn.Linear(width, out, bias=False)
        nn.init.normal_(self.positions, std=0.02)

    def forward(self, pixels: torch.Tensor) -> torch.Tensor:
        x = self.patches(pixels).flatten(2).transpose(1, 2) + self.positions
        return F.normalize(self.project(self.norm(self.layers(x)).mean(1)), dim=-1)


def prepare(jpeg: bytes) -> np.ndarray:
    import ocelia_native

    return ocelia_native.preprocess(ocelia_native.decode_jpeg(jpeg), **SPEC)


def targets(teacher: str, source=photos.FOLDER) -> np.ndarray:
    """The teacher's vector for every packed photo, by default the training photos, cached."""
    folder = data.CACHE / "vectors" / f"{source.name}-{teacher}"
    folder.mkdir(parents=True, exist_ok=True)
    model, out = None, []
    for index in sorted(source.glob("*.json")):
        path = folder / f"{index.stem}.npy"
        if not path.exists():
            model = model or encode.load(teacher)
            _, vectors = encode.embed_images(model, photos.read(index), batch=64)
            np.save(path, vectors.astype(np.float16))
            print(f"{teacher} photos {index.stem}", flush=True)
        out.append(np.load(path))
    del model
    torch.cuda.empty_cache()
    return np.concatenate(out)


class Photos:
    """The square copies of the training photos, read straight from their packs."""

    def __init__(self):
        self.packs, self.where = [], []
        for number, index in enumerate(photos.packs(squares=True)):
            pack = np.memmap(index.with_suffix(".bin"), np.uint8, "r")
            pack._mmap.madvise(mmap.MADV_RANDOM)  # Reading ahead halves the speed.
            self.packs.append(pack)
            self.where += [(number, at, size) for _, at, size in json.loads(index.read_text())]
        self.pool = ThreadPoolExecutor(4)

    def __len__(self):
        return len(self.where)

    def jpeg(self, row: int) -> bytes:
        pack, at, size = self.where[row]
        return self.packs[pack][at : at + size].tobytes()

    def pixels(self, rows: np.ndarray) -> torch.Tensor:
        """Photos × 3 × size × size bytes. `scaled` makes model inputs of them."""
        import ocelia_native

        images = self.pool.map(lambda row: ocelia_native.decode_jpeg(self.jpeg(row)), rows)
        return torch.from_numpy(np.stack(list(images))).permute(0, 3, 1, 2)


def scaled(pixels: torch.Tensor) -> torch.Tensor:
    """What `ocelia-preprocess` does after resizing, on the GPU: bytes to the range -1 to 1."""
    return pixels.cuda(non_blocking=True).float() / 127.5 - 1


def familiar(vectors: np.ndarray, evaluation: np.ndarray, limit: float = 0.95) -> np.ndarray:
    """True for each training photo that nearly equals an evaluation photo."""
    test = torch.from_numpy(evaluation).cuda()
    parts = torch.from_numpy(vectors).split(16_384)
    return torch.cat([(p.cuda().float() @ test.T).amax(1) > limit for p in parts]).cpu().numpy()


def train(name, source, vectors, rows, evaluate, *, steps, batch=256, seed=1, every=2000):
    """Trains a photo student on the photos in `rows` and returns its best weights."""
    torch.manual_seed(seed)
    model = PhotoStudent(vectors.shape[1])

    def load(step):
        rng = np.random.default_rng((seed, step))
        chosen = rng.choice(rows, batch, replace=False)
        others = vectors[rng.choice(rows, 2048)]
        flip = torch.from_numpy(rng.random(batch) < 0.5)
        pixels = source.pixels(chosen)
        pixels = torch.where(flip[:, None, None, None], pixels.flip(-1), pixels)
        return pixels, vectors[chosen].astype(np.float32), others.astype(np.float32)

    ahead, waiting = ThreadPoolExecutor(2), {}

    def backward(step):
        for later in range(step, min(step + 4, steps)):
            if later not in waiting:
                waiting[later] = ahead.submit(load, later)
        pixels, teacher, others = waiting.pop(step).result()
        teacher = torch.from_numpy(teacher).cuda()
        others = torch.cat([teacher, torch.from_numpy(others).cuda()])
        total = 0.0
        for part, goal in zip(pixels.split(128), teacher.split(128), strict=True):
            with torch.autocast("cuda", torch.bfloat16):
                out = model(scaled(part))
            loss = student.distil_loss(out.float(), goal, others) * len(part) / batch
            loss.backward()
            total += loss.detach()
        return total

    folder = data.CACHE / "students" / name
    student.fit(model, backward, folder, evaluate, steps=steps, every=every)
    model.load_state_dict(torch.load(folder / "best.pt", weights_only=True))
    return model.eval()


@torch.inference_mode()
def embed(model, pixels: torch.Tensor) -> np.ndarray:
    return np.concatenate([model(p.cuda().float()).cpu().numpy() for p in pixels.split(128)])
