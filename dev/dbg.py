import sys, time
sys.path.insert(0, r"F:\自动化爆米花\work\knap\repo")
import main
raw = open(r"F:\自动化爆米花\work\knap\synth\f03.in","rb").read()
data = raw.split(); p=0; T=int(data[p]); p+=1
for ci in range(T):
    N=int(data[p]); W=int(data[p+1]); p+=2
    items=[]
    for _ in range(N):
        items.append((int(data[p]), int(data[p+1]))); p+=2
    us=[(w,v) for w,v in items if w<=W and v>0]
    n=len(us); tw=sum(w for w,_ in us); tv=sum(v for _,v in us)
    print(ci, "n",n,"W",W,"totw",tw,"totv",tv,"n*W",n*W,"n*totv",n*tv,"fits",tw<=W)
    t0=time.perf_counter(); r=main.solve(items,W); t1=time.perf_counter()
    print("   solve", r, "%.1f ms"%((t1-t0)*1e3))
