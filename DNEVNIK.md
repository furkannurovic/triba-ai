# Dnevnik

## Dan 1

Napravljena je tabla sa stanjima tačaka: slobodna, blokirana i izbačena. Pravila igre su napisana dva puta, sporo i čitljivo u `reference_rules.py` i brzo u Numbi u `rules.py`. Dodati su nasumični igrač i sjeme za ponovljive partije. Za instalaciju se koristi pip sa `requirements.txt`, uz Python 3.12 ili noviji.

## Dan 2

Napravljen je Flask server koji provjerava poteze i vraća stanje partije. Stranica crta tablu na canvasu i omogućava igru čovjek protiv čovjeka. Dodat je prvi AI igrač: alfa-beta pretraga s ograničenjem broja pozicija ili vremena. Kad je dozvoljenih poteza mnogo, pretraga gleda samo male trouglove, a poziciju procjenjuje po parnosti broja malih trouglova koji još mogu stati.

## Dan 3

Dodat je solver koji tačno rješava pozicije sa najviše 60 dozvoljenih poteza, pa AI pred kraj partije igra savršeno. Pretraga sada gleda i trouglove koji zatvore 3 do 10 slobodnih tačaka. Vrijeme po potezu je pretvoreno u fiksan broj pozicija, da se eksperimenti mogu tačno ponoviti. Pokrenut je eksperiment 5.1 sa 1000 partija po tabli protiv slučajnog igrača. Partija se može sačuvati, otvoriti i pregledati potez po potez.
