"""What would cure the winter diet on the heather hill (docs/predictions.md, 16)."""
from winter import fixed, PLACES
for n,p in (("base",{}),("greens 1.9 t",dict(grassland=1900.)),("heath grass halved",dict(heath=(350.,1300.))),("both",dict(grassland=1900.,heath=(350.,1300.)))):
    g,a,y,e=fixed(PLACES["hill"],10,**p); w=a[[11,0,1,2]].sum(0); print(f"{n:20s} heather in winter {w[2]/w.sum():.2f}  greens Nov {g[10,0]:.0f}  eaten Jan {e[0,0]:.2f}")
