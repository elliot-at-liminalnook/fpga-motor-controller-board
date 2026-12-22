/* Code in CCM, which the core fetches without wait states; data in SRAM1.
   The STM32G474 memory map as in the vendor's fw/stm32g474.ld. */
ENTRY(start)
SECTIONS {
  .text 0x10000000 : { KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) }
  .bss 0x20000000 (NOLOAD) : { KEEP(*(.results)) *(.bss*) *(COMMON) . = ALIGN(4); bss_end = .; }
  /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) }
}
