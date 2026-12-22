"""Stand-in for the vendor's @llvm_toolchain repository (host compiler only).

The vendor pins LLVM 20.1.8 as its HOST compiler: one 2.02 GB archive, over
the 500 MB single-file limit in independent/commercial/RULES.md.  Selected with
--override_repository, this registers nothing, so bazel falls back to its own
auto-detected host compiler (the system gcc).

The FIRMWARE is not affected: it is built by the vendor's pinned
arm-gnu-toolchain 15.2.rel1 through rules_mbed, not by LLVM.
"""

def llvm_register_toolchains():
    pass
