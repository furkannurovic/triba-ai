# Dnevnik

## Dan 1

Napravljena je tabla sa stanjima tačaka: slobodna, blokirana i izbačena. Pravila igre su napisana dva puta, sporo i čitljivo u `reference_rules.py` i brzo u Numbi u `rules.py`. Dodati su nasumični igrač i sjeme za ponovljive partije. Za instalaciju se koristi pip sa `requirements.txt`, uz Python 3.12 ili noviji.

## Dan 2

Napravljen je Flask server koji provjerava poteze i vraća stanje partije. Stranica crta tablu na canvasu i omogućava igru čovjek protiv čovjeka. Dodat je prvi AI igrač: alfa-beta pretraga s ograničenjem broja pozicija ili vremena. Kad je dozvoljenih poteza mnogo, pretraga gleda samo male trouglove, a poziciju procjenjuje po parnosti broja malih trouglova koji još mogu stati.

## Dan 3

Dodat je solver koji tačno rješava pozicije sa najviše 60 dozvoljenih poteza, pa AI pred kraj partije igra savršeno. Pretraga sada gleda i trouglove koji zatvore 3 do 10 slobodnih tačaka. Vrijeme po potezu je pretvoreno u fiksan broj pozicija, da se eksperimenti mogu tačno ponoviti. U eksperimentu 5.1 AI je protiv slučajnog igrača pobijedio u 978 od 1000 partija na 6 × 6, 991 na 10 × 10 i 984 na 20 × 20. Partija se može sačuvati, otvoriti i pregledati potez po potez.

## Dan 4

Svaki poraz iz eksperimenta 5.1 je objašnjen alatom koji nađe prvu grešku AI: 17 od 47 poraza su greške u pozicijama sa 109 do 194 dozvoljena poteza, a ostali su odlučeni ranije, u većim pozicijama. AI sada bira potez solverom kad pozicija ima najviše 200 dozvoljenih poteza i u svih 17 tih pozicija igra dobitni potez. Dodati su protivnici: pohlepni, zamka sa solverom i AI sa četiri puta više pozicija. U eksperimentu 5.2 AI kao prvi igrač na malim neparnim tablama nijednom nije pogriješio, a na 7 × 7 i 9 × 9 gubi rijetko protiv slabijih protivnika i u oko polovini partija protiv jačeg AI. Partije eksperimenata se sada čuvaju čim se završe.

## Dan 5

U eksperimentu 5.3 solver je tačno riješio parne table od 2 × 2 do 2 × 12 i 4 × 4, i na svima pobjeđuje prvi igrač, a 4 × 6 i 6 × 6 nije riješio za 10 minuta. Na četiri posebne table s izbačenim tačkama AI je pobijedio slučajnog igrača u 157 od 160 partija. Stranica je dobila novi izgled, kao stara geodetska karta. Dodata je igra protiv računara i računar protiv računara, s izborom vremena po potezu. Uređivač table omogućava izbor dimenzija i izbacivanje tačaka klikom.

## Dan 6

Cijela aplikacija je provjerena u pregledaču: igra dva igrača, protiv računara, računar protiv računara, uređivač table, pregled i otvaranje partije. Popravljene su tri greške na stranici: pad pri otvaranju fajla koji nije partija, oznaka odbijenog poteza koja je ostajala na tabli i gubitak izbačenih tačaka dok se upisuje veličina table. Dodata je provjera ponovljivosti koja svaku 20. partiju iz eksperimenata odigra ponovo iz istog seeda. Sve ponovo odigrane partije, njih 221, ispale su iste potez po potez, a 6 ponovo riješenih parnih tabli dalo je ista rješenja.

## Dan 7

Projekat je instaliran od nule iz čiste kopije repozitorijuma, tačno po uputstvu iz README-a, i server, potez računara i proba eksperimenta 5.1 rade. README je dobio opis kako AI igra: pretragu, izbor kandidata, procjenu pozicije, solver i zašto je vrijeme po potezu zamijenjeno brojem pozicija. Dodat je spisak razmatranih i odbačenih mogućnosti i pregled rezultata svih eksperimenata. Na kraju je projekat provjeren prema svim zahtjevima zadatka. U aplikaciji računar sada među jednako dobrim potezima bira slučajno, pa partije računar protiv računara nisu uvijek iste.
