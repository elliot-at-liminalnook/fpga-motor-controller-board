"""Gears for the leg joint: friction models to calculate with, and units or open designs that can be bought or made. SPDX-License-Identifier: MIT

Read 2026-12-22 unless a row says otherwise. Downloads are in data/raw/legratio (git-ignored); hashes in sources.tsv.
load: extra motor torque per N.m carried. fix: N.m at the joint. 'est' marks OUR ESTIMATE.
"""
_AK = 'AK80-9 planetary 9:1, arXiv 2110.01562: 0.37 N.m plus 8.8% of ideal torque (bench/joints.json conversion)'
KINDS = {
    'one-stage planetary': dict(load=.0965, fix=.4057, j1=1e-5, mass=.45, usd=200, src=_AK, est='mass, price'),
    'two-stage planetary': dict(load=.0965 + .0204 * 1.0965, fix=.4057 * 1.5, j1=1e-5, mass=.576, usd=100, src=_AK + '; second stage 2% more, Neugart PLE one stage 98%, two stages 97%, catalogue p. 20; mass and price: REV MAXPlanetary 3:1 + 4:1',
                                est='fixed friction 1.5 times one stage. No friction figure is published for the REV unit'),
    'cycloidal': dict(load=.111, fix=1.36, j1=5e-5, mass=.80, usd=300, src='C-QDD 10:1, arXiv 2410.16591 Table I: 1.36 N.m to back-drive while moving, 1.99 from rest; 90% mechanical efficiency of a printed one, arXiv 2504.17249 section on efficiency',
                      est='mass, price, input inertia; the two sources are different gears'),
    'planetary then belt': dict(load=1.0965 * 1.0526 - 1, fix=.4057 * 1.5, j1=2e-5, mass=.75, usd=180, src=_AK + '; belt stage taken as the rope capstan, 95% (OSTI 1340266)', est='no timing-belt efficiency found; mass, price'),
}

