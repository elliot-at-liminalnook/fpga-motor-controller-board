"""Network envelopes, full-device schedules, clock disagreement and unavailable evidence."""
import struct
import zlib
from .test_hot import rows,match,np,unittest
from .test_feed import chosen
from ..lab import regions as r,array_test as ar,time_evidence as te
from ..controller import status


class Network(unittest.TestCase):
    def test_control_schedule_invariant(self):
        match('regions')
        trials=rows('regions-all')
        self.assertEqual((len(trials),len(rows('regions-unsupported'))),(2832,128))
        full=chosen(trials,log='flood')
        for w in full:
            base,=chosen(trials,topology=w['topology'],axes=w['axes'],g=w['g'],
                         scenario=w['scenario'],log='off')
            self.assertEqual([base[k]for k in ('accepted','earliest','state')],
                             [w[k]for k in ('accepted','earliest','state')])
            self.assertEqual(int(w['discarded']),int(w['axes'])*(8-int(w['fits'])))
        for group in (1,2,4,8):
            for net in ('fd5','star1000','pipe1','pipe2'):
                size=8 if net.startswith('pipe') else 0
                if group==size:
                    with self.assertRaises(ValueError):r.arrangement(net,48,group,'raw',r.BASE)
                    continue
                base,ports=r.arrangement(net,48,group,'off',r.BASE)
                top,again=r.arrangement(net,48,group,'flood',r.BASE)
                self.assertEqual(ports,again)
                self.assertEqual(base['state'],top['state'])

    def test_independent_duration(self):
        # trunk (1 Gbit/s), last hop (100 Mbit/s), serial lanes
        for g in (1,2,4,8):
            size=128+166+70+16+48*g
            tx=size*8*(48//g)
            last=size*80+2*800+4000
            one=(52*8000000+10499)//10500+3000
            a,b=r.arrangement('star1000',48,g,'raw',r.BASE)
            self.assertEqual(a['accepted'],20000+tx+last+12000+g*one+25000)
            self.assertEqual([z['finish_ns']for z in b],
                 [a['accepted']-(g-1-i%g)*one for i in range(48)])
            self.assertEqual(a['state'],40000+2*(tx+last+12000)+g*one)
        p,_=r.arrangement('pipe1',48,4,'raw',r.BASE)
        self.assertEqual(p['buffer'],2400)
        self.assertEqual(p['shift'],1140800)
        self.assertLessEqual(p['complete'],r.MS)
        for proto,expected in [('fd5',1001200),('fd5b',962800)]:
            self.assertEqual(r.arrangement(proto,48,2,'small',r.BASE)[0]['complete'],expected)

    def test_status_identifies_channel_and_source(self):
        a=rows('array-messages')
        self.assertEqual(len(a),1440)
        for v in a:
            n=int(v['epoch']);i=int(v['axis'])
            identity=dict(axis=i,profile=i%6+1,session=ar.SESSION+i,epoch=n+1)
            packet=bytes.fromhex(v['state'])
            d=status.decode(packet,**identity)
            self.assertEqual(d.channel,status.OBSERVATIONS[i%4])
            self.assertEqual(d.aperture_ns,int(v['when']))
            self.assertEqual(d.measurement_age_us,3*i if i%4 else None)
        for k in identity:
            with self.assertRaises(ValueError):status.decode(packet,**{**identity,k:identity[k]+1})
        for i in range(48*8):
            bad=bytearray(packet);bad[i//8]^=1<<(i%8)
            with self.assertRaises(ValueError):status.decode(bytes(bad),**identity)
        for i,b in [(0,0x21),(2,8+4),(2,16),(2,3),(2,64),(32,7),(40,0)]:
            bad=bytearray(packet[:44])
            bad[i]=b
            with self.assertRaises(ValueError):
                status.decode(bytes(bad)+struct.pack('<I',zlib.crc32(bad)),**identity)

    def test_both_authorities_applied_real_steps(self):
        match('array')
        for n in (24,48):
            seq=chosen(rows('array-units'),axes=n,test='paced')
            self.assertEqual(len(seq),n)
            self.assertEqual(sum(int(r['applied'])for r in seq),11000000*n)
            self.assertTrue(all(int(v['wraps'])>100 and int(v['worst_ps'])<=1300000
                                and int(v['accepted_us'])<=945 for v in seq))
        a=rows('array-spread')
        self.assertEqual(len(a),64)
        for r in a:
            for k in ('max_ps','over'):
                self.assertEqual(int(r[k])>(5000000 if k=='max_ps' else 0),
                                 r['test']=='undetected')


class Bounds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine,_=te.engine()

    def test_check_uncertain_intervals_against_integer_definition(self):
        a,_,_,_,_=te.simulate('challenge',10598,'ramp_queue')
        records,codes=te.predict(self.engine,a,False)
        for row,r,code in zip(a,records,codes,strict=True):
            _,_,future,turn,errors,spread,ppm,d,u,tx,rx,p=map(int,row)
            bottom=rx+u-errors
            top=tx-d+errors-((-turn*ppm)//10**6)
            total=spread-((-future*ppm)//10**6)
            self.assertEqual(list(r),[(top+bottom)//2,(top-bottom+1)//2+total,
                                        max(abs(p-i)for i in (top,bottom))+total])
            self.assertEqual(code,4 if r[1]>1200 else 8 if r[2]>1200 else 0)

    def test_empty_intersection_or_damaged_epoch(self):
        a,_,_,_,_=te.simulate('challenge',10599,'reserved')
        for k in range(12):
            x=a.copy()
            x[5,k]=-2**31 if k!=0 else 0
            _,codes=te.predict(self.engine,x,True)
            self.assertEqual(codes[5],1)
        x=a.copy();x[5,9:]+=55000
        self.assertFalse(te.predict(self.engine,x,False)[1][5])
        self.assertEqual(te.predict(self.engine,x,True)[1][5],2)

    def test_true_deviations_and_preserved_common_fault(self):
        match('dates')
        seq=chosen(rows('dates-choices'),lot='confirmation')
        for k in te.CONDITIONS:
            block=chosen(seq,case=k,policy='recent')
            self.assertEqual(len(block),48)
            if k not in te.BROKEN:self.assertTrue(all(v['wrong']=='0' for v in block))
            if k=='ramp':
                self.assertTrue(all(0<int(v['first_reject'])<int(v['raw_first'])for v in block))
            if k in ('hidden_fast','silent_counter','shared'):
                self.assertTrue(all(int(v['wrong'])>0 for v in block))
        self.assertEqual(sum(int(v['refused'])for v in
                         chosen(seq,case='one',policy='recent_center')),0)
