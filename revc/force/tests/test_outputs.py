"""Two studies must never claim the same result file."""
import ast
from collections import defaultdict
from pathlib import Path
import unittest
from .. import HERE,EVIDENCE


def destinations(path):
    # Includes only literal filenames in direct calls to save().
    # Generated families have separate inventory / identity tests.
    root=ast.parse(path.read_text())
    for item in ast.walk(root):
        if not isinstance(item,ast.Call) or not item.args:continue
        if getattr(item.func,"id",None)!="save":continue
        name=item.args[0]
        if isinstance(name,ast.BinOp) and isinstance(name.op,ast.Div) and isinstance(name.right,ast.Constant):
            yield name.right.value


class Files(unittest.TestCase):
    def test_ownership(self):
        users=defaultdict(set)
        for module in HERE.glob("*.py"):
            for name in destinations(module):
                users[name].add(module.name)
        self.assertGreater(len(users),300)
        self.assertEqual({n:v for n,v in users.items() if len(v)>1},{})
        self.assertEqual(users["alignment.csv"],{"spin_control.py"})
        self.assertEqual(users["repeat_pose.csv"],{"alignment.py"})
        self.assertTrue((EVIDENCE/"alignment.csv").read_text().startswith("axis,config,speed_m_s,"))
        self.assertTrue((EVIDENCE/"repeat_pose.csv").read_text().startswith("seed,index,mu,level_N,strategy,"))
