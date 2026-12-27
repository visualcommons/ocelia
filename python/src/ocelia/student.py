"""The text student: a small transformer trained to copy a teacher's text vectors."""

import math
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

MAX_TOKENS = 64
PAD = 0
CHUNKS = 8  # Parts of a training batch, each padded to its own longest text.


class TextStudent(nn.Module):
    """Starts from random weights. No part comes from a teacher."""

    def __init__(self, vocabulary: int, out: int, width: int = 384, depth: int = 12):
        super().__init__()
        self.tokens = nn.Embedding(vocabulary, width, padding_idx=PAD)
        self.positions = nn.Parameter(torch.zeros(MAX_TOKENS, width))
        layer = nn.TransformerEncoderLayer(
            width, width // 64, 4 * width, 0.0, "gelu", batch_first=True, norm_first=True
        )
        self.layers = nn.TransformerEncoder(layer, depth, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(width)
        self.project = nn.Linear(width, out, bias=False)
        nn.init.normal_(self.tokens.weight, std=0.02)
        nn.init.normal_(self.positions, std=0.02)

    def forward(self, ids: torch.Tensor) -> torch.Tensor:
        mask = ids != PAD
        x = self.tokens(ids) + self.positions[: ids.shape[1]]
        x = self.norm(self.layers(x, src_key_padding_mask=~mask))
        x = (x * mask[..., None]).sum(1) / mask.sum(1, keepdim=True).clamp(min=1)
        return F.normalize(self.project(x), dim=-1)


class Texts:
    """Token ids of many texts in one flat array, each with the row of its target vector.

    Texts of one locale lie together, and `bounds` holds where each locale starts and ends.
    """

    def __init__(self, ids, offsets, target, bounds=None):
        self.ids, self.offsets, self.target = ids, offsets, target
        self.bounds = np.array([0, len(target)]) if bounds is None else bounds

    def draw(self, rng: np.random.Generator, count: int) -> np.ndarray:
        """Random rows, with every locale equally likely however many texts it has."""
        locale = rng.integers(len(self.bounds) - 1, size=count)
        low, high = self.bounds[locale], self.bounds[locale + 1]
        return low + (rng.random(count) * (high - low)).astype(np.int64)

    def __len__(self):
        return len(self.target)

    def by_length(self, rows: np.ndarray) -> np.ndarray:
        """The rows from short to long, so that chunks of them carry little padding."""
        return rows[np.argsort(self.offsets[rows + 1] - self.offsets[rows], kind="stable")]

    def batch(self, rows: np.ndarray) -> torch.Tensor:
        starts = self.offsets[rows]
        lengths = np.minimum(self.offsets[rows + 1] - starts, MAX_TOKENS)
        width = int(np.ceil(lengths.max() / 8) * 8)  # Few distinct shapes, few GPU kernels.
        out = np.full((len(rows), width), PAD, np.int64)
        for i, (start, n) in enumerate(zip(starts, lengths, strict=True)):
            out[i, :n] = self.ids[start : start + n]
        return torch.from_numpy(out)


def distil_loss(student, teacher, others=None, temperature: float = 0.05):
    """Match each target vector, and match how each item relates to `others`.

    `others` are teacher vectors. By default they are those of the batch itself.
    """
    others = teacher if others is None else others
    point = 1 - (student * teacher).sum(-1).mean()
    relation = F.kl_div(
        F.log_softmax(student @ others.T / temperature, dim=-1),
        F.softmax(teacher @ others.T / temperature, dim=-1),
        reduction="batchmean",
    )
    return point + relation


def train(
    model: TextStudent,
    texts: Texts,
    targets: np.ndarray,
    folder: Path,
    evaluate,
    *,
    steps: int,
    batch: int = 1024,
    seed: int = 1,
    every: int = 2000,
) -> list[dict]:
    """Trains a text student. See `fit`."""

    def backward(step):
        rows = texts.by_length(texts.draw(np.random.default_rng((seed, step)), batch))
        teacher = torch.from_numpy(targets[texts.target[rows]].astype(np.float32)).cuda()
        with torch.autocast("cuda", torch.bfloat16):
            parts = [model(texts.batch(part).cuda()) for part in np.array_split(rows, CHUNKS)]
        loss = distil_loss(torch.cat(parts).float(), teacher)
        loss.backward()
        return loss.detach()

    return fit(model, backward, folder, evaluate, steps=steps, every=every)


def fit(
    model: nn.Module, backward, folder: Path, evaluate, *, steps: int, every: int, rate=1e-3
) -> list[dict]:
    """Trains, scores every `every` steps, keeps the best, and resumes from a checkpoint.

    `backward` adds the gradients of one step and returns its loss. `evaluate` returns scores
    on the tuning photos, and `mean` among them decides which weights are best.
    """
    folder.mkdir(parents=True, exist_ok=True)
    checkpoint = folder / "last.pt"
    model.cuda()
    decay = [p for p in model.parameters() if p.ndim > 1]
    rest = [p for p in model.parameters() if p.ndim <= 1]
    optimiser = torch.optim.AdamW(
        [{"params": decay, "weight_decay": 0.05}, {"params": rest, "weight_decay": 0.0}],
        lr=rate, betas=(0.9, 0.98), fused=True,
    )  # fmt: skip

    def schedule(step):
        warm = min(1.0, (step + 1) / min(2000, steps // 10))
        return warm * 0.5 * (1 + math.cos(math.pi * min(1.0, step / steps)))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimiser, schedule)
    done, history = 0, []
    if checkpoint.exists():
        state = torch.load(checkpoint, weights_only=False)
        model.load_state_dict(state["model"])
        optimiser.load_state_dict(state["optimiser"])
        scheduler.load_state_dict(state["scheduler"])
        done, history = state["step"], state["history"]

    started, total, since = time.time(), 0.0, done
    for step in range(done, steps):
        optimiser.zero_grad(set_to_none=True)
        loss = backward(step)
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimiser.step()
        scheduler.step()
        total += loss
        if (step + 1) % every == 0 or step + 1 == steps:
            model.eval()
            record = {
                "step": step + 1,
                "loss": float(total) / (step + 1 - since),
                "tuning": evaluate(model),
            }
            model.train()
            total, since = 0.0, step + 1
            if all(record["tuning"]["mean"] > h["tuning"]["mean"] for h in history):
                torch.save(model.state_dict(), folder / "best.pt")
            history.append(record)
            print(record, f"{time.time() - started:.0f}s", flush=True)
            state = {
                "model": model.state_dict(), "optimiser": optimiser.state_dict(),
                "scheduler": scheduler.state_dict(), "step": step + 1, "history": history,
            }  # fmt: skip
            torch.save(state, checkpoint.with_suffix(".part"))
            checkpoint.with_suffix(".part").rename(checkpoint)
    return history


def quantise(model: nn.Module) -> int:
    """Rounds every weight matrix to int8 per row, in place. Returns the size in bytes.

    Each row keeps one float32 scale. Vectors and biases stay float32.
    """
    size = 0
    with torch.no_grad():
        for p in model.parameters():
            if p.ndim < 2:
                size += p.numel() * 4
                continue
            scale = p.abs().amax(dim=1, keepdim=True).clamp(min=1e-12) / 127
            p.copy_((p / scale).round() * scale)
            size += p.numel() + len(p) * 4
    return size
