"""Pinned external code and weights for the pretrained models (bench/FROZEN_METHODS.md). Every loader goes through
here, so a fresh machine gets exactly these versions and never Hugging Face's latest 'main'.
Fetch and verify everything with bench/ext/fetch.sh; weight file hashes are in bench/ext/SHA256SUMS.
Standard library only at import time: it is used from both the main venv and Panda's own venv."""
import functools
import random

DYNAMIX_SRC = ('https://github.com/DurstewitzLab/DynaMix-python.git', '39cc55514a4c5a0c50534c092fd9c3d40abdabc8')
DYNAMIX_HF = ('DurstewitzLab/dynamix', '32f5adba587aab7b5eef10675f04eed2472dc12a')
DYNAMIX_MODEL = 'dynamix-3d-alrnn-v1.0'
PANDA_SRC = ('https://github.com/abao1999/panda.git', 'c229e7c8c49cbe294458c44160248bb17856a715')
PANDA_HF = ('GilpinLab/panda-72M', '7c6e97161ceab4804f3c77ac0cab92b58cb994b5')
# Panda: PatchTSTPipeline.from_pretrained(mode='predict', **PANDA, device_map='cpu'); revision is passed to transformers
# DynaMix forecasts sample noise (its probabilistic experts), so every forecast call is seeded with this first
SEED = 0
PANDA = dict(pretrain_path=PANDA_HF[0], revision=PANDA_HF[1])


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
