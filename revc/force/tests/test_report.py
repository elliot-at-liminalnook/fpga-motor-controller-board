"""Check the owner's actual replay bytes, metadata and physical units."""
from base64 import b64encode
from copy import deepcopy
import json
import unittest
import numpy as np

from revc.held import digest,Mismatch,data_hash
from .. import GF,EVIDENCE,report as r,check_report as site,replays as p


class Format(unittest.TestCase):
    def test_repeating_signed_and_large_changes(self):
        rng=np.random.default_rng(1938)
        for v in (np.zeros(1),np.ones(1),np.zeros(20000),np.arange(16000)%5,
                  rng.integers(-2**42,2**42,10000),
                  [0,2,-5,-5,-5,2**42,2**42,1,1,1,1,-2**42,0,0,0]):
            a=np.asarray(v,dtype="<i8")
            np.testing.assert_array_equal(p.expand(p.compress(a),len(a)),a)
        for n,stream in [(2,[0]),(2,[0,0]),(2,[0,3]),(7,[0,6]),
                         (1,[128]),(1,[255]*8+[1]),(1,[7,7])]:
            with self.assertRaises(Mismatch):
                p.expand(b64encode(bytes(stream)).decode(),n)

    def test_bad_data_never_shows_as_a_force(self):
        for v in ("Inf","nan","-Infinity","1.e999"):
            with self.assertRaises(Mismatch):r.field(v)
        for v,result in (("nominal","nominal"),("",None),("-14",-14),("-14.005",-14.005)):
            self.assertEqual(r.field(v),result)
        src=r.BLOCKS["arm"]
        origin=dict(source=src,row=2,sha=digest(EVIDENCE/(src+".csv")))
        a=np.array([0.,.000001,.0000051,0.,-.00005])
        signals=dict(requested=1.+a,sensed=2.+a,delivered=a)
        q=p.package("case",origin,dict(at=4),signals)
        self.assertEqual(r.check_packet(q)["channels"]["delivered"]["raw"],data_hash(a.tobytes()))
        np.testing.assert_array_equal(p.expand(q["channels"]["delivered"]["data"],5),[0,0,1,0,-5])
        for change in ({"n":6},{"tick":.1},{"markers":{"at":5}},
                    {"origin":origin|{"sha":"0"*64}},{"origin":origin|{"row":1}}):
            with self.assertRaises(Mismatch):r.check_packet(q|change)
        for k,v in (("unit","N"),("scale",100),("words","1"*64),
                      ("data",q["channels"]["sensed"]["data"])):
            t=deepcopy(q)
            t["channels"]["delivered"][k]=v
            with self.assertRaises(Mismatch):r.check_packet(t)
        for bad in ([0.]*4,[np.nan]*5,[2.e9]*5):
            with self.assertRaises(Mismatch):p.package("trial",origin,{},signals|{"sensed":bad})

    def test_single_local_page(self):
        self.assertNotIn("<",r.compact({"title":"</script>"}))
        for v in ("",r.START+"{}</script>"+r.START+"{}</script>"):
            with self.assertRaises(Mismatch):r.read_back(v)
        for url in ("/etc/passwd","index.html#replay/made_up","./not_a_report.md"):
            with self.assertRaises(Mismatch):site.follow(r.PAGE,url,set())
        for tag in ('<img src="remote.png">','<iframe>','<x id="a"><y id="a">'):
            with self.assertRaises(Mismatch):site.Page().feed(tag)


