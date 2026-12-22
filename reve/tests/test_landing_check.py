"""Leg authorization is a veto. Keep both the proof and the common-mode failures."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import gzip
import subprocess
from .test_hot import rows,match,unittest,EVIDENCE,np

C=r"""
#include <assert.h>
#include "reve/controller/land_check.h"
#include "reve/controller/rack.h"
static void checker(void){
    EYCheck s={0};
    EGIdentity p={710,1000,1,83,2000};
    assert(ey_begin(&s,&p,709,0,1)==EY_GRANT);
    assert(ey_begin(&s,&p,710,1,1)==EY_GRANT);
    p.duration=32000;
    assert(ey_begin(&s,&p,709,1,1)==EY_GRANT);
    p.duration=2000;
    assert(!ey_begin(&s,&p,709,1,1));
    EYRead r={0};
    r.independent_ok=1;
    assert(ey_reject(&s,&r)==EY_GRANT);
    assert(ey_reject(&s,0)==EY_GRANT);
    assert(!ey_begin(&s,&p,709,1,1));
    r.independent_ok=0;
    assert(ey_reject(&s,&r)==EY_FAULT);
    assert(ey_agree(1002,1000,20000) && !ey_agree(1003,1000,20000));
    assert(!ey_agree(-1,0,20000) && !ey_agree(31501,31500,31500));
    assert(ey_round(-9,5)==-2 && ey_round(-2,5)==0 && ey_round(2,5)==0);
    assert(ey_round(9806650LL*280,249000)==11028);
}
static void optical(void){
    EXRack x={0};
    assert(!ex_compare(&x,0,1,16383,0,350,160));
    assert(!ex_compare(&x,1,1,0,0,350,160));
    assert(!ex_compare(&x,2,1,0,1,350,160));
    assert(ex_compare(&x,3,1,0,3,350,160)==EX_MOTION);
    assert(ex_compare(&x,4,1,200,2,350,160)==EX_MOTION);
    EXRack y={0};
    assert(!ex_compare(&y,0,1,42,0,350,240));
    assert(ex_compare(&y,1,1,42,3,350,240)==EX_JUMP);
    EXRack z={0};
    assert(!ex_compare(&z,0,1,1,0,250,160));
    assert(ex_compare(&z,1,1,1,0,500,160)==EX_STATE);
    EXRack idle={0};
    for(unsigned j=0;j<8000;j++)assert(!ex_compare(&idle,j,1,1,0,500,280));
}
int main(void){checker();optical();return 0;}
"""


class LandingVeto(unittest.TestCase):
    def test_fixed_profiles_are_bounded_and_latched(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'guard'
            subprocess.run(['/usr/bin/cc','-std=c17','-Wall','-Werror','-I',EVIDENCE.parents[1],
                        '-x','c','-o',path,'-'],input=C,text=True,check=True)
            subprocess.run([path],timeout=3,check=True)

    def test_scope_and_failures(self):
        match('land_check')
        table={r['change']:r for r in rows('land_check-summary')}
        self.assertEqual(sum(int(r['sequences'])for r in table.values()),5317262)
        self.assertEqual(len(table),25)
        self.assertEqual(table['normal']['clear'],'32')
        self.assertEqual(table['normal']['max_shaped_error'],'1')
        self.assertEqual(table['normal']['any_alarm'],'0')
        for condition in 'feed shaped profile reversed early cache missing retag old late time stop damaged'.split():
            self.assertEqual(table[condition]['rejected'],'32')
        for condition in ['both','shared','power']:
            self.assertEqual(table[condition]['no_alarm_failed'],'32')
        self.assertEqual(table['arrival']['no_alarm_failed'],'30')
        self.assertEqual(table['freeze']['dual'],'32')
        self.assertEqual(table['creep']['dual'],'1')

    def test_host_prediction_lower_bound_and_renewal(self):
        values={}
        with gzip.open(EVIDENCE/'land_check-signals.csv.gz','rt')as stream:
            for r in csv.DictReader(stream):
                if r['change']=='normal' and r['frame']=='432':
                    values[int(r['index'])]=int(r['issued'])
        self.assertEqual(len(values),32)
        self.assertEqual(min(values.values()),values[13368])
        self.assertEqual(max(values.values()),values[13384])
        self.assertEqual((values[13384]-values[13368])/2,9088)
        for r in rows('land_check-cases'):
            if r['change'] in ('missing','late','retag'):
                self.assertEqual(r['first'],'320')
            if r['change']=='shaped':
                self.assertEqual((r['reason'],r['first']),('32','4203'))

    def test_strip_lead_and_unrelated_overtravel(self):
        match('rack')
        match('rack_fresh')
        self.assertEqual(len(rows('rack-summary')),32)
        results={r['variant']:r for r in rows('rack_fresh-summary')}
        ordinary=results['base']
        self.assertEqual([int(ordinary[k])for k in
            'pitch extra n false alarm angle covers min_us travel stroke vane'.split()],
            [250,240,224,0,160,156,156,450,128,130,0])
        self.assertEqual(results['silent']['alarm'],'0')
        self.assertEqual(results['skew']['false'],'155')
        self.assertLess(float(results['skew']['min_gap']),0)
        self.assertEqual(results['delay']['miss'],'2')
        with gzip.open(EVIDENCE/'rack_fresh-cases.csv.gz','rt')as stream:
            data=[r for r in csv.DictReader(stream)if r['variant']=='base']
        for r in data:
            when,stroke,alarm=map(int,(r['freeze'],r['stroke'],r['stamp']))
            if when>0:
                self.assertGreaterEqual(alarm,when)
                if stroke>=0:
                    self.assertLess(alarm+1,stroke)
            else:
                self.assertEqual(alarm,-1)
                if stroke>=0:self.assertEqual(when,-1)

    def test_carry_the_three_masses_through_a_real_cut(self):
        match('rack_stop','rack_budget','rack_budget_fresh')
        data={r['action']:r for r in rows('rack_stop-summary')}
        self.assertEqual(data['bare']['over'],'160')
        self.assertEqual(data['quick']['captured'],'148')
        self.assertEqual(data['firm']['impact'],'63')
        self.assertEqual(data['delayed']['clear'],'4')
        proposal=rows('rack_budget-summary')
        self.assertEqual(len(proposal),42)
        self.assertEqual((proposal[0]['stiffness'],proposal[0]['damping']),('5500','340'))
        cases=rows('rack_budget_fresh-cases')
        self.assertEqual(len(cases),2720)
        self.assertEqual({int(x['index'])for x in cases},set(range(13640,13672)))
        for x in cases:
            self.assertEqual(int(x['cut']),int(x['when'])+1)
            self.assertLess(float(x['check_el']),1.e-8)
            self.assertLess(float(x['check_mech']),1.e-7)
            if int(x['stop']) or not int(x['room']):self.assertFalse(int(x['captured']))
            if int(x['impact']):self.assertFalse(int(x['clear']))
        table={r['action']:r for r in rows('rack_budget_fresh-summary')}
        for name,expected in [('wait5',160),('wait10',159),('wait30',17),('corner110_80_10',111)]:
            self.assertEqual(int(table[name]['captured']),expected)
        ref={(x['index'],x['freeze']):x for x in cases if x['action']=='fine10'}
        for r in cases:
            if r['action']!='wait10':continue
            check=ref[r['index'],r['freeze']]
            for key in ('stop','clear','captured'):self.assertEqual(r[key],check[key])
            for key,limit in [('dc_V',.006),('peak_mm',.00012),('peak_N',.0013)]:
                self.assertLess(abs(float(r[key])-float(check[key])),limit)

    def test_worst_observer_work_includes_both_packets(self):
        match('veto_time')
        data=rows('veto_time-summary')
        for cpu in ('m4','m7'):
            relevant=[r for r in data if r['cpu']==cpu]
            self.assertEqual(sum(int(r['n'])for r in relevant),3762)
            worst=max(relevant,key=lambda row:int(row['charged']))
            self.assertEqual(worst['path'],'joint')
            self.assertEqual(int(worst['minimum_MHz']),127)
            self.assertLess(float(worst['room_80_us']),0.)
            self.assertGreater(float(worst['room_160_us']),8.)
            for r in relevant:
                self.assertEqual(int(r['charged']),(6*int(r['busy'])+4)//5+160)
                self.assertAlmostEqual(float(r['room_160_us']),40.-int(r['charged'])/160)
