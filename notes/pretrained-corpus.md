# Pretrained models: what they were trained on (2026-12-26)

Needed to label each benchmark system in-corpus / unseen parameters / out-of-corpus before the Jan 4 freeze (see history/scope-and-schedule.md). Facts below are from the papers; gaps are marked as gaps.

## DynaMix (Hemmer & Durstewitz, NeurIPS 2025, arXiv 2505.13192v2)

- **Training: 34 systems** from Gilpin's chaos collection (dysts lineage), about 6 x 10^5 trajectories (Sec. 3.2). The names appear **only in a figure image** (Appendix A.2, Fig. 10), not as text. The 30-system dict in the public code (`src/dynamix/utilities/generate_data.py`) is an example generator, not confirmed as the training list. **Gap: read Fig. 10.**
- **Test (stated out of corpus): 54 3-D systems**, named in Appendix A.4/A.7, Tables 9-10: Atmospheric Regime, BeerRNN, Bouali, Burke Shaw, Ca Two Plus Quasip., Chen Lee, Chua, Coullet, Dadras, Dequan Li, Finance, Genesio Tesi, Guckenheimer Holmes, Hadley, Halvorsen, Hindmarsh Rose, Isothermal Chemical, Itik Banks tumor, Jerk Circuit, Laser, **Lorenz**, Lorenz 84, Lu Chen, Moore Spiegel, Multi Chua, Nose Hoover, Pehlivan Wei, Sakarya, San Um Srisuchinwong, Sprott A, B, C, D, F, G, I, L, M, O, P, Q, R, S, Sprott Torus, Thomas, Thomas Labyrinth, Torus, Tsucs 2, Vallise El Nino, Wang Sun, Winsmi Reduced, Yu Wang, Yu Wang 2, Zhou Chen. Also 2-D Selkov, Van der Pol, Rayleigh; 6-D Lorenz-96.
- So **Lorenz-63 is out of DynaMix's corpus** (the Dec 26 smoke test called it in-corpus; that was wrong).
- The 6-D model was retrained on the same 34 systems, embedded.

## Panda (Lai, Bao & Gilpin, ICLR 2026, arXiv 2505.13755v2)

- **Training: about 2 x 10^4 synthetic skew-product systems**, evolved from pairs of **129 founder systems** (driver feeds response; kept if they pass boundedness, not-fixed-point, 0-1 test, power-spectrum and stationarity checks). Dataset: huggingface.co/datasets/GilpinLab/skew40.
- **Test: 20 founders drawn at random, with all their descendants excluded from training** (Sec. 3). **The 20 are not named** in the paper. Code repo named in the paper: github.com/abao1999/dystformer. **Gap: the held-out list; check the repo, or ask the authors.**
- Lorenz is named as a founder; whether it was among the 20 held out is not stated.

## What this means for paper 1

Our own benchmark publishes every system, split and setting. Neither pretrained model's training set can be reproduced from its paper alone: one list lives in a figure image, the other was drawn at random and never named. Labels we can't verify are reported as "unknown", not guessed.
