"""Finds the compiled drive code and, if it is missing, says how to make it. SPDX-License-Identifier: MIT"""
from ..bench import bm

HELP = """the maker's control code is not compiled yet. Once, from the repository root:
  independent/commercial/bin/fetch-vendor                (downloads the pinned sources)
  mkdir -p independent/commercial/build/inc && ln -sfn /usr/include/boost independent/commercial/build/inc/boost
  BOOST_INCLUDE=$PWD/independent/commercial/build/inc independent/commercial/adapters/moteus/build.sh        (about 20 s)
It needs g++, libfmt and the Boost headers. The link is needed: pointing BOOST_INCLUDE at /usr/include itself breaks g++.
Without it, level "joint" still works."""


def adapter(name):
    try: return bm.adapter(name)
    except FileNotFoundError as e: raise FileNotFoundError(f"{e}\n{HELP}") from None
