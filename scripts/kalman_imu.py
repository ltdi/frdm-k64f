#!/usr/bin/env python3
"""Ensaya un Kalman de un estado sobre una captura de recibir_imu.py.
Necesita NumPy. No usa la placa.
Uso: kalman_imu.py captura.csv [escalon.csv]

Pensado para una captura en reposo de unos 30 s: ajusta R con t < 10 s y
evalua desde t = 12 s. El escalon de 10 grados es SINTETICO. Con el segundo
argumento exporta la respuesta al escalon (no sobrescribe archivos)."""
import sys

import numpy as np

Q_REL = (1e-1, 1e-2, 1e-3, 1e-4)  # Q relativa a R


def kalman(z, q, r, puerta=None):
    """Modelo de caminata aleatoria. puerta: umbral de la innovacion en
    desvios; si dos seguidas lo superan con igual signo, se agranda P."""
    x, p = z[0], r
    y = np.empty_like(z)
    nu = np.empty_like(z)  # innovacion normalizada
    fuera = 0
    for i, v in enumerate(z):
        p += q                     # prediccion
        e = v - x                  # innovacion
        s = p + r
        nu[i] = e / s ** 0.5
        if puerta:
            signo = np.sign(e) if abs(nu[i]) > puerta else 0
            fuera = fuera + signo if signo and signo * fuera >= 0 else signo
            if abs(fuera) >= 2:
                p += e * e
                s = p + r
                fuera = 0
        k = p / s                  # correccion
        x += k * e
        p *= 1 - k
        y[i] = x
    return y, nu, k


def autocorr(x, retardo):
    x = x - x.mean()
    return float(np.dot(x[:-retardo], x[retardo:]) / np.dot(x, x))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    d = np.genfromtxt(sys.argv[1], delimiter=',', names=True)
    t = d['t_micro_s']
    if t[-1] < 28:
        sys.exit('La captura debe durar al menos 28 s')
    ax, ay, az = d['ax_g'], d['ay_g'], d['az_g']
    roll = np.degrees(np.arctan2(ay, az))
    pitch = np.degrees(np.arctan2(-ax, np.hypot(ay, az)))
    senales = (('roll', roll), ('pitch', pitch), ('mx', d['mx_ut']),
               ('my', d['my_ut']), ('mz', d['mz_ut']))
    ajuste, evalua = t < 10, t >= 12

    print('Ruido (angulos en grados, campo en uT)')
    print('senal   media     sigma   autocorr. retardo 1, 2, 10')
    for n, z in senales:
        print(f'{n:6s} {z.mean():8.3f}  {z.std():.4f}  '
              + ' '.join(f'{autocorr(z, k):+.2f}' for k in (1, 2, 10)))

    print('\nFiltrado, t >= 12 s')
    print('senal  Q/R     K      sigma_salida  reduccion  teorica  var(innov. norm.)')
    for n, z in senales:
        r = z[ajuste].var()
        print(f'{n:6s} crudo          {z[evalua].std():.4f}')
        for q in Q_REL:
            y, nu, k = kalman(z, q * r, r)
            print(f'{n:6s} {q:<7g} {k:.3f}  {y[evalua].std():.4f}        '
                  f'{z[evalua].std() / y[evalua].std():4.1f}x     '
                  f'{((2 - k) / k) ** 0.5:4.1f}x    {nu[evalua].var():.2f}')

    i0 = np.searchsorted(t, 20.0)
    escalon = roll.copy()
    escalon[i0:] += 10
    r = roll[ajuste].var()
    meta = roll[ajuste].mean() + 9
    antes, despues = (t >= 12) & (t < 20), t >= 24
    casos = [(f'Q/R={q:g}', q, None) for q in Q_REL]
    casos += [(f'Q/R={q:g} + puerta', q, 4.0) for q in (1e-3, 1e-4)]
    print('\nEscalon SINTETICO de 10 grados sobre roll en t = 20 s')
    print('filtro               sigma 12-20 s  t90 (ms)  sigma 24-30 s')
    res = {}
    for nombre, q, puerta in casos:
        y, _, _ = kalman(escalon, q * r, r, puerta)
        res[nombre] = y
        j = i0 + np.argmax(y[i0:] >= meta)
        print(f'{nombre:20s} {y[antes].std():.4f}         '
              f'{(t[j] - t[i0]) * 1000:6.0f}    {y[despues].std():.4f}')

    print()
    for q in (1e-3, 1e-4):
        a = kalman(roll, q * r, r)[0]
        b = kalman(roll, q * r, r, 4.0)[0]
        print(f'Puerta sin escalon, Q/R={q:g}: diferencia maxima '
              f'{np.abs(a - b).max():.5f} grados')

    if len(sys.argv) > 2:
        with open(sys.argv[2], 'x', encoding='ascii') as f:
            f.write('t_s,crudo,kalman,kalman_con_puerta\n')
            for i in np.where((t >= 19.7) & (t < 21.3))[0]:
                f.write(f"{t[i]:.3f},{escalon[i]:.3f},{res['Q/R=0.001'][i]:.3f},"
                        f"{res['Q/R=0.001 + puerta'][i]:.3f}\n")


if __name__ == '__main__':
    main()
