"""Bought parts and jobs for the gearing study. SI units, PEAK phase amperes, phase-to-neutral R and L.

Every row says where it came from. 'est' lists what is OUR estimate. Label key: doc = documented by vendor,
meas = published measurement, fit = drive maker's own dynamometer fit, est = estimate.
PIN2 = e77d0b55911ec8ecc0bdb2764d9eac2b570b7374, accessed 2026-12-21.
"""
from math import inf, sqrt

KV = 60/(2*3.141592653589793)*1.5/sqrt(3)            # N.m per peak A = 8.27 / (rpm per volt)


def j_rule(mass, od_m, k=.30):
    """Rotor inertia of an outrunner when nobody publishes it: k * mass * radius^2.
    k is 0.43 (MAD8318), 0.29 (mj5208), 0.25 (be8108), 0.26 (T-Motor U8, measured), so 0.25 to 0.43."""
    return k*mass*(od_m/2)**2


# sat: ('log', cutoff_A, scale, torque) mjbots fit | ('half', I_h) torque = kt I / (1 + (I/I_h)^2)
# imax: end of the maker's short rating or of the measured data. rth: K/W still air. d0,d1: iron drag N.m, N.m/Hz
def m(name, kt, r, ld, lq, pp, j, mass, usd, sat, imax, rth, frameless=False, d0=None, d1=None, src='', est=''):
    d0 = .1272*mass/.646 if d0 is None else d0       # iron drag scaled by mass from the MAD8318 fit (estimate)
    d1 = .001829*mass/.646 if d1 is None else d1
    return dict(name=name, kt=kt, r=r, ld=ld, lq=lq, pp=pp, j=j, mass=mass, usd=usd, sat=sat, imax=imax, rth=rth,
                frameless=frameless, d0=d0, d1=d1, src=src, est=est)


def rth_rule(mass):
    """Still-air heat path scaled by surface from the measured MAD8318: 1.516 K/W at 0.646 kg.
    Check: be8108 rule 3.0 vs 2.74 measured, mj5208 3.4 vs 4.55 measured."""
    return 1.516*(.646/mass)**(2/3)


MP = 'vendor/moteus docs/mpat.html at dfd74db6 (fit)'
OD = 'PIN2:reve/reference/motors.psv, ODrive tables (doc)'
CM = 'PIN2:revc/reference/motors.csv, CubeMars PDFs (doc)'
MOTORS = {x['name']: x for x in [
    m('MAD8318', 8.3/120, .0208, 6.08e-6, 19.2e-6, 21, 5.85e-4, .646, 198, ('log', 31.07, .004214, 12.087), 100, 1.516,
      d0=.1272, d1=.001829, src=MP, est='imax 100 A: we found no maker current limit'),
    m('M8325s', .083, .024, 9.9e-6, 9.9e-6, 20, j_rule(.840, .092), .840, 149, ('half', 258), 80, rth_rule(.84),
      src=OD+'; diameter 92 mm shop.odriverobotics.com/products/m8325s (search index)',
      est='rotor inertia, saturation from torque per stator volume, heat path'),
    m('D6374', .055, .039, 24e-6, 24e-6, 7, j_rule(.95, .063), .95, 119, ('half', 180), 90, rth_rule(.95), src=OD,
      est='mass 0.95 kg from a shipping list, inertia, saturation (20 % at the 3 s rating), heat path'),
    m('D5065', .031, .039, 16e-6, 16e-6, 7, j_rule(.42, .050), .42, 89, ('half', 170), 85, rth_rule(.42), src=OD,
      est='mass, inertia, saturation, heat path'),
    m('N3401', .095, .059, 140e-6, 140e-6, 4, 2.4e-4, 4.0, 249, ('half', 80), 40, rth_rule(4.), src=OD,
      est='inertia, saturation, heat path'),
    m('U8Lite', .0802, .0826, 14.2e-6, 45.6e-6, 21, 1.2e-4, .238, 270, ('half', 97), 50, rth_rule(.238),
      src='external/motors/results.json u8 (meas); inertia of the U8, Lee, Pan and Rouse 2019 quoted by arXiv 2202.12365',
      est='price, heat path'),
    m('be8108', 8.3/135, .0910, 35.0e-6, 53.2e-6, 21, 1.10e-4, .230, 100, ('log', 20.50, .04212, 1.0255), 57.83, 2.74,
      d0=.0300, d1=.000691, src=MP, est='price'),
    m('mj5208', 8.3/304, .047, 26e-6, 45.8e-6, 7, 5.6e-5, .192, 74, ('log', 22.5, .02494, .6638), 57.83, 4.55,
      d0=.01289, d1=.0001469, src=MP),
    m('RI80', KV/75, .165, 255e-6, 255e-6, 8, 212.49e-7, .411, 132.9, ('half', 90), 4.1/(KV/75)*1.25, rth_rule(.411), True,
      src=CM, est='saturation 20 % at printed peak torque, heat path'),
    m('RI100', KV/105, .063, 183e-6, 183e-6, 14, 215.5e-7, .500, 148.9, ('half', 157), 4.95/(KV/105)*1.25, rth_rule(.5), True,
      src=CM, est='as RI80'),
    m('RI85-PH', KV/85, .0693, 120e-6, 120e-6, 14, 652e-7, .411, 147.9, ('half', 128), 5/(KV/85)*1.25, rth_rule(.411), True,
      src=CM, est='as RI80; terminal convention unclear, taken between leads'),
    m('RI115-PH', KV/40, .067, 122e-6, 122e-6, 20, 3461e-7, 1.108, 199.9, ('half', 193), 16/(KV/40)*1.25, rth_rule(1.108), True,
      src=CM, est='as RI85-PH'),
    # Two motors that can use more current than any small bought drive gives: a real challenge for the bought pool.
    # The maker's 180 s figure is not defined as battery or phase current. Taken as peak phase, the lowest reading.
    m('U13II', KV/130, .009, 5.4e-6, 5.4e-6, 21, j_rule(.990, .100), .990, 379.9, ('half', 397), 118, rth_rule(.99),
      src='ligpower.com U13-v2-KV130 page: 18 mohm, 990 g, 100 mm, 36N42P, 118 A 180 s, USD 379.90 (doc)',
      est='inertia, inductance (0.6 ms time constant), saturation by torque per mass as M8325s, heat path, resistance taken between leads'),
    m('U15II', KV/80, .0085, 5.1e-6, 5.1e-6, 21, j_rule(1.740, .1475), 1.740, 689.9, ('half', 429), 143, rth_rule(1.74),
      src='store.tmotor.com goods-731 page: 17 mohm, 1740 g, 147.5 mm, 36N42P, 143 A 180 s, USD 689.90 (doc)', est='as U13II'),
]}

