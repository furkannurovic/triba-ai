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

Zatim u pregledaču otvoriti http://127.0.0.1:5001. Partija se može sačuvati, otvoriti i pregledati potez po potez.

## Eksperimenti

```
python src/measure_speed.py          # zadato vrijeme po potezu u broj pozicija, results/budgets.json
python src/experiment_51.py trial    # kratka proba, procjena trajanja
python src/experiment_51.py          # 5.1: AI protiv slučajnog igrača, results/e51/
```

## Kod

- `src/board.py`: tabla i stanje svake tačke (slobodna, iskorištena, izbačena)
- `src/reference_rules.py`: pravila napisana sporo i čitljivo; to je specifikacija
- `src/rules.py`: ista pravila, brza, u Numbi; moraju davati iste odgovore kao spora
- `src/seeds.py`: seed, da se svaka partija može ponoviti
- `src/random_player.py`: slučajni igrač, kod kojeg je svaki dozvoljen potez jednako vjerovatan
- `src/candidates.py`: potezi koje pretraga gleda: svi dozvoljeni kad ih je malo, inače mali trouglovi i trouglovi koji zatvore 3 do 10 tačaka
- `src/evaluation.py`: procjena pozicije kad pretraga stane prije kraja partije
- `src/search.py`: alfa-beta pretraga s iterativnim produbljivanjem i transpozicionom tabelom
- `src/solver.py`: tačno rješenje pozicija sa najviše 60 dozvoljenih poteza (Grundy vrijednosti)
- `src/ai_player.py`: AI igrač
- `src/api.py`: provjera poteza i stanje partije za stranicu
- `src/server.py`: lokalni Flask server
- `src/games.py`: partije AI protiv slučajnog igrača za eksperimente
- `src/measure_speed.py`, `src/experiment_51.py`: mjerenje brzine i eksperiment 5.1
- `src/static/`: stranica s tablom na canvasu
