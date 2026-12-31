"""Pinned external code and weights for the pretrained models (bench/FROZEN_METHODS.md). Every loader goes through
here, so a fresh machine gets exactly these versions and never Hugging Face's latest 'main'.
Fetch and verify everything with bench/ext/fetch.sh; weight file hashes are in bench/ext/SHA256SUMS.
Standard library only at import time: it is used from both the main venv and Panda's own venv."""
import functools
import os
import random
import sys

DYNAMIX_SRC = ('https://github.com/DurstewitzLab/DynaMix-python.git', '39cc55514a4c5a0c50534c092fd9c3d40abdabc8')
DYNAMIX_HF = ('DurstewitzLab/dynamix', '32f5adba587aab7b5eef10675f04eed2472dc12a')
DYNAMIX_MODEL = 'dynamix-3d-alrnn-v1.0'
PANDA_SRC = ('https://github.com/abao1999/panda.git', 'c229e7c8c49cbe294458c44160248bb17856a715')
PANDA_HF = ('GilpinLab/panda-72M', '7c6e97161ceab4804f3c77ac0cab92b58cb994b5')
# Panda: PatchTSTPipeline.from_pretrained(mode='predict', **PANDA, device_map='cpu'); revision is passed to transformers
# DynaMix forecasts sample noise (its probabilistic experts), so every forecast call is seeded with this first
SEED = 0
PANDA = dict(pretrain_path=PANDA_HF[0], revision=PANDA_HF[1])
# Where bench/ext/fetch.sh puts the external code, and the only place the loaders look (set once, here)
EXT = os.path.expanduser('~/ext')
_SRC = {'dynamix': ('DynaMix-python', 'src', DYNAMIX_SRC[1]), 'panda': ('panda', '', PANDA_SRC[1])}


def head(d):
    """The commit checked out in git repo d (detached HEAD after fetch.sh), read without running git."""
    ref = open(os.path.join(d, '.git', 'HEAD')).read().strip()
    if ref.startswith('ref: '):
        ref = open(os.path.join(d, '.git', ref[5:])).read().strip()
    return ref


def use(name):
    """Put the pinned checkout of 'dynamix' or 'panda' on sys.path; stop if it is not at the pinned commit."""
    folder, sub, commit = _SRC[name]
    d = os.path.join(EXT, folder)
    got = head(d) if os.path.isdir(os.path.join(d, '.git')) else 'missing'
    if got != commit:
        sys.exit(f'{d} is at {got[:12]}, pinned {commit[:12]}: run bench/ext/fetch.sh')
    path = os.path.join(d, sub) if sub else d
    if path not in sys.path:
        sys.path.insert(0, path)


def dynamix(name=DYNAMIX_MODEL):
    """DynaMix-python's load_hf_model at the pinned Hugging Face revision (its own loader takes no revision)."""
    import dynamix.utilities.utilities as U
    from huggingface_hub import hf_hub_download
    U.hf_hub_download = functools.partial(hf_hub_download, revision=DYNAMIX_HF[1])
    return U.load_hf_model(name)


def seed_panda():
    """Seed all random state used while loading and running Panda models."""
    import numpy as np
    import torch
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)


def pins():
    """Everything a cached forecast depends on besides its input record."""
    return dict(seed=SEED, dynamix_src=DYNAMIX_SRC[1], dynamix_hf=DYNAMIX_HF[1], panda_src=PANDA_SRC[1],
                panda_hf=PANDA_HF[1], seeded='every DynaMix forecast; every Panda model load')


def check_cache(cache, step):
    """'make' rewrites the input records, so it deletes the cache's forecasts and stamps the cache with today's pins.
    Every other step stops if the cache was stamped under other pins (or never stamped): old forecasts are never
    scored as if they were made with these versions and this seed."""
    import glob, json
    os.makedirs(cache, exist_ok=True); stamp = os.path.join(cache, 'PINS.json')
    if step == 'make':
        for p in glob.glob(os.path.join(cache, '*.npy')): os.remove(p)
        with open(stamp, 'w') as f: json.dump(pins(), f, indent=1)
        return
    have = json.load(open(stamp)) if os.path.exists(stamp) else None
    if have != pins():
        sys.exit(f'{cache}: forecasts made under other pins ({have or "none recorded"}); run the make step first')
