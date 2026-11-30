/*
 * imu_crudo: envia por UART0 (puerto serie del OpenSDA, 230400 8N1) los datos
 * crudos del FXOS8700CQ con marca de tiempo. Bare-metal, sin SDK ni
 * interrupciones.
 *
 * Reloj: el que queda despues del reinicio (FLL con referencia interna,
 * 20,97152 MHz nominales; no es un reloj de precision).
 * Pines: UART0 PTB16 (RX) / PTB17 (TX); I2C0 PTE24 (SCL) / PTE25 (SDA).
 */
#include <stdint.h>
#include "trama.h"

#define REG8(a)  (*(volatile uint8_t  *)(a))
#define REG32(a) (*(volatile uint32_t *)(a))

#define CLK_HZ        20971520u

#define SIM_SCGC4     REG32(0x40048034u)
#define SIM_SCGC5     REG32(0x40048038u)
#define PORTB_PCR(n)  REG32(0x4004A000u + 4u * (n))
#define PORTE_PCR(n)  REG32(0x4004D000u + 4u * (n))
#define PCR_MUX(x)    ((uint32_t)(x) << 8)
#define PCR_ODE       (1u << 5)

#define GPIOE_PSOR    REG32(0x400FF104u)
#define GPIOE_PCOR    REG32(0x400FF108u)
#define GPIOE_PDIR    REG32(0x400FF110u)
#define GPIOE_PDDR    REG32(0x400FF114u)

#define UART0_BDH     REG8(0x4006A000u)
#define UART0_BDL     REG8(0x4006A001u)
#define UART0_C2      REG8(0x4006A003u)
#define UART0_S1      REG8(0x4006A004u)
#define UART0_D       REG8(0x4006A007u)
#define UART0_C4      REG8(0x4006A00Au)

#define I2C0_F        REG8(0x40066001u)
#define I2C0_C1       REG8(0x40066002u)
#define I2C0_S        REG8(0x40066003u)
#define I2C0_D        REG8(0x40066004u)
#define C1_IICEN      0x80u
#define C1_MST        0x20u
#define C1_TX         0x10u
#define C1_TXAK       0x08u
#define C1_RSTA       0x04u
#define S_BUSY        0x20u
#define S_ARBL        0x10u
#define S_IICIF       0x02u
#define S_RXAK        0x01u

#define DEMCR         REG32(0xE000EDFCu)
#define DWT_CTRL      REG32(0xE0001000u)
#define DWT_CYCCNT    REG32(0xE0001004u)

/* FXOS8700CQ, hoja de datos Rev. 8 */
#define FX_DIR        0x1Du
#define FX_STATUS     0x00u
#define FX_WHO_AM_I   0x0Du
#define FX_XYZ_CFG    0x0Eu
#define FX_CTRL_REG1  0x2Au
#define FX_CTRL_REG2  0x2Bu
#define FX_M_CTRL1    0x5Bu
#define FX_M_CTRL2    0x5Cu
#define FX_ID         0xC7u

static void espera_us(uint32_t us)
{
    uint32_t t0 = DWT_CYCCNT, n = us * (CLK_HZ / 1000000u + 1u);
    while (DWT_CYCCNT - t0 < n) { }
}

/* ---------- UART0 ---------- */
static void uart_iniciar(void)
{
    PORTB_PCR(16) = PCR_MUX(3);
    PORTB_PCR(17) = PCR_MUX(3);
    /* SBR = 5, BRFA = 22/32: 230456 baud (+0,02 %) con el reloj nominal. */
    UART0_C2 = 0;
    UART0_BDH = 0;
    UART0_BDL = 5;
    UART0_C4 = 22;
    UART0_C2 = 0x08u; /* solo transmisor */
}

static void uart_enviar(const char *s)
{
    while (*s) {
        while (!(UART0_S1 & 0x80u)) { }
        UART0_D = (uint8_t)*s++;
    }
}

