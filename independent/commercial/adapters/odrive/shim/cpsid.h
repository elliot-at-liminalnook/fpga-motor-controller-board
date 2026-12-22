/* main.cpp's enter_dfu_mode() contains one ARM instruction. Give the PC assembler an empty
 * macro of that name. That function is never called here. SPDX-License-Identifier: MIT */
__asm__(".macro cpsid x\n.endm");
