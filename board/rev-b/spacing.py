"""Clearances across voltage domains. Internal distances in an isolator are outside the PCB check."""
from design import BASE,LEGS

# Tie actual socket nets to domains. Exact matching avoids grouping e.g. LINK_LED with LINK.
HOT={
    'LINK','FEED','SH_IN','SH_LINK','LINK_MID','LIMIT_LHM','LIMIT_LLM',
    'BLEED0','BLEED1','BLEED2','DRV_BST','DRV_SW','SAFE_BST','SAFE_SW'
}
for stage in ['D1','D2']:
    HOT.update(stage+'_'+s for s in ['SW','MID','OMID'])
for leg in LEGS:
    HOT.update(leg+'_'+s for s in ('SW MOTOR GND_SENSE SENSE_I FLOAT GH SNH SNL ONH OFFH DESH DAH '
                                   'FB V5ISO VAUX AINP AINN WIN TRIP_REF').split())

CABLE={'CAN_GND','CAN_5V','CAN_H','CAN_L'}
DOMAINS={'Traction':HOT,'Cable':CABLE}
GAP=.6
GAP_CAN=3.
RULES=f"""(version 1)
# Functional spacing across nets on each physical layer. No isolation rating.
# Only the low-side sense lead at U1001 encounters the PW ground pin.
# All rules leave the global project minimum in force.
(rule "Traction separation"
  (condition "A.NetClass == 'Traction' && B.NetClass != 'Traction' && B.NetName != 'unconnected-*' && !(A.NetName == 'SH_LINK' && B.NetName == 'GND' && (A.memberOfFootprint('U1001') || B.memberOfFootprint('U1001')))")
  (constraint clearance (min {GAP}mm)))
# Exact lead-to-exposed-pad distance inside two DDA0008B regulator footprints.
(rule "DDA exposed-pad spacing"
  (condition "A.Type == 'Pad' && B.Type == 'Pad' && A.NetClass == 'Traction' && B.NetName == 'GND' && ((A.memberOfFootprint('U701') && B.memberOfFootprint('U701')) || (A.memberOfFootprint('U801') && B.memberOfFootprint('U801')))")
  (constraint clearance (min 0.45mm)))
(rule "CAN cable separation"
  (condition "A.NetClass == 'Cable' && B.NetClass != 'Cable' && B.NetName != 'unconnected-*'")
  (constraint clearance (min {GAP_CAN}mm)))
"""


def save(where):
    (where/(BASE+'.kicad_dru')).write_text(RULES)
