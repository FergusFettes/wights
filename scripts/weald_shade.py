"""What if heather shaded the grass below it? docs/predictions.md, 21."""
import numpy as np
from weald_diet import W, fixed, share
from winter import PLACES

np.set_printoptions(precision=2, suppress=True)
for br in (True, False):
    for x in (1, 3, 6):
        s, a, y, e = fixed(PLACES["hill"], 10, bracken=br, traits={"sla": lambda v, x=x: v * np.array([1, x, 1, 1])})
        print(f"bracken {br} heather leaf x{x}: grass on heath Nov {s[10,1,0]:.0f} Feb {s[1,1,0]:.0f}, heather Nov {s[10,1,2]:.0f}, its leaf layers {s[10,1,2]*6*x/1e4:.1f} | winter diet grass dead heather wet {share(a, W)} | MJ Jan {e[0]:.2f}", flush=True)
