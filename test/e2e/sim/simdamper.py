#!/usr/bin/env python3
"""Simulatore volano Concept2 con cambio damper e magneti asimmetrici.

Fisica: J dw/dt = tau_maniglia(t) - k(t) * w^2
- tau_maniglia: mezza sinusoide durante la spinta, 0 nel ritorno (ruota libera)
- k(t): drag che cambia secondo il programma (simula il damper)
- impulsi: IMPULSES per giro, uno ogni 2*pi/IMPULSES rad
- asym: magneti non opposti, passi alternati step*(1+asym) e step*(1-asym)
Uscita: un delta time (us) per riga, formato del test e2e.

Uso:
  python3 simdamper.py <scenario> ['{"asym":0.03,"impulses":2}'] > dati.txt
  scenari: volo, pausa, fisso90, fisso140 (oppure un JSON completo)
  k in N*m*s^2 (90e-6 = drag factor 90)
"""
import math
import sys

J = 0.1001
DT = 20e-6  # passo integrazione [s]


def simulate(schedule, spm=20, drive_s=1.0, peak_torque=6.0, stop_gaps=(), jitter_us=0, seed=1, asym=0.0, impulses=2):
    """schedule: lista di (durata_s, k) ; stop_gaps: lista di (t_inizio, durata) senza remare."""
    import random
    rnd = random.Random(seed)
    cycle = 60.0 / spm
    total = sum(d for d, _ in schedule)
    w = 0.0
    theta = 0.0
    t = 0.0
    last_imp = 0.0
    step = 2 * math.pi / impulses
    # magneti non opposti: passi alternati step*(1+asym), step*(1-asym)
    nimp = 0
    next_theta = step * (1 + asym)
    out = []
    # tempo assoluto di inizio colpo: la fase si riallinea dopo ogni pausa
    cycle_start = 0.0

    def k_at(tt):
        acc = 0.0
        for d, k in schedule:
            acc += d
            if tt < acc:
                return k
        return schedule[-1][1]

    def stopped(tt):
        return any(s <= tt < s + d for s, d in stop_gaps)

    while t < total:
        if stopped(t):
            tau = 0.0
            cycle_start = t + DT
        else:
            ph = (t - cycle_start) % cycle
            tau = peak_torque * math.sin(math.pi * ph / drive_s) if ph < drive_s else 0.0
        k = k_at(t)
        w += (tau - k * w * w) / J * DT
        if w < 0:
            w = 0.0
        theta += w * DT
        t += DT
        if theta >= next_theta:
            dt_us = (t - last_imp) * 1e6 + (rnd.uniform(-jitter_us, jitter_us) if jitter_us else 0)
            out.append(int(round(dt_us)))
            last_imp = t
            nimp += 1
            next_theta += step * (1 + (asym if nimp % 2 == 0 else -asym))
    return out


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "base"
    scenarios = {
        # damper 1 (k=90) -> 5 (k=140) -> 1, cambio al volo senza fermarsi
        "volo": dict(schedule=[(60, 90e-6), (60, 140e-6), (120, 90e-6)]),
        # come sopra ma con 5 s fermi a ogni cambio (come nella prova reale)
        "pausa": dict(schedule=[(60, 90e-6), (60, 140e-6), (120, 90e-6)], stop_gaps=[(58, 5), (118, 5)]),
        # controllo: damper fisso
        "fisso90": dict(schedule=[(240, 90e-6)]),
        "fisso140": dict(schedule=[(240, 140e-6)]),
    }
    import json
    cfg = scenarios.get(name) or json.loads(name)
    if len(sys.argv) > 2:
        cfg.update(json.loads(sys.argv[2]))
    for d in simulate(**cfg):
        print(d)
