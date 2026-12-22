"""Separate planned motion, predicted contact, actual contact and settling."""
from tempfile import TemporaryDirectory
import subprocess
from pathlib import Path
from .test_hot import rows,match,np,unittest
from .test_feed import number,chosen
from ..lab import toe_search as search

C=r"""
#include <assert.h>
#include <math.h>
#include "reve/controller/touchdown.h"
int main(void){
    EFoot s={0};
    EArrival a={1,30,38,18.f};
    EFootPlan p={8.f,32.f,.75f,7.1f,31.5f,20.f,.0002f,.025f,400};
    EFootSample x={0,500,1,1,0.f};
    for(unsigned i=0;i<38;i++){
        x.sequence=i;
        x.compression=i*.0001f;
        assert(!e_touchdown(&s,&p,&x,&a));
        assert(!s.alarm && s.amps==(i<30?-18.f:0.f));
    }
    x.sequence=38;
    assert(!e_touchdown(&s,&p,&x,&a) && s.alarm);
    x.sequence=39;
    x.permission=0;
    assert(e_touchdown(&s,&p,&x,&a)==EL_LOSS && s.amps==0.f);
    x.permission=1;
    assert(e_touchdown(&s,&p,&x,&a)==EL_LOSS && !s.amps);
    x.sequence=0;
    for(unsigned j=0;j<6;j++){
        EFoot q={0};
        EArrival f=a;
        if(!j)f.scheduled=0;
        if(j==1)f.retract_A=NAN;
        if(j==2)f.retract_A=32.f;
        if(j==3)f.respond_tick=51;
        if(j==4)f.pull_ticks=39;
        if(j==5)f.scheduled=2;
        assert(e_touchdown(&q,&p,&x,&f)==EL_PLAN && q.amps==0.f);
    }
    return 0;
}
"""


class Sole(unittest.TestCase):
    def test_signed_pulse_stays_within_time_and_stops(self):
        with TemporaryDirectory()as folder:
            path=Path(folder)/'trial'
            subprocess.run(['/usr/bin/cc','-std=c17','-Wall','-Werror','-I',search.fl.ROOT,
                    '-x','c','-o',path,'-'],input=C,text=True,check=True)
            subprocess.run([path],check=True,timeout=3)

    def test_assumed_contact_is_more_optimistic(self):
        match('sole','sole_held','toe')
        self.assertEqual(len(rows('sole-quick')),42)
        results=rows('sole_held-cases')
        baseline=chosen(results,lot='confirmation',L='0.0')
        for spring,active,total in [(0,229,3),(0,340,3),(0,1226,2),(32,229,32),(32,340,21),(32,1226,2)]:
            paired=chosen(baseline,spring=spring,id=active,loading=160 if spring else 0)
            self.assertEqual((len(paired),number(paired,clear=1)),(32,total))
        for tag in ('missing','blank'):
            self.assertEqual(number(results,case=tag,clear=1),0)
        reports=rows('toe-cases')
        paired=chosen(reports,case='standard',spring=32,loading=160)
        self.assertEqual((len(paired),number(paired,clear=1),number(paired,impact=1)),(32,25,0))
        self.assertTrue(all(float(r['end_max_mm_s'])>=30. for r in paired if r['good']=='0'))
        self.assertLess(max(abs(float(r['difference_N']))for r in chosen(reports,case='fine')),.002)
        self.assertEqual(number(reports,case='rebound',clear=1),29)
        self.assertEqual(number(reports,case='fast',clear=1),0)

    def test_solver_energy_and_original_equations(self):
        for name in ['toe','toe_search','toe_fresh']:
            match(name)
            runs=rows(name+'-cases')
            for row in runs:
                self.assertLess(float(row['check_N']),1.e-6)
                self.assertLess(float(row['balance_shoe_J']),1.e-7)
                self.assertLess(abs(float(row['total_J'])),1.e-7)
                self.assertLess(float(row['local_J']),1.e-10)
                self.assertGreaterEqual(float(row['damper_J']),0.)
                self.assertAlmostEqual(float(row['strain_J']),.5*float(row['shoe_spring'])*
                    max(float(row['deepest']),float(row['longest']))**2,places=9)
                self.assertEqual(int(row['clear']),int(row['good'])*int(row['stable'])*(1-int(row['impact'])))

    def test_fresh_mechanism_and_speed_matter(self):
        from ..lab import leg_gain as g
        match('leg_gain','leg_gain_fresh')
        self.assertTrue(set(g.FINAL).isdisjoint(g.SELECT))
        self.assertTrue(set(g.FINAL).isdisjoint(search.FRESH))
        self.assertEqual(len(rows('leg_gain-grid')),526)
        self.assertEqual(g.GRID[229],g.t.Candidate(rate=32.,zeta=.75))
        pick=rows('leg_gain-selection')[0]
        self.assertEqual((pick['id'],pick['rate'],pick['zeta']),('10055','22.0','1.0'))
        test=rows('leg_gain_fresh-cases')
        self.assertEqual(len(test),384)
        standard=chosen(test,id=10055,case='standard',L='0.0',spring=28)
        self.assertEqual({int(t['device'])for t in standard},set(g.FINAL))
        self.assertEqual(number(standard,clear=1),64)
        self.assertLess(max(float(t['end_max_mm_s']) for t in standard),5.70)
        self.assertGreater(max(float(t['ground']) for t in standard),323.)
        self.assertEqual(number(test,id=229,clear=1),60)
        self.assertEqual(number(test,L='0.55',clear=1),64)
        self.assertEqual(number(test,spring=32,clear=1),47)
        self.assertEqual(number(test,case='lying',clear=1),64)
        self.assertEqual(number(test,case='fast',clear=1),3)
        self.assertEqual(number(test,case='fast',impact=1),60)
        for row in test:
            self.assertEqual(int(row['clear']),int(row['good'])*int(row['stable'])*(1-int(row['impact'])))
