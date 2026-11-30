/* Arranque minimo: tabla de vectores, configuracion de flash y watchdog. */
#include <stdint.h>

extern uint32_t _estack, _sidata, _sdata, _edata, _sbss, _ebss;
int main(void);
void Reset_Handler(void);

static void Default_Handler(void) { for (;;) { } }

/* 16 entradas del nucleo y 86 interrupciones. No se habilita ninguna. */
__attribute__((section(".vectors"), used))
static void (*const vectors[102])(void) = {
    (void (*)(void))&_estack,
    Reset_Handler,
    [2 ... 101] = Default_Handler,
};

/*
 * CONFIGURACION DE FLASH: un valor erroneo puede proteger el chip o impedir
 * el borrado. Son los mismos bytes leidos en la placa con el programa de
 * fabrica: todo 0xFF salvo FSEC = 0xFE (sin seguridad). No modificar.
 * "make" verifica estos bytes en la imagen final.
 */
__attribute__((section(".flash_config"), used))
static const uint8_t flash_config[16] = {
    0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, /* clave de acceso */
    0xFF, 0xFF, 0xFF, 0xFF,                         /* FPROT */
    0xFE,                                           /* FSEC */
    0xFF,                                           /* FOPT */
    0xFF, 0xFF,                                     /* FEPROT, FDPROT */
};

__attribute__((noreturn))
void Reset_Handler(void)
{
    /* WDOG: las dos claves deben escribirse dentro de 20 ciclos de bus. */
    __asm volatile(
        "cpsid i              \n"
        "strh %1, [%0, #0x0E] \n"
        "strh %2, [%0, #0x0E] \n"
        "nop                  \n"
        "nop                  \n"
        "strh %3, [%0, #0x00] \n" /* STCTRLH: WDOGEN = 0 */
        : : "r"(0x40052000u), "r"(0xC520u), "r"(0xD928u), "r"(0x01D2u)
        : "memory");

    uint32_t *src = &_sidata;
    for (uint32_t *dst = &_sdata; dst < &_edata; ) *dst++ = *src++;
    for (uint32_t *dst = &_sbss; dst < &_ebss; ) *dst++ = 0;

    main();
    for (;;) { }
}