/* ---------- I2C0 (por consulta, con tiempo limite) ---------- */
static void i2c_liberar(void)
{
    /* Si un reinicio corto una lectura, el sensor puede retener SDA:
       hasta 9 pulsos en SCL como GPIO y una condicion de STOP. */
    const uint32_t scl = 1u << 24, sda = 1u << 25;
    GPIOE_PSOR = scl | sda;
    GPIOE_PDDR &= ~sda;
    GPIOE_PDDR |= scl;
    PORTE_PCR(24) = PCR_MUX(1) | PCR_ODE;
    PORTE_PCR(25) = PCR_MUX(1) | PCR_ODE;
    espera_us(5);
    for (int i = 0; i < 9 && !(GPIOE_PDIR & sda); i++) {
        GPIOE_PCOR = scl; espera_us(5);
        GPIOE_PSOR = scl; espera_us(5);
    }
    GPIOE_PCOR = sda; GPIOE_PDDR |= sda; espera_us(5);
    GPIOE_PSOR = sda; espera_us(5);
    GPIOE_PDDR &= ~(scl | sda);
}

static void i2c_iniciar(void)
{
    I2C0_C1 = 0;
    i2c_liberar();
    PORTE_PCR(24) = PCR_MUX(5) | PCR_ODE;
    PORTE_PCR(25) = PCR_MUX(5) | PCR_ODE;
    I2C0_F = 0x14;              /* divisor 80: unos 262 kHz */
    I2C0_C1 = C1_IICEN;
    I2C0_S = S_ARBL | S_IICIF;
}

static int i2c_esperar(void)
{
    uint32_t t0 = DWT_CYCCNT;
    while (!(I2C0_S & S_IICIF)) {
        if (DWT_CYCCNT - t0 > CLK_HZ / 500u) return -1; /* 2 ms */
    }
    uint8_t s = I2C0_S;
    I2C0_S = S_IICIF;
    if (s & S_ARBL) { I2C0_S = S_ARBL; return -1; }
    return 0;
}

static int i2c_escribir_byte(uint8_t b)
{
    I2C0_D = b;
    if (i2c_esperar()) return -1;
    return (I2C0_S & S_RXAK) ? -1 : 0;
}

static int i2c_start(void)
{
    uint32_t t0 = DWT_CYCCNT;
    while (I2C0_S & S_BUSY) {
        if (DWT_CYCCNT - t0 > CLK_HZ / 500u) return -1;
    }
    I2C0_S = S_ARBL | S_IICIF;
    I2C0_C1 = C1_IICEN | C1_MST | C1_TX;
    return 0;
}

static void i2c_stop(void)
{
    I2C0_C1 = C1_IICEN;
}

static int fx_escribir(uint8_t reg, uint8_t valor)
{
    int e = i2c_start();
    if (!e) e = i2c_escribir_byte(FX_DIR << 1);
    if (!e) e = i2c_escribir_byte(reg);
    if (!e) e = i2c_escribir_byte(valor);
    i2c_stop();
    espera_us(5);
    return e;
}

static int fx_leer(uint8_t reg, uint8_t *dato, int n)
{
    if (i2c_start()) goto error;
    if (i2c_escribir_byte(FX_DIR << 1)) goto error;
    if (i2c_escribir_byte(reg)) goto error;
    I2C0_C1 |= C1_RSTA;
    if (i2c_escribir_byte((FX_DIR << 1) | 1u)) goto error;

    I2C0_C1 = C1_IICEN | C1_MST | (n == 1 ? C1_TXAK : 0);
    (void)I2C0_D;                       /* inicia la primera recepcion */
    for (int i = 0; i < n; i++) {
        if (i2c_esperar()) goto error;
        if (i == n - 1)
            I2C0_C1 = C1_IICEN | C1_MST | C1_TX; /* no pedir otro byte */
        else if (i == n - 2)
            I2C0_C1 |= C1_TXAK;         /* NACK al ultimo */
        dato[i] = I2C0_D;
    }
    i2c_stop();
    espera_us(5);
    return 0;
error:
    i2c_stop();
    espera_us(5);
    return -1;
}

