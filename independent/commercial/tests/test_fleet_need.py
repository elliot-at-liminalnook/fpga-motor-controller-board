"""Hand checks of the robot model behind docs/independent-commercial/FLEET.md."""
import json, math, unittest
import numpy as np
from independent.commercial.studies.fleet.robot import *
from independent.commercial.studies.fleet.need import STIFF, FINE, max_damping, HERE
class Need(unittest.TestCase):
    def test_standing_robot_weighs_what_it_should(self):
        r=run(LEGS,T_end=1.); f=r['f'][-2000:,:,1].sum(1).mean(); self.assertAlmostEqual(f,(6.12+4*(.634+.064))*9.81,delta=.01*f)
    def test_landing_speed_is_sqrt_2gh(self):
        r=run(LEGS,drop_h=.2,rec_dt=1e-4,T_end=.4); i=int(np.argmax(r['f'][:,:,1].sum(1)>1)); v=-(r['body'][i,1]-r['body'][i-20,1])/(20e-4*1.)
        self.assertAlmostEqual(v,math.sqrt(2*9.81*.2),delta=.03*v)
    def test_skew_force_is_stiffness_x_speed_x_skew(self):
        k=dict(**STIFF,**FINE,lead=0,rot=0.); base=run(GRASP,**k); p=[]
        for s in (5e-6,1e-4): p.append(np.linalg.norm(internal(run(GRASP,**k,skew=s)['f'])-internal(base['f']),axis=2).max())
        self.assertAlmostEqual(p[1]/p[0],20,delta=1.)                                   # proportional to skew
        K=json.loads((HERE/'results/need.json').read_text())['rigid_limit']['planned_motion'][1]; lo,hi=K['limb_tip_stiffness_n_m']
        v=2*math.pi*1.06*.15; k_eff=p[1]/(v*1e-4)                                       # two limbs in series: half of one, between soft and stiff axes
        self.assertGreater(k_eff,lo/2); self.assertLess(k_eff,hi/2)
    def test_known_skew_can_be_corrected(self):
        k=dict(**FINE,lead=1); b=run(GRASP,**k); self.assertLess(grasp_error(run(GRASP,**k,skew=3e-4),b)['rms_n'],.02*.208)
    def test_velocity_hold_needs_centred_torque(self):
        """Failure seen: exact position with stale torque and speed was worse than holding everything."""
        ref=run(GRASP,**IDEAL_HOST); e=lambda **k: grasp_error(run(GRASP,rate=250,**k),ref)['rms_n']
        self.assertGreater(e(lead=1,extrap=1),3*e(lead=2,extrap=1))
    def test_host_damping_limit_against_hand_formula(self):
        J=63e-6*81
        for rate in (250,500,1000):
            hand=J*math.pi/2/(1.5/rate+1/(2*math.pi*1000)); self.assertAlmostEqual(max_damping(rate,1/rate,J)/hand,1,delta=.05)
    def test_feet_side_by_side_do_not_make_huge_forces(self):
        """Failure seen: with only same-side feet down, the balance split divided by about zero and asked for 10 kN."""
        for s in range(3): self.assertLess(run(LEGS,closed=2,push_n=60.,push_t0=.3,push_dt=.1,rate=500,delay=.002,jitter=4e-4,seed=s,**ENCODER)['f'].max(),90.)
    def test_apply_table_equals_plain_delay(self):
        a=run(GRASP,rate=500,lead=2,delay=1e-3); b=run(GRASP,rate=500,lead=2,apply=np.full((7,12),1e-3)); self.assertLess(grasp_error(a,b)['peak_n'],1e-9)
        c=run(GRASP,rate=500,lead=2,apply=np.where(np.arange(84).reshape(7,12)%11==0,np.nan,1e-3)); self.assertGreater(grasp_error(a,c)['peak_n'],1e-3)
    def test_vendor_firmware_probe(self):
        rows=[json.loads(x) for x in (HERE/'results/probe.jsonl').read_text().splitlines()]
        q=[r for r in rows if r['kind']=='broadcast_query']; self.assertGreaterEqual(len(q),3)
        self.assertTrue(all(x['query_to_reply_us']['max']<600 for x in q))
    def test_friction_is_a_share_of_calculated_torque(self):
        """Failure seen: the published 8.8 % of calculated motor-side torque was applied to the torque leaving the gear."""
        out=8.64; calculated=(out+.37)/(1-.088); loss=calculated-out; self.assertAlmostEqual(loss,1.239,delta=.001)
        self.assertAlmostEqual(FRICTION['fric0']+FRICTION['fric1']*out,loss,delta=1e-9); self.assertGreater(loss-(.37+.088*out),.1)
    def test_document_quotes_the_stored_planetary_results(self):
        doc=(HERE.parents[3]/'docs/independent-commercial/FLEET.md').read_text(); r=json.loads((HERE/'results/need.json').read_text()); a=json.loads((HERE/'results/arch.json').read_text())
        n=lambda k: r[k]['joint_errors']['all_planetary']['rms_n']; self.assertIn(f"encoder | {n('grasp_2_limbs_soft'):.2f} N | {n('grasp_2_limbs_stiff'):.1f} N |",doc)
        f=r['faults']; g=lambda k,L=4: f'{f[f"{L}_limbs"][k]["peak_internal_n"]:.0f} N'
        for text in (f"was {g('no_fault')} with no fault",f"50 ms, drives keep their last speed | {g('host_pause_50ms_drive_keeps_moving')}",f"100 ms, drives keep their last speed | {g('host_pause_100ms_drive_keeps_moving')}",f"current plan | {g('host_pause_100ms_drive_holds_after_20ms')}",
            f"over 50 ms | {g('host_pause_100ms_holds_then_host_restarts_over_50ms')}",f"others carry on | {g('limb_bus_dead_holds_after_20ms_others_carry_on')} ({g('limb_bus_dead_holds_after_20ms_others_carry_on',8)} with 8",f"within 10 ms | {g('limb_bus_dead_holds_after_20ms_others_stop_after_10ms')} (",f"others carry on | {g('limb_unpowered_others_carry_on')} |"): self.assertIn(text,doc)
        t={x['name']:x for x in a['legs']}; k='24 axes, 4 USB adapters, 6 drives each, '; L='landing_planetary_joint_'
        for text,v in (('250 Hz | 7.3° | ',t[k+'250 Hz'][L+'springs_in_drive']),('500 Hz | 6.4° | ',t[k+'500 Hz'][L+'springs_in_drive']),('stiffness | 8.7° | ',t[k+'500 Hz'][L+'all_in_host']),('Perfect | 5.8° | ',t['perfect link, landing, planetary_joint'])): self.assertIn(f"{text}{v['tilt_deg']:.1f}°",doc)
        w=max(v['planetary']['with_link_rms_n']/v['planetary']['joints_only_rms_n'] for c in a['cases'] for v in c['feel'].values()); self.assertLess(w,1.01)
if __name__=='__main__': unittest.main()
