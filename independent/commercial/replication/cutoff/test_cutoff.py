"""Hand calculations against the model. Run: ../../bin/light python3 -B -m unittest test_cutoff"""
import math,unittest
from model import *
J=joints()
class T(unittest.TestCase):
    def near(s,a,b,tol):s.assertLessEqual(abs(a-b),tol*abs(b),f'{a} vs {b}')
    def test_inputs(s):                            # loads equal the profiles' continuous torque
        for k in('arm','H'):
            j=J[k];s.near(j['continuous']*j['kt']*j['gear']*j['eff'],j['load'],1e-9)
    def test_runaway(s):                           # t = sqrt(2x/a) plus about a third to two thirds of rise
        j=J['H'];a=(60*.08*8+17.28)/.2;hand=math.sqrt(2*math.radians(1)/a)
        t=runaway(j,60,0.,lambda t,w,x:x>=math.radians(1))[0]
        s.near(t,hand,.01);s.assertGreaterEqual(t,hand)
    def test_stall_discharge(s):                   # C(V0^2-Vend^2)/2 / 1.5 R I^2, locked joint
        j={**J['H'],'inertia':1e9};r=supply_cut(j,30,0.,470e-6)
        s.near(r['t'],.5*470e-6*(48**2-10**2)/(1.5*.039*900),.01)
    def test_lowering_returns_power(s):            # leg 27 A, 96 rad/s: 207.4-42.6=164.7 W
        r=supply_cut(J['H'],-27.,12.,470e-6,hold=True)
        s.assertEqual(r['end'],'bus +25%');s.near(r['t'],.5*470e-6*(60**2-48**2)/(207.36-42.6465),.01);s.assertEqual(r['torque_left'],1)
    def test_tail_energy(s):                       # locked rotor: winding energy = copper + diodes + capacitor
        for j in J.values():
            for n in range(4):
                b=Bridge(j,0.,j['peak'],theta=n*.4,free=False)
                E=.5*j['L']*sum(x*x for x in b.i);s.near(E,.75*j['L']*j['peak']**2,1e-9)
                while any(abs(x)>1e-6 for x in b.i):b.step(1e-7)
                s.near(b.loss+b.dio+.5*b.C*(b.V**2-j['bus']**2),E,.01)
    def test_tail_time(s):                         # one phase carrying peak I: L I / (2/3 V) before R, diode, EMF
        j={**J['H'],'R':1e-6};b=Bridge(j,0.,60,theta=math.pi/2,vd=0.,cap=1.,free=False)
        while any(abs(x)>1e-6 for x in b.i):b.step(1e-8)
        s.near(b.t,16e-6*60/(2/3*48),.02)
    def test_dead_bridge_threshold(s):             # charges the bus only above line-line peak EMF = bus + 2 diodes
        j=J['H'];w0=(48+1.8)*1.5/math.sqrt(3)/.08/8
        for f,charges in((.98,False),(1.05,True)):
            b=Bridge(j,w0*f,0.,free=False)
            while b.t<.003:b.step(5e-7)
            s.assertEqual(b.V>48.01,charges)
    def test_dead_bridge_no_torque(s):
        b=Bridge(J['H'],12.,0.);s.assertEqual(b.step(1e-6),0);s.assertEqual(b.step(1e-6),0)
    def test_short(s):                             # abc integration against steady dq formula, constant speed
        for j in J.values():
            b=Bridge(j,j['speed'],0.,mode='short',free=False)
            while b.t<.03:b.step(1e-6)
            s.near(-b.torque(),short_iq(j,j['speed'])[1]*j['kt'],.01)
    def test_short_creep(s):                       # terminal speed ~ load/b, corrected for L
        b=Bridge(J['H'],0.,0.,mode='short')
        while b.t<.3:b.step(2e-6)
        s.near(b.w,17.28/short_damping(J['H']),.01)
    def test_drop(s):                              # v=a t1; x = a t1^2/2 + J v^2/2/(Tb-load)
        j=J['H'];x,t=drop(17.28,.2,0.,None,.024,28.8);v=86.4*.024
        s.near(x,.5*86.4*.024**2+.1*v*v/(28.8-17.28),.01);s.near(t,.024+.2*v/11.52,.01)
    def test_planted_fault(s):                     # wrong sign of returned power must be noticed
        r=supply_cut(J['H'],27.,12.,470e-6,hold=True);s.assertEqual(r['end'],'bus empty')
class Hand(unittest.TestCase):
    def test_small_drive_capacitor(s):             # 49 uF Everest XCR, supply open: figures quoted in README
        s.assertAlmostEqual(math.sqrt(48**2+2*.0432/49e-6),63.8,1)
        s.assertAlmostEqual(1e3*.5*49e-6*(80**2-48**2)/164.7,.61,2)
if __name__=='__main__':unittest.main()
