# Reproduce the affordable actuation study

**Start with the [test contract](../../../docs/rev-c/force/affordable/PROTOCOL.md).** Keep the [original force results](../README.md) and all earlier failures frozen. See the [run plan](../../../AFFORDABLE-PLAN.md) for scope.

Run from the repository root. Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` in the environment. Use one heavy job at a time. Write raw files under `revc/out/affordable`. Do not run earlier hardware or re-export earlier designs.

The starting host has a Ryzen 7 7800X3D, 30 GiB system RAM, a Radeon RX 9070 XT with 16 GiB and an integrated display adapter. The existing CPU tools include GCC 16, Python 3.14, NumPy 2.5.5 and SciPy 1.18.1. The existing Mesa OpenCL runtime reports a libclc compatibility warning. Check accelerated calculations on the CPU before trusting them.
