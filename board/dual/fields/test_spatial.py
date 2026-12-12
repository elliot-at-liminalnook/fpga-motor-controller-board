"""Thermal network checks independent of a particular PCB."""
import numpy as np
from spatial import Grid, FOIL, Z, FR, CU, BOARD, ring_area


def check():
    from guard import lag
    t=np.arange(0.,20.,.25)
    for tau in (4.,8.):
        assert np.max(abs(lag(40+2*t,.25,tau)-(40+2*(t-tau*(1-np.exp(-t/tau))))))<1e-9
    assert np.array_equal(lag(t,.25,0),t)
    print("PASS sensor lag vs exact response to a ramp")
    # J1, 4.4 mm drill. A centre source injected all the barrel
    # loss into a cell with zero copper and produced a false hotspot.
    for h in (1.,.5,.25):
        grid=Grid(h,12,12)
        center=grid.point(6.,6.)
        heating=grid.plate_holes([(6.,6.,4.4)],np.array([2.]))
        assert heating[center]==0 and abs(heating.sum()-2)<1e-10
        assert np.allclose(heating,np.rot90(heating))
        y,x=np.nonzero(heating)
        radius=np.hypot((x+.5)*h-6,(y+.5)*h-6)
        assert max(abs(radius-2.2))<=h/np.sqrt(2)
    print('PASS hole wall deposition and conservation')
    # One W uniformly into 8x10 mm. With the top adiabatic the only
    # path to ambient is through dielectric and barrel in parallel,
    # then the pad and plate. Compare to series/parallel arithmetic.
    g=Grid(1,8,10)
    contact=np.ones(g.shape)
    for d in (None,.3):
        holes=[] if d is None else [(x+.5,y+.5,d,'') for y in range(10) for x in range(8)]
        g.build(np.ones((4,*g.shape)),holes,contact,.42,air=0)
        p=g.empty()
        p[0]=1/g.n
        t=g.solve(p)
        gv=0 if d is None else CU*g.n*ring_area(d)/BOARD
        expected=.42+(.5/3)*1000/g.n+1/(FR*g.n/(Z[-1]-Z[0])+gv)
        error=max(abs(t[:g.n]-expected))
        print('Cross section',d,'mm',expected,'K/W, max error',error)
        assert error<1e-7
    # Uniform heating on a single isolated plate. One time constant
    # leaves 1/e of the difference. Backward Euler is first order.
    g.build(np.ones((4,*g.shape)),[],np.zeros(g.shape),.4,air=10)
    p=g.empty()
    p[4]=10/g.n
    tau=g.cap[-g.n:].sum()*.4
    errors=[]
    for n in (4,8,16,32):
        t=np.zeros(g.size)
        for i in range(n):
            t=g.solve(p,t,tau/n)
        errors.append(abs(t[-1]/4-(1-np.exp(-1))))
        assert max(abs(t[:4*g.n]))<1e-9
    print('Normalized transient errors',errors)
    assert errors[-1]<.006 and max(np.array(errors[1:])/errors[:-1])<.54
    # A plate cooled uniformly over its surface is a fin. Apply
    # heat to its left edge and insulate the far end.
    errors=[]
    for h in (2.,1.,.5):
        w,height=40.,6.
        g=Grid(h,w,height)
        g.build(np.zeros((4,*g.shape)),[],np.zeros(g.shape),1.,air=10)
        p=g.empty()
        p[4,:,0]=1./g.shape[0]
        t=g.solve(p)
        k=.175*5
        m=(1/(w*height*k))**.5
        hand=1/(k*height*m*np.tanh(m*w))
        errors.append(abs(t[-g.n]/hand-1))
    print('Fin relative errors',errors)
    assert errors[-1]<.02 and errors[-1]<errors[0]
    print('PASS slab, plated array, transient convergence, insulated end fin')


if __name__=='__main__':
    check()
