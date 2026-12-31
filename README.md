# triba-ai

Računarski igrač za igru Triba i aplikacija u kojoj se Triba igra.

## Igra

Igra se na mreži od m × n tačaka. Dva igrača igraju naizmjenično. U svom potezu igrač bira trougao: tri tačke mreže koje ne leže na istoj pravoj.

- Stranice novog trougla ne smiju imati nijednu zajedničku tačku sa stranicama postojećih trouglova. Zato dva trougla nemaju zajednički vrh, a vrh novog trougla ne smije ležati na stranici postojećeg.
- Stranica smije prolaziti preko tačaka mreže, ali te tačke se poslije više ne mogu koristiti.
- Trougao smije biti unutar drugog trougla ako ga ne dodiruje.
- Na posebnim pločama neke tačke su izbačene: ne mogu biti vrh, a stranica smije preći preko njih.
- Igrač koji ostane bez dozvoljenog poteza gubi.

## Instalacija

Potreban je Python 3.12 ili noviji. Na Macu je ugrađen Python 3.9, pa noviji treba instalirati, na primjer sa [python.org](https://www.python.org/downloads/).

U folderu projekta:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Na Windowsu se okruženje aktivira sa `.venv\Scripts\activate`.

## Pokretanje

```
python src/server.py
```

Zatim u pregledaču otvoriti http://127.0.0.1:5001.

- Na početku se otvara meni: izbor table (4 × 4 do 10 × 10, posebne table Krst, Prsten, Romb i Dvije sobe ili vlastita veličina), način igre i vrijeme računara; dugme „Izbor table“ vraća na meni.
- Na kraju partije karta s rezultatom nudi „Igraj ponovo“, „Izbor table“ i „Pogledaj tablu“.
- Klik na izbačenu ili iskorištenu tačku odmah daje razlog, a poslije odbijenog poteza prve dvije tačke ostaju izabrane.
- Način igre: dva igrača, protiv računara (čovjek bira da li igra prvi ili drugi) i računar protiv računara, s pauzom.
- Vrijeme računara po potezu: 0,5 s, 1 s ili 2 s.
- Računar među jednako dobrim potezima bira slučajno (za svaki potez dobija nov seed), pa partije nisu uvijek iste. Eksperimenti ne šalju seed, pa se uvijek ponove potez po potez.
- „Uredi tablu“: izbor širine i visine (2 do 20) i klik na tačke koje se izbacuju; „Nova partija“ počinje igru na toj tabli.
- Partija se može sačuvati, otvoriti i pregledati potez po potez, dugmadima ili strelicama na tastaturi.

## Kako AI igra

- **Pretraga.** Negamax (MinMax) s alfa-beta odsijecanjem, iterativnim produbljivanjem i transpozicionom tabelom. Pretraga ide dubinu po dubinu dok ne potroši zadati broj pozicija, pa potez uvijek postoji. Najbolji potez s prethodne dubine se proba prvi, što ubrzava odsijecanje.
- **Koji potezi se gledaju.** Na praznoj tabli 20 × 20 dozvoljenih trouglova ima 10 482 124, pa pretraga ne može gledati sve. Kad ih je najviše 200, gleda sve, od najmanjih. Inače gleda male trouglove, koji stanu u kvadrat 3 × 3 tačke i troše najmanje table, i trouglove koji zatvore 3 do 10 slobodnih tačaka i tako odvoje dio table u zasebnu igru.
- **Procjena pozicije.** Kad pretraga stane prije kraja partije, AI broji male trouglove koji još mogu stati, svaki u svom bloku 2 × 2 tačke, tako da se nikoja dva ne dodiruju. Ako je broj neparan, pozicija je dobra za igrača na potezu. Ideja je da se pred kraj partije igra svodi na takve male poteze, pa odlučuje parnost.
- **Solver.** Kad se odigra trougao, nestaju on i svi dozvoljeni potezi koji ga dodiruju, a svi ostali potezi ostaju dozvoljeni. Zato su grupe poteza koji se međusobno ne dodiruju nezavisne igre: svaka dobije Grundy vrijednost, a vrijednosti se kombinuju XOR-om. Pozicija je dobijena tačno kad zbir nije 0. Grupe istog oblika (pomjerene, okrenute ili preslikane) računaju se samo jednom. AI bira potez solverom kad pozicija ima najviše 200 dozvoljenih poteza, a unutar pretrage solver rješava pozicije sa najviše 60 poteza.
- **Vrijeme po potezu.** U eksperimentima AI umjesto vremena dobija fiksan broj pozicija po potezu, pa partija ispadne ista na svakom računaru. Broj je izmjeren (`src/measure_speed.py`) kao medijan pozicija koje AI obiđe u zadatom vremenu na Apple M3: 0,1 s na 6 × 6 (1535 pozicija), 0,25 s na 10 × 10 (5675) i 0,5 s na 20 × 20 (1775). Veća tabla dobija više vremena jer je svaki korak pretrage na njoj sporiji, a vremena su izabrana tako da 3000 partija eksperimenta 5.1 traje manje od dva sata na 8 jezgara. U aplikaciji se bira vrijeme: 0,5 s, 1 s ili 2 s.

Razmatrane i odbačene mogućnosti:

- pretraga svih dozvoljenih poteza: na velikim tablama ne bi završila ni prvu dubinu;
- dijeljenje table na geometrijske regione za tačno rješenje: solver umjesto toga dijeli same poteze na grupe koje se ne dodiruju, što je tačno i kad regioni nisu odvojeni linijama;
- vrijeme po potezu u eksperimentima: broj obiđenih pozicija zavisi od brzine računara, pa rezultat ne bi bio ponovljiv;
- FastAPI umjesto Flaska: server ima samo tri jednostavne rute, pa je Flask dovoljan;
- SVG umjesto canvasa za tablu: canvas crta cijelu tablu kao jednu sliku, pa stranica ne mora voditi 400 elemenata;
- uv umjesto pipa: pip je već instaliran uz Python.

Pravila su napisana dva puta: sporo i čitljivo (`src/reference_rules.py`) i brzo u Numbi (`src/rules.py`), da se brza verzija može provjeriti prema sporoj.

## Rezultati

| Tabla | AI prvi | AI drugi | Ukupno |
|---|---|---|---|
| 6 × 6 | 488/500 | 490/500 | 978/1000 |
| 10 × 10 | 497/500 | 494/500 | 991/1000 |
| 20 × 20 | 492/500 | 492/500 | 984/1000 |

- 5.1, AI protiv slučajnog igrača (tabela iznad): svaki poraz je objašnjen. Greške koje solver može ocijeniti su popravljene, a preostali porazi su odlučeni u otvaranju, dok pozicija ima više od 200 dozvoljenih poteza. Izvještaj: `results/e51/izvjestaj.md`.
- 5.2, table s neparnom stranicom: na malim tablama AI kao prvi igrač uvijek igra optimalno; na 7 × 7 i 9 × 9 ponekad gubi, najčešće protiv jačeg AI. Izvještaj: `results/e52/izvjestaj.md`.
- 5.3, po izboru: male parne table riješene tačno (na svim riješenim pobjeđuje prvi igrač) i AI na posebnim tablama s izbačenim tačkama (157 od 160 pobjeda). Izvještaj: `results/e53/izvjestaj.md`.
- Ponovljivost: svaka 20. partija iz svih eksperimenata odigrana je ponovo i ispala ista (`results/repeat_check.md`).

## Eksperimenti

```
python src/measure_speed.py          # zadato vrijeme po potezu u broj pozicija, results/budgets.json
python src/experiment_51.py trial    # kratka proba, procjena trajanja
python src/experiment_51.py          # 5.1: AI protiv slučajnog igrača, results/e51/
python src/experiment_51.py check    # 5.1 ponovo za prvih 100 partija po tabli, s trenutnim AI, results/e51/after_fix/
python src/explain_losses.py results/e51/lost   # prva greška AI u svakoj izgubljenoj partiji i njen uzrok
python src/experiment_52.py trial    # kratka proba eksperimenta 5.2
python src/experiment_52.py          # 5.2: AI kao prvi igrač na tablama s neparnom stranicom, results/e52/
python src/experiment_53.py          # 5.3: male parne table riješene tačno i AI na posebnim tablama, results/e53/
python src/check_repeat.py           # svaku 20. partiju odigra ponovo i provjeri da je ista, results/repeat_check.md
```

Svaka partija se sačuva čim se završi. Ako se pokretanje prekine, `python src/experiment_51.py summary` (ili isto za 5.2) napravi tabelu od već sačuvanih partija.

## Kod

- `src/board.py`: tabla i stanje svake tačke (slobodna, iskorištena, izbačena)
- `src/reference_rules.py`: pravila napisana sporo i čitljivo; to je specifikacija
- `src/rules.py`: ista pravila, brza, u Numbi; moraju davati iste odgovore kao spora
- `src/seeds.py`: seed, da se svaka partija može ponoviti
- `src/random_player.py`: slučajni igrač, kod kojeg je svaki dozvoljen potez jednako vjerovatan
- `src/candidates.py`: potezi koje pretraga gleda: svi dozvoljeni kad ih je malo, inače mali trouglovi i trouglovi koji zatvore 3 do 10 tačaka
- `src/evaluation.py`: procjena pozicije kad pretraga stane prije kraja partije
- `src/search.py`: alfa-beta pretraga s iterativnim produbljivanjem i transpozicionom tabelom; kad pozicija ima najviše 200 dozvoljenih poteza, potez bira solver, a unutar pretrage solver rješava pozicije sa najviše 60
- `src/solver.py`: tačno rješenje pozicije preko Grundy vrijednosti i lista svih dobitnih poteza
- `src/ai_player.py`: AI igrač
- `src/api.py`: provjera poteza, stanje partije i potez računara za stranicu
- `src/server.py`: lokalni Flask server; `/api/ai-move` vraća potez računara
- `src/games.py`: cijele partije za eksperimente
- `src/opponents.py`: protivnici za eksperiment 5.2: slučajni, pohlepni, zamka sa solverom i AI sa četiri puta više pozicija
- `src/explain_losses.py`: za izgubljenu partiju nađe prvu grešku AI i njen uzrok
- `src/check_repeat.py`: provjera da se sačuvane partije ponove potez po potez iz istog seeda
- `src/measure_speed.py`, `src/experiment_51.py`, `src/experiment_52.py`, `src/experiment_53.py`: mjerenje brzine i eksperimenti 5.1, 5.2 i 5.3
- `src/static/`: stranica s tablom na canvasu, u izgledu stare geodetske karte; `menu.js` je početni meni, `draw.js` crta tablu, `app.js` vodi igru