/* Devuelve 0 si el sensor quedo configurado; en *id, el WHO_AM_I leido. */
static int fx_configurar(uint8_t *id)
{
    *id = 0;
    i2c_iniciar();
    if (fx_leer(FX_WHO_AM_I, id, 1) || *id != FX_ID) return -1;

    /* Reinicio por software: el sensor no confirma (ACK) esta escritura. */
    (void)fx_escribir(FX_CTRL_REG2, 0x40);
    espera_us(5000);
    i2c_iniciar();

    int e = 0;
    e |= fx_escribir(FX_CTRL_REG1, 0x00);  /* standby */
    /* Hibrido, sobremuestreo maximo. Autocalibracion magnetica APAGADA:
       los datos salen sin correccion de offset. */
    e |= fx_escribir(FX_M_CTRL1, 0x1F);
    e |= fx_escribir(FX_M_CTRL2, 0x20);    /* lectura continua acel + mag */
    e |= fx_escribir(FX_XYZ_CFG, 0x00);    /* +-2 g */
    e |= fx_escribir(FX_CTRL_REG2, 0x02);  /* alta resolucion */
    e |= fx_escribir(FX_CTRL_REG1, 0x15);  /* 100 Hz hibrido, bajo ruido */
    return e;
}

static void enviar_info(const char *texto, uint32_t valor)
{
    char buf[TRAMA_MAX];
    char *p = t_str(buf, "#,imu_crudo,1,");
    p = t_str(p, texto);
    *p++ = ',';
    p = t_u32(p, valor);
    t_fin(buf, p);
    uart_enviar(buf);
}

static int16_t be16(const uint8_t *p)
{
    return (int16_t)(((uint16_t)p[0] << 8) | p[1]);
}

int main(void)
{
    DEMCR |= 1u << 24;
    DWT_CYCCNT = 0;
    DWT_CTRL |= 1u;

    SIM_SCGC5 |= (1u << 10) | (1u << 13);  /* PORTB, PORTE */
    SIM_SCGC4 |= (1u << 6) | (1u << 10);   /* I2C0, UART0 */

    uart_iniciar();
    espera_us(10000);

    uint8_t id;
    uint32_t seq = 0, perdidas = 0;

    for (;;) {
        while (fx_configurar(&id)) {
            enviar_info("error_sensor_who", id);
            espera_us(1000000);
        }
        enviar_info("listo_who", id);

        uint32_t ultima = DWT_CYCCNT;
        for (;;) {
            uint8_t st, d[13];
            if (fx_leer(FX_STATUS, &st, 1)) break;
            if (!(st & 0x08u)) {                   /* sin dato nuevo */
                if (DWT_CYCCNT - ultima > CLK_HZ) break; /* 1 s */
                espera_us(500);
                continue;
            }
            ultima = DWT_CYCCNT;
            if (fx_leer(FX_STATUS, d, 13)) break;
            if (d[0] & 0x80u) perdidas++;          /* hubo sobrescritura */

            int16_t a[3], m[3];
            for (int i = 0; i < 3; i++) {
                a[i] = (int16_t)(be16(&d[1 + 2 * i]) >> 2); /* 14 bits */
                m[i] = be16(&d[7 + 2 * i]);
            }

            if (seq % 500u == 0) {
                enviar_info("reloj_hz", CLK_HZ);
                enviar_info("acel_cuentas_por_g", 4096);
                enviar_info("mag_cuentas_por_ut", 10);
            }
            char buf[TRAMA_MAX];
            t_muestra(buf, seq++, ultima, perdidas, a, m);
            uart_enviar(buf);
        }
        enviar_info("reinicio_sensor", seq);
    }
}
