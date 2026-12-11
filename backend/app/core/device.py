"""Detect available compute devices without downloading models."""

from __future__ import annotations

from typing import Any


def probe_device() -> dict[str, Any]:
    """Return CUDA / MPS / CPU availability.

    PyTorch is optional at scaffold time. When absent, report CPU only and
    note that model preparation (later issues) requires installing torch.
    Never downloads weights.
    """
    try:
        import torch
    except ImportError:
        return {
            "torch_available": False,
            "preferred": "cpu",
            "devices": {
                "cpu": True,
                "cuda": False,
                "mps": False,
            },
            "cuda_device_count": 0,
            "detail": "PyTorch not installed; install torch before model preparation.",
        }

    cuda = bool(torch.cuda.is_available())
    mps = bool(getattr(torch.backends, "mps", None) and torch.backends.mps.is_available())
    # Week 1 BERT runs in a worker thread; MPS is unstable there and can kill
    # the whole uvicorn process. Prefer CUDA, otherwise CPU.
    if cuda:
        preferred = "cuda"
    else:
        preferred = "cpu"

    return {
        "torch_available": True,
        "preferred": preferred,
        "devices": {
            "cpu": True,
            "cuda": cuda,
            "mps": mps,
        },
        "cuda_device_count": int(torch.cuda.device_count()) if cuda else 0,
        "torch_version": torch.__version__,
        "detail": (
            f"Using {preferred} for Week 1 inference"
            + (" (MPS available but skipped — unstable with background runs)." if mps and not cuda else ".")
        ),
    }