class Displayed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=r.extract(False)

    def series(self,trial,field):
        ch=trial["channels"][field]
        return p.expand(ch["data"],trial["n"])/ch["scale"]

    def test_report_integrity(self):
        self.assertEqual([len(self.data[k]) for k in p.FAMILIES],[1,10,18,10,24,6])
        library,identity=r.files()
        meta=json.loads(r.RECEIPT.read_text())
        self.assertEqual(meta["page"],digest(r.PAGE))
        self.assertEqual(meta["records"],69)
        self.assertGreater(len(library),75)
        self.assertTrue(all(meta[k]==v for k,v in identity.items()))
        self.assertGreater(site.documents(),100)
        for family,packets in self.data.items():
            with self.assertRaises(Mismatch):r.checked(family,packets[:-1])
        matrix=r.conditions()
        self.assertEqual(set(matrix),{"arm","fpga"})
        for lane in matrix.values():
            self.assertEqual(len({r["index"] for r in lane}),12)
            self.assertEqual(sum(r["minimum_mm"]<18 for r in lane),7)

    def test_travel_and_gain_limits(self):
        records=r.observations()["records"]
        check={v["force_N"]:v for v in records["load_gains"] if v["variant"]=="pressure"}
        self.assertEqual(set(check),{4.,10.5,20.,31.4})
        table=[v for v in records["strong_static"] if v["profile"]=="strong" and v["force_N"] in check]
        self.assertEqual(len(table),4)
        for row in table:
            force=row["force_N"]
            x=row["cord_mm"]*.001
            # Reconstruct torque and the quadratic cable law in SI units.
            self.assertAlmostEqual(600.*x+400000.*x*x,force,places=5)
            self.assertAlmostEqual(8.*row["motor_Nm"],force*.035,places=7)
            self.assertAlmostEqual(1.5*.765*(row["motor_Nm"]/.032909)**2,row["nominal_W"],places=5)
            self.assertAlmostEqual(8.-row["cord_mm"]-.001*row["rod_um"],row["free_for_object_mm"],places=6)
            self.assertLessEqual(check[force]["completed"],check[force]["strong_ok"])
            self.assertLessEqual(check[force]["completed"],check[force]["within_travel"])
        self.assertEqual([check[f]["completed"] for f in sorted(check)],[23,14,1,0])

    def test_mechanism_and_optics_populations(self):
        data=r.observations()
        trials=data["turning"]["trials"]
        sizes=data["smaller"]["scores"]
        optics=data["smaller"]["optics"]
        self.assertEqual(len(trials),360)
        for r0 in trials:
            self.assertAlmostEqual(abs(r0["common_gf"])+abs(r0["half_gf"]),r0["individual_gf"],places=6)
        for key,grades in (("search",[19,16,11,2,0,0]),("locked",[2,2,1,0,0,0]),("live",[13,12,8,0,0,0])):
            self.assertEqual([v["complete"] for v in sizes if v["name"]==key],grades)
        for novel in (0,1):
            q=[p for p in optics if p["unseen"]==novel]
            for policy in ("nominal","low","restored","changed"):
                ids=[(x["seed"],x["index"]) for x in q if x["policy"]==policy]
                self.assertEqual(len(set(ids)),12 if novel else 24)

    def test_probe_timings_within_each_run(self):
        cases={q["name"]:q for q in self.data["probe"]}
        for key,peak,declared,force in (("fused259",.60,1.95,.15169),
                    ("original_interval9",1.25,5.05,.03699),("same_time9",1.35,6.75,.02794),
                    ("interval9",20.45,8.80,.02781)):
            case=cases[key]
            markers=case["markers"]
            self.assertAlmostEqual((markers["worst"]-markers["touch"])*case["tick"],peak)
            self.assertAlmostEqual((markers["declared"]-markers["touch"])*case["tick"],declared)
            self.assertAlmostEqual(case["origin"]["peak"],force,delta=.000005)

    def test_probe_metrics(self):
        for q in self.data["probe"]:
            m=q["markers"]
            o=q["origin"]
            y=self.series(q,"delivered")
            a=self.series(q,"low")
            b=self.series(q,"high")
            hold=slice(m["hold"],m["release"])
            self.assertEqual(m["release"]-m["hold"],1600)
            self.assertLessEqual(max(a-y),.00000551)
            self.assertLessEqual(max(y-b),.00000551)
            self.assertAlmostEqual(np.mean(y[hold]),o["hold"],delta=.0000051)
            self.assertAlmostEqual(max(b),o["peak"],delta=.00000051)
            self.assertAlmostEqual(b[m["worst"]],o["peak"],delta=.00000051)
            self.assertEqual(digest(EVIDENCE/(o["source"]+".json")),o["signal"])
            if o["passed"]:
                self.assertNotIn("trip",m)
                self.assertGreaterEqual(min(a[hold]),o["target"]*.75-.0000005)
                self.assertLessEqual(max(b[hold]),o["target"]*1.25+.0000005)
                self.assertEqual(o["missing"],0)

    def test_lift_changes_use_a_separate_twin(self):
        for q in self.data["lift"]+self.data["level"]:
            m=q["markers"]
            o=q["origin"]
            self.assertEqual(m["moving"],400)
            expected=np.zeros(q["n"])
            expected[m["loaded"]:m["loadedEnd"]]=1.
            np.testing.assert_array_equal(expected,self.series(q,"change"))
            sl=slice(m["loadedEnd"]-900,m["loadedEnd"])
            for label,signal in (("left","caused"),("right","caused_right")):
                delta=self.series(q,signal)
                self.assertAlmostEqual(np.mean(delta[sl]),o[label],delta=.00000501)
                self.assertEqual(max(np.abs(delta[:m["loaded"]])),0.)

    def test_turning_pressure_error_and_optical_fault(self):
        for q in self.data["level"]:
            markers=q["markers"]
            rise=markers["loaded"]
            fall=markers["loadedEnd"]
            asks=self.series(q,"requested")
            err=np.maximum(*[abs(self.series(q,c)-asks) for c in ("delivered","other")])
            score=max(max(err[j-900:j]) for j in (rise,fall,q["n"]))
            self.assertAlmostEqual(score,q["origin"]["absolute"],delta=.0000101)
            self.assertAlmostEqual(score,err[markers["worst"]],delta=.0000201)
            self.assertTrue(0<markers["free"]<rise<fall)
            if "unlock" in markers:
                self.assertTrue(markers["free"]<markers["unlock"]<rise)
                self.assertEqual(max(abs(self.series(q,"slide")[:markers["unlock"]])),0.)
            if q["name"]=="level_blind_flow":
                self.assertNotIn("cut",markers)
                self.assertGreater(score,.25)
                self.assertLess(markers["frozen"],markers["unlock"])

    def test_same_force_reference_and_mechanical_truth(self):
        req=np.tile(np.repeat((4.+.02*np.sin(2*np.pi*np.arange(40)/40.))/GF,10),37)
        for q in self.data["wave"]+self.data["rapid"]:
            y=self.series(q,"delivered")
            u=self.series(q,"requested")
            after=q["markers"].get("late",0)
            if after:
                np.testing.assert_allclose(u,req,rtol=0,atol=.0000051)
                self.assertEqual(after,13200)
            err=np.sqrt(np.mean((y[after:]-u[after:])**2))
            self.assertAlmostEqual(err,q["origin"]["rms"],delta=.0000101)
