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

## Kod

- `src/board.py`: tabla i stanje svake tačke (slobodna, iskorištena, izbačena)
- `src/reference_rules.py`: pravila napisana sporo i čitljivo; to je specifikacija
- `src/rules.py`: ista pravila, brza, u Numbi; moraju davati iste odgovore kao spora
- `src/seeds.py`: seed, da se svaka partija može ponoviti
- `src/random_player.py`: slučajni igrač, kod kojeg je svaki dozvoljen potez jednako vjerovatan