# Gears. load: extra motor torque per N.m of load, fix: N.m at the output, idle: N.m at the input.
FRAME = dict(kind='frame', load=.0965, fix=.4057, idle=0., j1=1e-5, mass=.45, usd=200, k=1614., play=.00576, peak=inf,
             src='friction AK80-9 (meas, arXiv 2110.01562)',
             est='a planetary stage built into the robot: mass, price, inertia and strength are guesses. NOT a catalog part')
_ple = 'Neugart PLE catalog pp. 20-21, docs/datasheets/revc/ple.pdf (doc). '
_e = 'price: quote only, used units EUR 88-99'
def ple(n, size, rated, peak, stop, stages):
    big = size == 80
    return dict(kind=f'PLE0{size}', load=.031 if stages == 2 else .0204, fix=0., idle=(.18 if big else .10),
                j1=(.4e-4 if big else .1e-4), mass=(2.6 if stages == 2 else 2.1) if big else (1.05 if stages == 2 else .9),
                usd=400 if big else 300, k=(8.8 if big else 2.5)*3437.7, play=(.0026 if big else .0035 if stages == 2 else .0029),
                rated=rated, peak=peak, stop=stop, n=n, src=_ple, est=_e)
# rated: cyclic torque p. 21, peak: maximum torque p. 21, stop: emergency stop torque, permitted 1000 times, p. 23
PLE = [ple(4, 60, 38, 60, 80, 1), ple(5, 60, 40, 61, 80, 1), ple(9, 60, 44, 70, 88, 2), ple(12, 60, 44, 65, 88, 2), ple(15, 60, 44, 70, 88, 2),
       ple(16, 60, 44, 65, 88, 2), ple(20, 60, 44, 65, 88, 2), ple(7, 80, 65, 104, 178, 1), ple(8, 80, 50, 80, 190, 1)]

