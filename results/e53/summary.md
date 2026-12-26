# Eksperiment 5.3: male parne table i posebne table

## Dio A: ko pobjeđuje na malim parnim tablama uz savršenu igru

| Tabla | Prvih poteza | Pobjeđuje | Dobitnih prvih poteza | Grundy vrijednost | Sekundi |
|---|---|---|---|---|---|
| 2x2 | 4 | prvi igrač | 4 | 1 | 0.14 |
| 2x4 | 48 | prvi igrač | 20 | 2 | 0.13 |
| 2x6 | 180 | prvi igrač | 60 | 4 | 0.17 |
| 4x4 | 516 | prvi igrač | 56 | 5 | 1.75 |
| 2x8 | 448 | prvi igrač | 96 | 5 | 0.56 |
| 2x10 | 900 | prvi igrač | 152 | 6 | 4.38 |
| 4x6 | | nije riješeno za 10 min | | | |
| 2x12 | 1584 | prvi igrač | 240 | 8 | 36.42 |
| 6x6 | | nije riješeno za 10 min | | | |

## Dio B: AI protiv slučajnog igrača na posebnim tablama (5675 pozicija po potezu)

| Tabla | Izbačenih tačaka | AI prvi | AI drugi | Ukupno | 95% interval |
|---|---|---|---|---|---|
| 8x8 s rupom 2 × 2 u sredini | 4 | 18/20 | 20/20 | 38/40 | 83.5–98.6 % |
| 10x10 u obliku slova L | 25 | 20/20 | 20/20 | 40/40 | 91.2–100.0 % |
| 9x9 u obliku krsta | 36 | 20/20 | 20/20 | 40/40 | 91.2–100.0 % |
| 8x8 kao okvir širine 2 | 16 | 20/20 | 19/20 | 39/40 | 87.1–99.6 % |
