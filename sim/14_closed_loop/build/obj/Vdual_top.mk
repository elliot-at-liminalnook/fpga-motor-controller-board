# Verilated -*- Makefile -*-
# DESCRIPTION: Verilator output: Makefile for building Verilated archive or executable
#
# Execute this makefile from the object directory:
#    make -f Vdual_top.mk

default: /home/elliot/Projects/fpga-motor-controller-board/.claude/worktrees/agent-a67312b2bbf4fd166/sim/14_closed_loop/build/sim

### Constants...
# Perl executable (from $PERL, defaults to 'perl' if not set)
PERL = perl
# Python3 executable (from $PYTHON3, defaults to 'python3' if not set)
PYTHON3 = python3
# Path to Verilator kit (from $VERILATOR_ROOT)
VERILATOR_ROOT = /home/elliot/.local/opt/arch-verilator/usr/share/verilator
# SystemC include directory with systemc.h (from $SYSTEMC_INCLUDE)
SYSTEMC_INCLUDE ?=
# SystemC library directory with libsystemc.a (from $SYSTEMC_LIBDIR)
SYSTEMC_LIBDIR ?=

### Switches...
# C++ code coverage  0/1 (from --prof-c)
VM_PROFC = 0
# SystemC output mode?  0/1 (from --sc)
VM_SC = 0
# Legacy or SystemC output mode?  0/1 (from --sc)
VM_SP_OR_SC = $(VM_SC)
# Deprecated
VM_PCLI = 1
# Deprecated: SystemC architecture to find link library path (from $SYSTEMC_ARCH)
VM_SC_TARGET_ARCH = linux

### Vars...
# Module prefix (from --prefix)
VM_MODPREFIX = Vdual_top
# Design prefix (from --prefix)
VM_PREFIX = Vdual_top
# Design header include, for '#include VM_PREFIX_INCLUDE' (from --prefix)
VM_PREFIX_INCLUDE = <Vdual_top.h>
# DPI header include, for '#include VM_PREFIX_INCLUDE_DPI'; undefined if no DPI
VM_PREFIX_INCLUDE_DPI = <Vdual_top__Dpi.h>
# User CFLAGS (from -CFLAGS on Verilator command line)
VM_USER_CFLAGS = \
  -O3 -march=native -std=c++17 -I/home/elliot/Projects/fpga-motor-controller-board/.claude/worktrees/agent-a67312b2bbf4fd166/sim/14_closed_loop/build \

# User LDLIBS (from -LDFLAGS on Verilator command line)
VM_USER_LDLIBS = \

# User library files (from .a/.o/.so on Verilator command line)
# These are also in VM_USER_LDLIBS, and are link dependencies
VM_USER_LDLIBS_FILES = \

# User .cpp files (from .cpp's on Verilator command line)
VM_USER_CLASSES = \
  sim \

# User .cpp directories (from .cpp's on Verilator command line)
VM_USER_DIR = \
  ../.. \

### Default rules...
# Include list of all generated classes
include Vdual_top_classes.mk
# Include global rules
include $(VERILATOR_ROOT)/include/verilated.mk

### Executable rules... (from --exe)
VPATH += $(VM_USER_DIR)

sim.o: /home/elliot/Projects/fpga-motor-controller-board/.claude/worktrees/agent-a67312b2bbf4fd166/sim/14_closed_loop/sim.cpp 
	$(OBJCACHE) $(CXX) $(CXXFLAGS) $(CPPFLAGS) $(OPT_FAST)  -c -o $@ $<

### Link rules... (from --exe)
/home/elliot/Projects/fpga-motor-controller-board/.claude/worktrees/agent-a67312b2bbf4fd166/sim/14_closed_loop/build/sim: $(VK_USER_OBJS) $(VK_GLOBAL_OBJS) $(VM_PREFIX)__ALL.a $(VM_USER_LDLIBS_FILES)
	$(LINK) $(LDFLAGS) $(filter-out $(VM_USER_LDLIBS_FILES),$^) $(LOADLIBES) $(LDLIBS) $(LIBS) $(SC_LIBS) -o $@

# Verilated -*- Makefile -*-
