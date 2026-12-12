"""Common supply and five independent branches • direct parallel reduction."""
import numpy as np
from driver_port import DRIVES,network,matrix,response,cases

# The energized port must match the commutation loop used in ngspice.
# Extra floating bypass/monitor contacts have zero external current.
from loops import choices,paths
phase,=[c for c in choices() if c[0]=='M2B']
reference_paths,reference_leads=paths(phase,False)
actual_paths,actual_leads=network(DRIVES[0])
assert [(net,{k:v for k,v in pins.items() if v}) for net,pins in actual_paths]==reference_paths
assert [(s,t,a) for s,t,a in actual_leads if a]==reference_leads

common=3+13j
paths=np.array([1+8j,2+10j,4+7j,8+5j,7+5j])
reference=common+np.diag(paths)
values=[]
for drive in DRIVES:
    network(drive)
    values.append(common*drive.sum()**2+np.dot(paths,drive**2))
z,error=matrix(values)
assert np.allclose(z,reference) and error<1e-8
for f in (.2,1.,2.,5.,10.,20.):
    for label,supply,load in cases(f):
        v,a=response(z,supply,load)
        shared=common+supply
        if load is not None:
            shared=1/(1/shared+sum(1/(paths[1:3]+load)))
        assert np.allclose(v[3:],shared)
        assert np.isclose(v[0],paths[0]+shared)
        assert np.isclose(a.sum()*(common+supply),shared)
for k in (0,7,15):
    bad=values.copy()
    bad[k]+=1
    try:
        matrix(bad)
    except ArithmeticError:
        continue
    raise AssertionError("bad excitation accepted")
print("PASS source and bypass signs, return paths, parallel reduction and open-circuit pins")

# The time replay uses trapezoids. Drive it at one sinusoidal frequency
# after a zero start, and check the complex output against the independent
# phasor formula. Use the trapezoidal frequency warping exactly.
from port_transient import replay
dt=.5
period=500
theta=2*np.pi/period
w=2*np.tan(theta/2)/dt
cap=np.array([750,50,8000])
esr=np.array([.01,.01,.06])
R=np.full((5,5),.025)+np.diag([.05,.09,.08,.15,.2])
L=np.full((5,5),3.)+np.diag([10.,12.,15.,9.,11.])
impedance=esr+1/(1j*w*cap)
expected,_=response(R+1j*w*L,impedance[0],impedance[1:])
phase=np.arange(period*100+1)*theta
result,_=replay(R,L,cap,esr,np.sin(phase),dt)
for k in (0,3,4):
    waveform=-np.imag(expected[k]*np.exp(1j*(phase[-period:]-theta/2)))*np.cos(theta/2)
    # Subtract the DC charge established during startup.
    harmonic=result[k,-period:]-result[k,-period:].mean()
    assert max(abs(harmonic-waveform))<1e-7
print("PASS time-domain midpoint voltages against sinusoidal phasors")