# What can be got at each ratio. cont, peak, stop, fail in N.m at the output; None: not published. play in mrad.
UNITS = [
    dict(name='REV MAXPlanetary, 3:1 + 4:1 cartridges', kind='two-stage planetary', ratios=(12,), usd=100, mass=.576, cont=None, peak=None, stop=None, fail=250, play=None, open='closed design; maker gives STEP, drawing and Onshape files. Licence not checked',
         src='revrobotics.com rev-25-2109 ($36, 261 g), rev-21-2101 ($32, 155 g), rev-21-2102 ($32, 133 g), shaft 27 g; docs.revrobotics.com MAXPlanetary load ratings: 4:1 fails at 270 N.m, hex socket at 250 N.m, standing load'),
    dict(name='REV MAXPlanetary, 2:1 + 4:1', kind='two-stage planetary', ratios=(8,), usd=113, mass=.562, cont=None, peak=None, stop=None, fail=250, play=None, open='as above', src='rev-21-2140 ($45, 141 g), rest as above'),
    dict(name='REV MAXPlanetary, 2:1 + 5:1', kind='two-stage planetary', ratios=(10,), usd=113, mass=.567, cont=None, peak=None, stop=None, fail=240, play=None, open='as above', src='rev-21-2103 ($32, 138 g, 5:1 fails at 240 N.m), rest as above'),
    dict(name='REV MAXPlanetary, 3:1 + 5:1', kind='two-stage planetary', ratios=(15,), usd=100, mass=.581, cont=None, peak=None, stop=None, fail=240, play=None, open='as above', src='as above'),
    dict(name='REV MAXPlanetary, 4:1 + 4:1', kind='two-stage planetary', ratios=(16,), usd=100, mass=.554, cont=None, peak=None, stop=None, fail=250, play=None, open='as above', src='as above'),
    dict(name='WCP PlanetaryX, same ratios', kind='two-stage planetary', ratios=(9, 12, 15, 16), usd=None, mass=None, cont=None, peak=None, stop=None, fail=310, play=None, open='closed design', src='docs.wcproducts.com PlanetaryX load ratings: 3:1 and 4:1 held 320 N.m, 5:1 failed at 310 N.m, standing load. Price page refused us'),
    dict(name='Neugart PLE080, one stage', kind='one-stage planetary', ratios=(5, 7, 8, 10), usd=None, mass=2.1, cont=32, peak=60, stop=200, fail=None, play=2.04, open='closed', src='docs/datasheets/revc/ple.pdf pp. 20-23, row 10:1: T2D 32, T2max 60, T2Stop 200; below 7 arcmin; price on request'),
    dict(name='Neugart PLE080, two stages', kind='two-stage planetary', ratios=(9, 12, 15, 16), usd=None, mass=2.6, cont=102, peak=192, stop=240, fail=None, play=2.62, open='closed', src='same, row 12:1: T2D 102, T2max 192, T2Stop 240; below 9 arcmin; price on request'),
    dict(name='Neugart PLE060, two stages', kind='two-stage planetary', ratios=(9, 12, 15, 16), usd=None, mass=1.05, cont=32, peak=65, stop=88, fail=None, play=3.49, open='closed', src='same, row 12:1: T2D 32, T2max 65, T2Stop 88; below 12 arcmin; price on request'),
    dict(name='StepperOnline TG90-G10', kind='one-stage planetary', ratios=(10,), usd=59.65, mass=None, cont=39, peak=78, stop=None, fail=None, play=2.91, open='closed', src='omc-stepperonline.com tg90-g10: 39 N.m permissible, 78 N.m momentary, 10 arcmin, 96%, spur, 90 mm frame, 110 mm long. Weight not found. 16:1 listed as an option, no page found'),
    dict(name='C-QDD, cycloidal', kind='cycloidal', ratios=(10,), usd=None, mass=1.40, cont=37.5, peak=89.9, stop=None, fail=None, play=2.04, open='paper only, no files found', src='arXiv 2410.16591 Table I. Discs cut by wire erosion to 2 um. Mass includes its motor'),
    dict(name='Berkeley Humanoid Lite 6512, printed cycloidal', kind='cycloidal', ratios=(15,), usd=None, mass=None, cont=None, peak=20, stop=None, fail=None, play=None, open='MIT code, CC BY-SA 4.0 other files', src='arXiv 2504.17249: loaded to 20 N.m, 319 N.m/rad. Too weak here'),
    dict(name='Urs et al., printed bilateral planetary', kind='two-stage planetary', ratios=(15,), usd=200, mass=None, cont=8.8, peak=38.2, stop=None, fail=None, play=None, open='open design; licence not checked', src='arXiv 2202.12395: 15.04:1, 8.8 N.m for ever, 15 for 20 s, 38.2 for 2 s. Too weak standing'),
    dict(name='COMPAct, planetary designer', kind='two-stage planetary', ratios=tuple(range(4, 17)), usd=None, mass=None, cont=None, peak=18, stop=None, fail=None, play=10.3, open='MIT', src='github.com/singhaman1750/COMPAct and arXiv 2510.07197: any ratio, 33 motors but not the M8325s, printed parts tested to 18 N.m, 60 to 80% efficient, 0.59 deg play, 243 N.m/rad'),
    dict(name='Two-stage belt, Open Dynamic Robot Initiative', kind='planetary then belt', ratios=(9,), usd=None, mass=None, cont=None, peak=None, stop=None, fail=None, play=None, open='BSD-3-Clause', src='github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware. Far smaller motors; a pattern to copy, not a part'),
]
BELT = dict(pitch_mm=5, width_in=1., working_N=712., modulus_lb_in=86000., src='Gates synchronous belt data summary 17611-T 3/07: 5M PowerGrip GT2, per inch of width, below 300 rpm')


def planets(ratio, sun=12):
    """Most planets that fit round a one-stage planetary with a 12-tooth sun: ring = sun (ratio - 1), planets must not touch (one tooth of air each side)."""
    from math import asin, pi
    ring = sun * (ratio - 1); p = (ring - sun) / 2; return int(pi / asin((p + 2) / (sun + p)))


def belt(torque, radius=.06): return torque / radius / BELT['working_N']
