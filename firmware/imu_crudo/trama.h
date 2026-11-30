/* Formato de las tramas serie. Sin dependencias del micro: se prueba en la PC. */
#ifndef TRAMA_H
#define TRAMA_H
#include <stdint.h>

#define TRAMA_MAX 128

static inline char *t_str(char *p, const char *s)
{
    while (*s) *p++ = *s++;
    return p;
}

static inline char *t_u32(char *p, uint32_t v)
{
    char tmp[10];
    int n = 0;
    do { tmp[n++] = (char)('0' + v % 10u); v /= 10u; } while (v);
    while (n) *p++ = tmp[--n];
    return p;
}

static inline char *t_i32(char *p, int32_t v)
{
    if (v < 0) { *p++ = '-'; return t_u32(p, (uint32_t)(-(int64_t)v)); }
    return t_u32(p, (uint32_t)v);
}

/* Agrega "*HH\r\n": XOR de todos los caracteres anteriores. */
static inline char *t_fin(char *inicio, char *p)
{
    static const char hex[] = "0123456789ABCDEF";
    uint8_t x = 0;
    for (const char *q = inicio; q < p; q++) x ^= (uint8_t)*q;
    *p++ = '*'; *p++ = hex[x >> 4]; *p++ = hex[x & 15];
    *p++ = '\r'; *p++ = '\n'; *p = '\0';
    return p;
}

/* I,secuencia,ciclos,perdidas,ax,ay,az,mx,my,mz */
static inline void t_muestra(char *buf, uint32_t seq, uint32_t ciclos,
                             uint32_t perdidas, const int16_t a[3],
                             const int16_t m[3])
{
    char *p = t_str(buf, "I,");
    p = t_u32(p, seq);      *p++ = ',';
    p = t_u32(p, ciclos);   *p++ = ',';
    p = t_u32(p, perdidas);
    for (int i = 0; i < 3; i++) { *p++ = ','; p = t_i32(p, a[i]); }
    for (int i = 0; i < 3; i++) { *p++ = ','; p = t_i32(p, m[i]); }
    t_fin(buf, p);
}
#endif
