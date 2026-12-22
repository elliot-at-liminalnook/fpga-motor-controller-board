import time
from . import study, parts
from ...joint.cases import CASES
t=time.time(); b=study.Bay('development', study.strikes('development',8,0)[1]); print(b.s)
for n in (study.OLD, study.NEW,'brake on a 5:1 belt, mayr Lean 90'):
    for c in ('brake does not grip','coupling broken','stop board stuck at run'): r=b.play(n,CASES[c]); print(n,'|',c,{k:r.get(k) for k in ('outcome','powered','beyond_mm','off_path_mm','seen_ms','off_ms','held_by','gear_peak_nm','holder_peak_nm','why')}, r['log'][-3:])
print(time.time()-t)
