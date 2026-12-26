"""Scoring shared by the experiments, and the results file each one writes."""

import json
import platform
import subprocess
from pathlib import Path

import numpy as np

from ocelia import data, metrics


def score(queries: np.ndarray, images: np.ndarray, target: np.ndarray) -> dict[str, np.ndarray]:
    """Per-query metrics for text-to-image search with one relevant image per query."""
    return judge(np.asarray(queries) @ images.T, target)


def judge(scores: np.ndarray, target: np.ndarray) -> dict[str, np.ndarray]:
    """The same, from a query × image score matrix."""
    ranked = (metrics.rank(scores, 100) == target[:, None]).astype(int)
    one = np.ones(len(target))
    return {
        "R@1": metrics.recall(ranked, one, 1),
        "R@10": metrics.recall(ranked, one, 10),
        "R@100": metrics.recall(ranked, one, 100),
        "nDCG@10": metrics.ndcg(ranked, one[:, None], 10),
        "MRR": metrics.reciprocal_rank(ranked),
    }


def subset(vectors: dict, language: str, keep: np.ndarray):
    """Queries, images and targets restricted to the images where `keep` is true."""
    position = np.cumsum(keep) - 1
    target = vectors[f"{language}/image"]
    chosen = keep[target]
    return vectors[language][chosen], vectors["images"][keep], position[target[chosen]]


def reporting(ids: np.ndarray) -> np.ndarray:
    return np.array([not data.is_tuning(i) for i in ids])


def cell(values: np.ndarray, seed: int, digits: int = 3) -> str:
    """Mean and 95% interval, as shown in a results table."""
    low, high = metrics.interval(values, seed)
    return f"{np.nanmean(values):.{digits}f} [{low:.{digits}f}, {high:.{digits}f}]"


def write(folder: str, tables: list[dict]) -> None:
    """Writes results.json beside an experiment. Each table has a title, columns and rows."""

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=data.ROOT, text=True).strip()

    cpu = next(
        line.split(":")[1].strip()
        for line in Path("/proc/cpuinfo").read_text().splitlines()
        if line.startswith("model name")
    )
    import torch

    gpu = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "no GPU"
    dirty = "-dirty" if git("status", "--porcelain", "--", "python", "crates") else ""
    out = {
        "commit": git("rev-parse", "HEAD")[:12] + dirty,
        "machine": f"{cpu}, {gpu}, {platform.system()}",
        "tables": tables,
    }
    path = data.ROOT / "experiments" / folder / "results.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
