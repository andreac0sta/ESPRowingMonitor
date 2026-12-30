#!/usr/bin/env python3
"""Rigioca un file di delta time col test e2e e riassume, colpo per colpo, drag e motivo scarto.

Uso: python3 runsim.py dati.txt [ogni_n_colpi]
Eseguibile del test: variabile E2E_EXE (default /tmp/build-e2e/test/e2e/e2e_test.out).
Soglie del riassunto (R2 0.90, drag 75-250) = profilo concept2modelC.
"""
import os
import re
import subprocess
import sys

EXE = os.environ.get("E2E_EXE", "/tmp/build-e2e/test/e2e/e2e_test.out")

path = sys.argv[1]
every = int(sys.argv[2]) if len(sys.argv) > 2 else 1
out = subprocess.run([EXE, path], capture_output=True, text=True).stdout.splitlines()

t_us = 0
rec = None
n = 0
for line in out:
    if line.startswith("deltaTime: "):
        t_us += int(line.split()[1])
        continue
    m = re.search(r"recoveryEnd: dur=(\d+)ms pts=(\d+) R2=(\S+) slope=\S+ rawDrag=(\S+)", line)
    if m:
        rec = dict(t=t_us / 1e6, dur=int(m[1]), pts=int(m[2]), r2=float(m[3]), raw=float(m[4]))
        continue
    m = re.search(r"dragFactor: (\d+)", line)
    if m:
        drag = int(m[1])
        continue
    m = re.search(r"power: (\d+)", line)
    if m:
        n += 1
        if rec is None:
            print(f"colpo {n:3d} t=  ?    (nessun recoveryEnd)            -> drag={drag} W={m[1]}")
            continue
        why = "ok"
        if rec["r2"] < 0.90:
            why = "R2 basso"
        elif rec["raw"] > 250:
            why = ">250"
        elif rec["raw"] < 75:
            why = "<75"
        if every == 1 or n % every == 0 or why != "ok":
            print(f"colpo {n:3d} t={rec['t']:6.1f}s dur={rec['dur']:4d}ms pts={rec['pts']:3d} "
                  f"R2={rec['r2']:.3f} raw={rec['raw']:7.1f} {why:8s} -> drag={drag:3d} W={m[1]}")
        rec = None
print("colpi:", n)
