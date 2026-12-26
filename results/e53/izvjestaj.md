# Eksperiment 5.3: izvještaj

Eksperiment po izboru ima dva dijela iz liste u zadatku: tačno rješenje malih tabli s parnim dimenzijama i ponašanje AI igrača na posebnim pločama s izbačenim tačkama.

## Dio A: ko pobjeđuje na malim parnim tablama uz savršenu igru

### Postavka

Za svaku tablu s obje stranice parne solver izračuna vrijednost poslije svakog mogućeg prvog poteza. Prvi potez je dobitan kad je vrijednost poslije njega 0. Grundy vrijednost prazne table je najmanji nenegativan broj kojeg nema među tim vrijednostima; prvi igrač pobjeđuje tačno kad ona nije 0. Table se rješavaju paralelno, a tabla koju solver ne riješi za 10 minuta upisana je kao neriješena.

### Rezultati

| Tabla | Prvih poteza | Pobjeđuje | Dobitnih prvih poteza | Grundy vrijednost | Sekundi |
|---|---|---|---|---|---|
| 2 × 2 | 4 | prvi igrač | 4 | 1 | 0,14 |
| 2 × 4 | 48 | prvi igrač | 20 | 2 | 0,13 |
| 2 × 6 | 180 | prvi igrač | 60 | 4 | 0,17 |
| 4 × 4 | 516 | prvi igrač | 56 | 5 | 1,75 |
| 2 × 8 | 448 | prvi igrač | 96 | 5 | 0,56 |
| 2 × 10 | 900 | prvi igrač | 152 | 6 | 4,38 |
| 2 × 12 | 1584 | prvi igrač | 240 | 8 | 36,42 |
| 4 × 6 | | nije riješeno za 10 min | | | |
| 6 × 6 | | nije riješeno za 10 min | | | |

Na svim riješenim parnim tablama pobjeđuje prvi igrač, i to s mnogo dobitnih prvih poteza: od 11 % (4 × 4) do 100 % (2 × 2) svih prvih poteza. Table 4 × 6 i 6 × 6 solver nije riješio za 10 minuta.

Podaci su u `even_boards.csv`.

## Dio B: AI na posebnim tablama

### Postavka

AI igra protiv slučajnog igrača na četiri table s izbačenim tačkama, 40 partija po tabli, prvi u pola partija. AI ima 5675 pozicija po potezu, kao na 10 × 10. Glavni seed je 20261215.

| Tabla | Izbačene tačke |
|---|---|
| 8 × 8 s rupom 2 × 2 u sredini | 4 tačke u sredini |
| 10 × 10 u obliku slova L | gornji desni kvadrat 5 × 5 |
| 9 × 9 u obliku krsta | sva četiri ugla 3 × 3 |
| 8 × 8 kao okvir širine 2 | unutrašnji kvadrat 4 × 4 |

### Rezultati

| Tabla | Izbačenih tačaka | AI prvi | AI drugi | Ukupno | 95% interval |
|---|---|---|---|---|---|
| 8 × 8 s rupom 2 × 2 u sredini | 4 | 18/20 | 20/20 | 38/40 | 83,5–98,6 % |
| 10 × 10 u obliku slova L | 25 | 20/20 | 20/20 | 40/40 | 91,2–100,0 % |
| 9 × 9 u obliku krsta | 36 | 20/20 | 20/20 | 40/40 | 91,2–100,0 % |
| 8 × 8 kao okvir širine 2 | 16 | 20/20 | 19/20 | 39/40 | 87,1–99,6 % |

AI je pobijedio u 157 od 160 partija, slično kao na punim tablama u eksperimentu 5.1. Sve tri izgubljene partije (`lost/`, `losses.csv`) bile su odlučene prije nego što ih je solver mogao ocijeniti: prva pozicija AI sa najviše 200 dozvoljenih poteza već je bila izgubljena.

Ovakve table se u aplikaciji prave dugmetom „Uredi tablu“ i klikom na tačke koje se izbacuju.

Sve partije su u `special_games.csv`.
