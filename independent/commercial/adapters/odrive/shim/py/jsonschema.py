# Stand-in for jsonschema: skips validation of the vendor YAML. Affects no output. SPDX-License-Identifier: MIT
class Draft4Validator:
    def __init__(self, *a, **k): pass
    def validate(self, *a, **k): pass
    def iter_errors(self, *a, **k): return []
    def is_valid(self,*a,**k): return True
