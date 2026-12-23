# Eksperiment 5.2: izvještaj

## Pitanje

Kad je bar jedna stranica table neparna, a nijedna nije 1, prvi igrač ima strategiju s kojom uvijek pobjeđuje. Da li AI, kad igra prvi, pronalazi optimalne poteze?

## Postavka

- AI s popravkom iz Dana 4: kad pozicija ima najviše 200 dozvoljenih poteza, potez bira solver. AI ima 5675 pozicija po potezu, kao na 10 × 10. Glavni seed je 20261215.
- Dio A, male table 2 × 3, 2 × 5, 3 × 3, 3 × 4, 3 × 5, 2 × 7 i 3 × 6: solver nađe sve dobitne prve poteze, a zatim provjeri svaki potez AI u svakoj partiji. Greška je potez koji dobijenu poziciju pretvori u izgubljenu. 20 partija po tabli i protivniku.
- Dio B, table 7 × 7 i 9 × 9: AI igra prvi, 50 partija po tabli i protivniku. Tu je pozicija na početku prevelika za solver, pa se gleda samo da li AI ikad izgubi.
- Protivnici (`src/opponents.py`):
  - slučajni igrač;
  - pohlepni: igra potez poslije kojeg AI ostaje najmanje dozvoljenih poteza;
  - zamka: kad može, pobjeđuje solverom, a kad je izgubljen, ostavlja AI što manje dobitnih odgovora; u velikim pozicijama igra kao pohlepni;
  - jači AI: isti AI sa četiri puta više pozicija po potezu.
- Protivnik prva dva poteza igra slučajno, da partije protiv protivnika koji uvijek igra isto ne budu sve iste.

## Rezultati

### Dio A

| Tabla | Prvih poteza | Dobitnih prvih poteza | Prvi potez AI dobitan | Partija | AI pobijedio | Greške AI |
|---|---|---|---|---|---|---|
| 2 × 3 | 18 | 14 | da | 80 | 80 | 0 |
| 2 × 5 | 100 | 36 | da | 80 | 80 | 0 |
| 3 × 3 | 76 | 20 | da | 80 | 80 | 0 |
| 3 × 4 | 200 | 36 | da | 80 | 80 | 0 |
| 3 × 5 | 412 | 56 | da | 80 | 80 | 0 |
| 2 × 7 | 294 | 70 | da | 80 | 80 | 0 |
| 3 × 6 | 738 | 86 | da | 80 | 80 | 0 |

Na 2 × 7, 3 × 5 i 3 × 6 prvi potez bira pretraga, jer početna pozicija ima više od 200 dozvoljenih poteza, i taj potez je dobitan.

### Dio B

| Tabla | Protivnik | Partija | AI izgubio | 95% interval za udio poraza |
|---|---|---|---|---|
| 7 × 7 | slučajni | 50 | 2 | 1,1–13,5 % |
| 7 × 7 | pohlepni | 50 | 0 | 0,0–7,1 % |
| 7 × 7 | zamka | 50 | 2 | 1,1–13,5 % |
| 7 × 7 | jači AI | 50 | 25 | 36,6–63,4 % |
| 9 × 9 | slučajni | 50 | 2 | 1,1–13,5 % |
| 9 × 9 | pohlepni | 50 | 3 | 2,1–16,2 % |
| 9 × 9 | zamka | 50 | 1 | 0,4–10,5 % |
| 9 × 9 | jači AI | 50 | 31 | 48,2–74,1 % |

`src/explain_losses.py` je pregledao svih 66 izgubljenih partija (`losses.csv`). U svakoj je prva pozicija AI koju solver može ocijeniti, između 7. i 21. poteza partije, već bila izgubljena. Partije su dakle odlučene ranije, dok je pozicija imala više od 200 dozvoljenih poteza i dok je potez birala pretraga s procjenom.

Sve partije su u `games.csv`, a izgubljene u `lost/` u formatu koji stranica može otvoriti.

## Zaključak

Na malim tablama s neparnom stranicom AI kao prvi igrač uvijek igra optimalno: prvi potez je dobitan i nijedan potez ne pretvara dobijenu poziciju u izgubljenu.

Na 7 × 7 i 9 × 9 AI kao prvi igrač gubi, rijetko protiv slabijih protivnika i u oko polovini partija protiv jačeg AI. Na tim tablama ne pronalazi strategiju s kojom prvi igrač uvijek pobjeđuje.
