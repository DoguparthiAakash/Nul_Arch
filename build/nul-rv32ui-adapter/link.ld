OUTPUT_ARCH("riscv")
ENTRY(_start)
SECTIONS
{
  . = 0x00000000;
  .text.init : { KEEP(*(.text.init)) }
  . = 0x00000100;
  .tohost : { KEEP(*(.tohost)) }
  . = 0x00000200;
  .text : { *(.text) *(.text.*) }
  . = ALIGN(16);
  .data : { *(.data) *(.sdata) }
  .bss : { *(.bss) *(.sbss) }
  _end = .;
}
