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

- Način igre: dva igrača, protiv računara (čovjek bira da li igra prvi ili drugi) i računar protiv računara, s pauzom.
- Vrijeme računara po potezu: 0,5 s, 1 s ili 2 s.
- „Uredi tablu“: izbor širine i visine (2 do 20) i klik na tačke koje se izbacuju; „Nova partija“ počinje igru na toj tabli.
- Partija se može sačuvati, otvoriti i pregledati potez po potez, dugmadima ili strelicama na tastaturi.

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
- `src/static/`: stranica s tablom na canvasu, u izgledu stare geodetske karte; `draw.js` crta tablu, `app.js` vodi igru
