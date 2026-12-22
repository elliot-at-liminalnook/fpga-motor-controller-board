/* Program and tables in the fast code memory, data and stack in main memory: the layout moteus uses for its control step. */
ENTRY(Start)
MEMORY { CODE (rx): ORIGIN = CODE_AT, LENGTH = CODE_LEN  RAM (rw): ORIGIN = 0x20000000, LENGTH = 80K }
_estack = 0x20014000;
SECTIONS {
  .text : { KEEP(*(.vectors)) KEEP(*(.start)) . = ALIGN(8); KEEP(*(.mark)) *(.ccmram*) *(.text*) *(.rodata*) . = ALIGN(4); __init_array_start = .; KEEP(*(.init_array*)) __init_array_end = .; . = ALIGN(8); } > CODE
  .results 0x20000000 (NOLOAD) : { KEEP(*(.results)) } > RAM
  .data : { _sdata = .; *(.data*) . = ALIGN(4); _edata = .; } > RAM AT > CODE
  _sidata = LOADADDR(.data);
  .bss (NOLOAD) : { _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } > RAM
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) }
}
