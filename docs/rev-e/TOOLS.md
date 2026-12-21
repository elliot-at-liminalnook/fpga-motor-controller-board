# Keep the original compiler for the comparison

**Two library updates prevented a direct replay.** The December 21 workstation had LLVM 23.1.7-4. The [Revision C compiler verifier](../../revc/arm_tools.py) expected different binary hashes. The [E adapter](../../reve/lab/toolchain.py) obtains the two original files, checks the old hashes, then mounts them read-only for those programs. It leaves system software and earlier tests intact. [Reproduction instructions](../../reve/README.md).

## The library identity matters to the result

An instruction-count comparison depends on the arithmetic emitted by the compiler. Using the same version label without checking the binary could change that arithmetic. Use these inputs only on the matching x86-64 Arch Linux setup. For other systems, port and report the comparison separately.

| Arch Linux package, 23.1.7-1 | File exposed to the replay | SHA-256 of file |
|---|---|---|
| [clang-libs](https://archive.archlinux.org/packages/c/clang-libs/clang-libs-23.1.7-1-x86_64.pkg.tar.zst) | `libclang-cpp.so.23.1` | `c19b18002c63873b64ae619839d67327cb6e760801f6ec0008cfd56e37d3300a` |
| [llvm-libs](https://archive.archlinux.org/packages/l/llvm-libs/llvm-libs-23.1.7-1-x86_64.pkg.tar.zst) | `libLLVM.so.23.1` | `edd0ff8c7e5144d01045164ddb2a32c472e9f27a608987859ed4885ee122db2a` |

The [LLVM Project](https://llvm.org/) provides both libraries under Apache-2.0 with the LLVM exception. [Arch's archive](https://wiki.archlinux.org/title/Arch_Linux_Archive) supplied the signed packages on December 21. The verifier checks the pinned package length and digest, detached signature against the Arch keyring and full packager fingerprint `2191B89431BAC0A8B96DE93D244740D17C7FD0EC`. It checks the architecture, license, library files and dynamic dependencies. Reusing the matching pair avoids a mixed compiler installation. Existing system dependencies include the C and C++ runtimes, libgcc, libffi, libedit, zlib, zstd and libxml2. Dependencies beyond the pinned libraries still rely on the local distribution.

No package script runs. The adapter extracts only the named files and uses Bubblewrap to limit mounts and disable networking. The old tools check their own source, library and package identifiers again. No third-party package or binary is redistributed. Keep the original [tool notices](../../revc/README.md), [source manifests](../../board/rev-b/independent/README.md) and licenses with their corresponding studies.