# Drives. mod: usable share of the battery voltage, line to line; 0.90 is our headroom unless the maker prints less.
# hot: cut from the maker's 25 C current rating to 40 C air, sqrt((85-40)/(85-25)) with an 85 C board (estimate).
HOT = .866
# Drives. kind 'heat' uses capacity.csv, 'rating' uses the maker's continuous figure times 0.71 at a standstill.
DR = 'PIN2:reve/reference/drives.csv (doc)'
DRIVES = [
    dict(name='moteus-c1', kind='heat', cooling='heatspreader', vmax=48, peak=20, usd=69+10, mass=.03, r=.0163, src=DR),
    dict(name='moteus-n1', kind='heat', cooling='heatspreader', vmax=54, peak=100, usd=149+10, mass=.04, r=.005, src=DR),
    dict(name='moteus-n1 fan', kind='heat', cooling='fan_5v', vmax=54, peak=100, usd=149+29, mass=.05, r=.005, src=DR),
    dict(name='moteus-x1', kind='heat', cooling='heatspreader', vmax=54, peak=120, usd=175+10, mass=.06, r=.003, src=DR),
    dict(name='moteus-x1 fan', kind='heat', cooling='fan_12v', vmax=54, peak=120, usd=175+32, mass=.08, r=.003, src=DR),
    dict(name='ODrive S1', kind='rating', cont=40*HOT, vmax=50.5, peak=80, usd=149+12, mass=.08, r=.004, mod=.78,
         src=DR+'; peak falls 80 A at 36 V to 40 A at 51 V; s1-datasheet: 40 A on a plate at 25 C, 78 % maximum modulation'),
    dict(name='ODrive Pro', kind='rating', cont=70*HOT, vmax=58, peak=100, usd=229+40, mass=.12, r=.003, src=DR+'; pro-datasheet: 99 % maximum modulation'),
    dict(name='Everest XCR', kind='rating', cont=45, vmax=80, peak=60, usd=797.9, mass=.10, r=.003, src='market.csv (doc), crest amperes, case below 60 C'),
    dict(name='VESC 75/300', kind='rating', cont=100, vmax=67, peak=300, usd=300*1.35, mass=.5, r=.001,
         src='trampaboards.com p-25831 (doc): 300 A, battery peaks up to 67 V, GBP 300 before tax',
         est='continuous 100 A, mass, resistance, exchange rate: the maker page prints none of them'),
]
CUSTOM = dict(name='Revision E board', kind='rating', cont=30/.71, vmax=51, peak=60, usd=99.22, mass=.08, r=.007, custom=True,
              src='30 A standing, 60 A peak goal; 51 V ceiling is our reading of its goal, not a test; USD 99.22 marginal card, architecture/audit.json (est)')
IDEAL = dict(name='free perfect stage', kind='rating', cont=1e4, vmax=60, peak=1e4, usd=0., mass=0., r=0., custom=True,
             src='upper bound: unlimited current, no heat, no mass, no price')

# Integrated actuators, output-side numbers. stall: N.m held for ever locked. curve: (s at locked torque).
RS = 'RobStride RS series specification 2026-12-08 (doc), data/raw/gearing/rsspec.pdf'
DM = 'Damiao selection guide 2025 pp. 18, 20 (doc), data/raw/gearing/damiao2025.pdf'
UNITS = [
    dict(name='RobStride 04', n=9, kt=2.1/sqrt(2), r=.08, l=.1055e-3, pp=21, j=.04, j_hi=.04*3.4, mass=1.510, usd=255, stall=28.5, turn=40, peak=120, cells=(12, 13), src=RS,
         est='j_hi applies the 3.1 to 3.7 times excess seen on the RS03'),
    dict(name='RobStride 03', n=9, kt=2.36/sqrt(2), r=.195, l=.1375e-3, pp=21, j=.02, j_hi=.0735, mass=.928, usd=225, stall=13, turn=21, peak=60, cells=(12, 13), src=RS+'; j_hi ActuBench 0.0735, bello-stack 0.0629 (meas by others, unreviewed)'),
    dict(name='RobStride 06', n=9, kt=1.1/sqrt(2), r=.115, l=.0825e-3, pp=14, j=.012, j_hi=.0203, mass=.615, usd=0, stall=None, turn=11, peak=36, cells=(12, 13), src=RS),
    dict(name='RobStride 02', n=7.75, kt=1.22/sqrt(2), r=.275, l=.243e-3, pp=14, j=.0042, j_hi=.0042*3.4, mass=.418, usd=145, stall=6, turn=7, peak=17, cells=(12, 13), src=RS),
    dict(name='Damiao J10010L', n=10, kt=40/23.5, r=.055, l=42.5e-6, pp=21, j=None, j_hi=None, mass=1.375, usd=230, stall=None, turn=40, peak=120, cells=(10, 11), src=DM+'; USD 230 aifitlab.com (search index)',
         est='kt from printed rated torque over rated current'),
    dict(name='Damiao J8009P', n=9, kt=20/18.6, r=.0725, l=40e-6, pp=21, j=None, j_hi=None, mass=.921, usd=395, stall=None, turn=20, peak=40, cells=(10, 11), src=DM+'; USD 395 aifitlab.com (search index)', est='as J10010L'),
    dict(name='CubeMars AK10-9', n=9, kt=KV/60*9*.9, r=.124, l=106e-6, pp=21, j=1002e-7*81, j_hi=1002e-7*81*3.4, mass=.940, usd=798.9, stall=None, turn=18, peak=53, cells=(12, 13), src=CM),
]

# Jobs at the pin: revb/profiles.json H and arm. Load inertia is the 90 % that is not rotor (docs/rev-c/MOTION.md).
JOBS = {'leg': dict(hold=17.28, peak=34.56, w=12., acc=100., jl=.18),
        'arm': dict(hold=3.2, peak=9.6, w=5., acc=50., jl=.045)}
CELLS = (7, 9, 10, 12, 13)            # "24 V" = 7, "36 V" = 9 or 10, "48 V" = 12 or 13 lithium cells in series
