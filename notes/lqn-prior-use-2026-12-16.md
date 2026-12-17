# Who used LQN's parts before? (first search, 2026-12-16)

Marty remembered that the curved local fit had been used in another context. Right:

| Source | What they did | Relation to LQN | Read? |
|---|---|---|---|
| Brown, Bryant & Abarbanel, PRA 43, 2787 (1991); earlier PRL 65, 1523 (1990) | Local polynomial maps above first order, then take the linear term as the Jacobian, for **Lyapunov exponents** from a time series | Same reason for the curvature terms: a better Jacobian. Different use: along the whole orbit, not at a fixed point | Search summaries only; APS page blocked. MUST READ |
| Abarbanel et al., RMP 65, 1331 (1993) | Review of the same | As above | No |
| So et al., PRL 76, 4705 (1996) | TISEAN's authors describe it as one Newton step per data point | LQN repeats the step and refits each time | Yes |
| So et al., PRE 55, 5398 (1997), II G | Second-order transform, one-dimensional map | Same idea for fixed points | Yes |
| Hegger, Kantz & Schreiber, TISEAN, program `upo` (1999) | Smooth kernel model; Levenberg-Marquardt to find periodic orbits; stability from how fast a small perturbation grows. Says stability is hard to estimate under noise | Closest existing TOOL: freely available, finds period-1 orbits (= fixed points of a map) from many starts | Manual page |

**Not found in four searches:** a local quadratic fit to the velocity, repeated as a Newton search, for fixed points of flows. Absence from four web searches is not proof. Before claiming it: read Brown et al., and check who cites both it and So et al.

**For Marty to decide:** whether TISEAN `upo` joins as a baseline. It is a fair question for a reviewer to ask.
