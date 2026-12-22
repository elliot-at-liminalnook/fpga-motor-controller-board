"""Hand checks. Run: ../../bin/light python3 -B test_model.py"""
import math,model as m
X=dict(m.MODE)
def near(a,b,tol,why): assert abs(a-b)<=tol*abs(b),(why,a,b)
# 1. One P basic custom card at 100 robots, by hand. 800/0.93 -> 861 starts, tier-100 prices.
n=math.ceil(800/.93); assert n==861
parts=7.57878+4*3.062+4*.9111+1.3475+2*1.9843+3*5.1073; misc=10+7+7+6; area=10+9+12+13; test=2+2+3+2
joints=144+118+139+87+14*15; hand=5+4+3+3; types=13+13+16+10+6
hand_total=n*(parts+misc+.1*area+test+max(.48,joints*.0016)+hand*.0164+.5)+2*(25.56+8.21+16.42+1.53*types)
near(m.cards('custom_basic',100,X,('P',)),hand_total/100,.02,'P card')
# 2. Closed-form tie with flat prices: N = (Fa-Fb)/(b-a) must bracket the grid answer.
Fa,Fb=m.fixed('custom','full',X),m.fixed('moteus','full',X); t=m.tie('custom','moteus','full',X)
if t:
    d=m.recurring('moteus','full',t,X)[2]-m.recurring('custom','full',t,X)[2]; near(t,(Fa-Fb)/d,.13,'tie')
# 3. A larger bought-drive price must never delay the custom tie.
Y=dict(X,x1_1=400,x1_vol=400); u=m.tie('custom','moteus','full',Y); assert u and (t is None or u<=t)
# 4. Items sum to the total.
r,e,tot=m.recurring('mix','full',10,X); near(sum(r.values()),tot,1e-9,'sum')
print('4 checks passed; tie',t,'hand card USD',round(hand_total/800,2))
