/* MK64FN1M0VLL12: imagen en flash. 0x400-0x40F es la configuracion de flash. */
MEMORY
{
  FLASH_VEC (rx)  : ORIGIN = 0x00000000, LENGTH = 0x400
  FLASH_CFG (r)   : ORIGIN = 0x00000400, LENGTH = 0x10
  FLASH     (rx)  : ORIGIN = 0x00000410, LENGTH = 1M - 0x410
  RAM       (rwx) : ORIGIN = 0x20000000, LENGTH = 192K
}
ENTRY(Reset_Handler)
_estack = ORIGIN(RAM) + LENGTH(RAM);
SECTIONS
{
  .vectors      : { KEEP(*(.vectors)) } > FLASH_VEC
  .flash_config : { KEEP(*(.flash_config)) } > FLASH_CFG
  .text         : { *(.text*) *(.rodata*) . = ALIGN(4); } > FLASH
  _sidata = LOADADDR(.data);
  .data : { . = ALIGN(4); _sdata = .; *(.data*) . = ALIGN(4); _edata = .; } > RAM AT > FLASH
  .bss (NOLOAD) : { . = ALIGN(4); _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } > RAM
  ASSERT(SIZEOF(.flash_config) == 16, "la configuracion de flash debe ocupar 16 bytes")
  /DISCARD/ : { *(.ARM.exidx*) }
}
