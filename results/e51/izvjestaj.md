# Eksperiment 5.1: izvještaj

## Pitanje

Koliko često AI pobjeđuje slučajnog igrača na tablama 6 × 6, 10 × 10 i 20 × 20, i zašto izgubi kad izgubi?

## Postavka

- 1000 partija po tabli, AI igra prvi u pola partija i drugi u drugoj polovini.
- Vrijeme po potezu je zamijenjeno fiksnim brojem pozicija (`results/budgets.json`), pa se svaka partija može tačno ponoviti iz glavnog seeda 20261215 i oznake partije.
- Kod je onaj iz Dana 3: solver bira potez kad pozicija ima najviše 60 dozvoljenih poteza.

## Rezultati

| Tabla | Pozicija po potezu | AI prvi | AI drugi | Ukupno | 95% interval |
|---|---|---|---|---|---|
| 6 × 6 | 1535 | 488/500 | 490/500 | 978/1000 | 96,7–98,5 % |
| 10 × 10 | 5675 | 497/500 | 494/500 | 991/1000 | 98,3–99,5 % |
| 20 × 20 | 1775 | 492/500 | 492/500 | 984/1000 | 97,4–99,0 % |

Sve partije su u `games.csv`, a izgubljene u `lost/` u formatu koji stranica može otvoriti.

## Zašto AI izgubi

`src/explain_losses.py` prolazi kroz svaku izgubljenu partiju. U svakoj poziciji sa najviše 200 dozvoljenih poteza solver kaže da li je AI bio na dobitnoj poziciji i da li ju je svojim potezom pretvorio u gubitnu. Prva takva greška dobije uzrok:

- pretraga preplitka: pretraga sa 10 puta više pozicija nalazi dobitni potez;
- pogrešna procjena: ni pretraga sa 10 puta više pozicija ga ne nalazi;
- nedostaje kandidat: nijedan dobitni potez nije među potezima koje pretraga gleda;
- izgubljeno prije suda: prva pozicija AI koju solver može ocijeniti već je bila izgubljena, pa je partija odlučena ranije, u pozicijama sa više od 200 dozvoljenih poteza.

| Tabla | Porazi | Pretraga preplitka | Pogrešna procjena | Nedostaje kandidat | Izgubljeno prije suda |
|---|---|---|---|---|---|
| 6 × 6 | 22 | 1 | 0 | 0 | 21 |
| 10 × 10 | 9 | 3 | 1 | 0 | 5 |
| 20 × 20 | 16 | 2 | 10 | 0 | 4 |
| Ukupno | 47 | 6 | 11 | 0 | 30 |

Detalji po partiji su u `losses.csv`.

Svih 17 grešaka koje je solver mogao ocijeniti napravljeno je u pozicijama sa 109 do 194 dozvoljena poteza. Solver takve pozicije obično riješi za nekoliko desetina milisekundi, u mjerenju najviše za 0,6 s, a AI ga je koristio tek od 60 poteza naniže.

Na 6 × 6 je kod 21 od 22 poraza izgubljena već pozicija AI najkasnije u šestom potezu partije. Partija je odlučena u otvaranju: AI je pogriješio u prva dva poteza ili je, kad igra drugi, već prvi potez slučajnog igrača bio dobitan.

## Popravka

AI sada bira potez solverom kad pozicija ima najviše 200 dozvoljenih poteza (ranije 60). Unutar pretrage solver i dalje rješava pozicije sa najviše 60 poteza, da pretraga ostane brza.

Provjera:

- u svih 17 pozicija u kojima je AI pogriješio, popravljeni AI igra dobitni potez (kolona `fixed` u `losses.csv`);
- prvih 100 partija po tabli, s istim seedovima, odigrano je ponovo s popravljenim AI (`after_fix/`). AI je pobijedio u 96/100 na 6 × 6, 97/100 na 10 × 10 i 100/100 na 20 × 20; u istim partijama glavnog pokretanja to je bilo 96, 97 i 97. Svih 7 preostalih poraza je odlučeno prije suda solvera (`after_fix/losses.csv`), pa nijedna greška u poziciji sa najviše 200 dozvoljenih poteza nije ostala.

Poraze odlučene u otvaranju ova popravka ne rješava, jer su pozicije tada imale više od 200 dozvoljenih poteza.
