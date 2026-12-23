# Eksperiment 5.2: AI kao prvi igrač na tablama s neparnom stranicom

Glavni seed: 20261215. Pozicija po potezu: 5675 (kao na 10 × 10). Protivnik pravi prva dva poteza slučajno.

## Dio A: male table, svaki potez AI provjerava solver

| Tabla | Prvih poteza | Dobitnih prvih poteza | Prvi potez AI dobitan | Partija | AI pobijedio | Greške AI |
|---|---|---|---|---|---|---|
| 2x3 | 18 | 14 | da | 80 | 80 | 0 |
| 2x5 | 100 | 36 | da | 80 | 80 | 0 |
| 3x3 | 76 | 20 | da | 80 | 80 | 0 |
| 3x4 | 200 | 36 | da | 80 | 80 | 0 |
| 3x5 | 412 | 56 | da | 80 | 80 | 0 |
| 2x7 | 294 | 70 | da | 80 | 80 | 0 |
| 3x6 | 738 | 86 | da | 80 | 80 | 0 |

## Dio B: veće table, AI igra prvi protiv četiri protivnika

| Tabla | Protivnik | Partija | AI izgubio | 95% interval za udio poraza |
|---|---|---|---|---|
| 7x7 | random | 50 | 2 | 1.1–13.5 % |
| 7x7 | greedy | 50 | 0 | 0.0–7.1 % |
| 7x7 | trap | 50 | 2 | 1.1–13.5 % |
| 7x7 | strong | 50 | 25 | 36.6–63.4 % |
| 9x9 | random | 50 | 2 | 1.1–13.5 % |
| 9x9 | greedy | 50 | 3 | 2.1–16.2 % |
| 9x9 | trap | 50 | 1 | 0.4–10.5 % |
| 9x9 | strong | 50 | 31 | 48.2–74.1 % |
