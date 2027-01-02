# Unstable fixed points from one measured signal: a benchmark

*The question.* How well can an unstable fixed point and its eigenvalues be recovered from one measured signal? It
comes up wherever a system is modelled from its data, from chemistry to climate, yet methods are rarely checked against
a known answer. Here every method is tested first where the answer is known, then where it is not.

*What we did.* We surveyed the methods:
- **Local fits** near a fixed point: our LQN, TISEAN and others.
- **Global model fits:** SINDy, an integrator-trained network, reservoir computing.
- **Pretrained forecasters:** DynaMix and Panda.

Each is scored by the same rules, from the full state (its best) and from one signal (what an experiment gives), on
data with less ground truth at each step:
1. **Simulated systems:** 90 chaotic flows, exact answers.
2. **Circuit boards:** jerk and Lorenz circuits, answers measured on each board.
3. **Real recordings:** a laser to epileptic EEG, no answers; a method should answer only where the record supports it.

*How we keep it honest.* Tuned on development systems only, then frozen and run once on everything else, with every
expected result written down beforehand with a stated probability.

*What we found* ⟨expected, from development⟩.
- **The full state is not the problem:** global and local fits each recover about half the fixed points.
- **One signal costs most of it,** for every method.
- **Forecasting is not stability:** pretrained forecasters recover almost none.
- **The circuits behave like the simulations;** on real recordings the methods decline where they should.

*Open.* One public GitHub repository since day one (github.com/martykube/stability-from-data), open hardware, every
input pinned by hash: the run can be repeated byte for byte.
