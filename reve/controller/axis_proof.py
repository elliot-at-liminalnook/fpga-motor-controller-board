"""Reject inconsistent independent rotation records. Never enable power."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Evidence:
    origin:str               # channel group / physical fraction observed
    method:str
    revision:str             # reviewed mechanical and wiring configuration
    pairs:int
    sequence:int             # sign of ordered U,V,W voltage vector on marked positive rotation
    turn_error:float         # fraction of one marked mechanical revolution
    verified:bool


def mismatch(expected_revision,primary,second):
    """Stop at the first actionable discrepancy. A clean comparison conveys no authority."""
    if not any(expected_revision.strip()) or any(not isinstance(m,Evidence) or
            m.verified is not True or m.revision!=expected_revision for m in (primary,second)):
        return 'Hold. Confirm both observations belong to this motor, wiring and mount.'
    if (not primary.origin.strip() or not second.origin.strip() or primary.origin==second.origin
            or primary.method!='witnessed_direction' or second.method!='voltage_counter'):
        return 'Hold. Get an independent marked-direction record with a different signal path.'
    for m in (primary,second):
        if (type(m.sequence) is not int or m.sequence not in (-1,1)
                or type(m.pairs) is not int or not 1<=m.pairs<=64
                or not isfinite(m.turn_error) or abs(m.turn_error)>.005):
            return 'Hold. Check the turn mark, index and expected count per revolution.'
    if primary.sequence!=second.sequence:
        return 'Hold. The rotation records disagree. Verify phase labels and voltage lead order.'
    if primary.pairs!=second.pairs:
        return 'Hold. The pole counts disagree. Check the motor model and the full-turn mark.'
    return ''
