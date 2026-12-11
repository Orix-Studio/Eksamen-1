# EKSAMEN VIDEO #
https://gokstadakademietas-my.sharepoint.com/:v:/g/personal/noa_hol535_gokstadakademiet_no/IQC5eJ-NPRvESKMOIFV0kz4vAb8OEWEILmCE0Tfj17DD-gg?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=DOWEs0
# GITHUB REPO #
https://github.com/Orix-Studio/Eksamen-1



### OPPGAVE 1 ###

## Hensiktsmessige endringer i SQL-datatyper ##
owners.email: Legge til UNIQUE for å hindre flere brukere på samme e-post
owners.phone: Legge til UNIQUE for å hindre flere brukere på samme telefonnummer


## Kort forklaring av hvordan tabellene er satt opp (ref. diagrammer) ##

# OWNERS:
owners.owner_id er satt til INT AUTO_INCREMENT PRIMARY KEY slik at hver owner har sin egen unike ID som blir tildelt av SQL i stigende rekkefølge fra 1 og oppover. Dette er også nødvendig for at FOREIGN KEY i tabellen pets.owner_id ikke har mulighet til å få flere eiere på samme owners.owner_id (error).
(owners.phone & owners.email) har fått attributet UNIQUE. Dette er for å hindre flere kontoer med samme epost og telefonnummer. Dette er standard-praksis i fleste systemer.
owners.name har bare NOT NULL ettersom navn kan være like, og ikke har så stor betydning for appen. Navn har begrensning på 100 tegn. 

# PETS:
pets.pet_id er satt til INT AUTO_INCREMENT PRIMARY KEY slik at hvert dyr har sin egen unike ID som blir tildelt av SQL i stigende rekkefølge fra 1 og oppover. Dette er også nødvendig for at FOREIGN KEY i tabellen stays.pet_id ikke har mulighet til å få flere dyr på samme pets.pet_id (error).
pets.owner_id er en FOREIGN KEY mot owners.owners_id. Dette feltet skal fylles med owner_id til en eksisterende eier fra owners-tabellen.
(pets.name, pets.species & breed) er bare satt til string-felter med maks-begrensning på antall tegn. Disse feltene kan være like over flere rader, og kan variere. Disse feltene er mer informative, og ikke så funksjonelle for appen.

# ROOMS:
rooms.room_id er satt til INT AUTO_INCREMENT PRIMARY KEY slik at hvert rom har sin egen unike ID som blir tildelt av SQL i stigende rekkefølge fra 1 og oppover. Dette er også nødvendig for at FOREIGN KEY i tabellen stays.room_id ikke har mulighet til å få flere rom på samme rooms.room_id (error).
rooms.room_number er satt til string-felt, men kunne også vært INT i mange tilfeller. F.eks. hotell pleier å operere med 101, 201, 301 og oppover osv. for hver etasje. Jeg regner med at et romnummer kan innholde bokstaver i dette systemet ettersom feltet er string opptil 10 tegn. Romnummer kan f.eks. ha en avdelings-prefix: SYD-<num:int>
rooms.room_type er string-felt med begrensning på 40 tegn. Dette feltet er mer informativt for bruker av systemet, og har ikke så mye funksjonell betydning i appen.
rooms.room_rate er satt til desimal ettersom det er en pris. Dette desimaltallet kan være opptil 8 tall totalt, inkludert desimaler. To av maksimalt 8 tall er alltid desimaler. Det betyr at  Eksempler:
500,9 -------> 500,90
600 ---------> 600,00
0 ----------->   0,00
109,90 ------> 109,90
1920342,90 --> INVALID (over 8 tall)

# STAYS:
stays.stay_id er satt til INT AUTO_INCREMENT PRIMARY KEY slik at hvert opphold har sin egen unike ID som blir tildelt av SQL i stigende rekkefølge fra 1 og oppover. Dette har ingen nødvendighet ifbm. FOREIGN KEY som PRIMARY KEYS i de andre tabellene. PRIMARY KEY her bruker bl.a. for å identifisere hvert enkelt opphold med dens PRIMARY KEY ID som er unik for alle rader. Dette er veldig nyttig når vi skal endre eller slette en rad, så kan man bruke "WHERE stay_id = 1" for å endre/slette raden med stay_id:1.
stays.pet_id er en FOREIGN KEY til tabellen og feltet pets.pet_id. FOREIGN KEY matcher IDen opp mot IDen i pets-tabellen og passer på at den finnes.
stays.room_id er en FOREIGN KEY til tabellen og feltet rooms.room_id. FOREIGN KEY matcher IDen opp mot IDen i rooms-tabellen og passer på at den finnes.
(stays.check_in & stays.check_out) er datofelt som kun tar imot en dato som finnes. Disse feltene er mer informative for brukeren av systemer og har ingen funksjonell betydning i systemet.


## Rekkefølge av oppretting av tabeller ##
Viktig: Man må ikke opprette en tabell med FOREIGN KEYS til andre tabeller som enda ikke er opprettet, ettersom forbindelsen ikke da kan opprettes.

1. OWNERS: Denne oppretter jeg først ettersom denne ikke har noen FOREIGN KEY i en annen tabell som enda ikke er opprettet. Denne er derfor da helt OK å starte med å opprette. (INGEN KRAV)
2. PETS: Videre kan jeg opprette tabellen PETS som har én FOREIGN KEY til OWNERS.owner_id, som allerede er opprettet. (KREVER OWNERS TABELL)
3. ROOMS: Tabellen ROOMS har heller ingen FOREIGN KEY til noen annen tabell, og kunne derfor også vært opprettet som nummer 1 eller 2. (INGEN KRAV)
4. STAYS: Denne tabellen trenger at både PETS og ROOMS tabellene er opprettet, pga. FOREIGN KEYS til disse tabellene. PETS kan ikke opprettes før OWNERS, og STAYS kan ikke opprettes før ROOMS. Det betyr at alle 3 tabellene ovenfor må være opprettet før tabellen STAYS. Denne blir derfor naturligvis den siste tabellen som opprettes. (KREVER ROOMS & PETS->OWNERS).


## Tester i .sql filen ##
DESCRIBE:
Jeg har lagt inn DESCRIBE for alle tabeller i databasen for å printe ut attributer og regler for hvert felt i tabellen.

SELECT & JOIN:
Jeg har lagt inn SELECT * på alle tabellene ROOMS og OWNERS i databasen for å print alle felter per rad i tabellen.
På PETS har jeg brukt SELECT ...fields... FROM pets med JOIN owners for å hente ut eierdata i samme tabell. Dette bekrefter at FOREIGN KEY er riktig valgt, og finner riktig eier på owner_id.
PÅ STAYS har jeg brukt SELECT ...fields... FROM stays med JOIN rooms, pets og owners. Owners matcher på p.owner_id = o.owner_id. Pathen blir slik for å få data fra riktig eier: STAYS.pet_id -> PETS.pet_id -> PETS.owner_id -> OWNERS.owner_id


## OPPRETTE BRUKER MED PRIVILEGES ##
Til slutt i filen oppretter jeg en bruker med rettigheter for alle tabeller i databasen DYREPENSJONAT. Credentialsene til denne brukeren legger jeg inn i .env slik at jeg kan hente credentialsene for bruker, database, ip, port osv. inn til DB-configen senere.





### OPPGAVE 2 ###

## Organisering av filer ##
Jeg har valgt å lagre alle filer ifbm. web-applikasjonen inne i mappen dyrepensjonat_app (HTML, CSS, App-funksjoner, App-config og mediefiler)
- / Alle funksjoner (python)
- static/ CSS & Mediefiler
- templates/ Alle HTML-filer
I hovedmappen har jeg filer for database-konfigurering og database-spørringer (.env, db.py, dyrepensjonat_repo.py) og andre generelle filer (.gitignore, requirements.txt, README.md), og filen for å kjøre Web-appen (run.py).


## Funksjoner i appen (oppgavekrav) ##
- Oversiktsside over alle dyreopphold (/alle-opphold)
- Legge til en nytt opphold via skjema
- Redigering av et opphold (dyr, rom og datoer)
- Sletting av opphold
- Brukervennlig error-håndtering på alle funksjoner


## Funksjoner i appen (valgfritt tillegg) ##
- INNLOGGINGSSKJERM til appen (/)
- OVERSIKTSSIDE per Opphold, Rom, Eier og Dyr
- ENDRE DATA på alle Opphold, Rom, Eier og Dyr
- IN-PAGE ENDRINGER av data med flere individuelle skjemaer per side
- OPPRETTING av Rom, Eiere og Dyr med skjema
- BRUKERVENNELIG DESIGN (UI/UX)


## Generell endring- og error-handlingsforløp ##
1. Skjema sendes inn med endring (f.eks. /alle-opphold/ny)
2. Data fra skjema hentes til Python-funksjon (f.eks. stays.py)
3. Data valideres med en tilpasset valideringsfunksjon (f.eks. validation.py) -> IF_ERROR: Da stoppes videre funksjoner og en forståelig error-melding sendes tilbake til brukeren med flash(), og brukeren får prøve på nytt.
4. Data sendes inn i en SQL-funksjon fra repo (f.eks. dyrepensjonat_repo.py) -> IF_SQL_ERROR: Da plukkes erroren opp i Python med class Error(Exception) for å identifisere type error, og feilmeldingen vises med flash() til brukeren.
5. Hvis det ikke er noen error på input, vil endringen utføres og brukeren vil få beskjed med flash("msg", "success").


## Rettigheter og tilgang til database ##
Jeg har opprettet en bruker i databasen med tilgangene: SELECT, UPDATE, INSERT & DELETE på alle tabeller i databasen (Se database.sql).


## Github ##
Public Github Repo er satt opp og commits er lagret underveis.
https://github.com/Orix-Studio/Eksamen-1

## .gitignore ##
I denne filen har jeg lagt inn følgende filer, ettersom de inneholder sensitiv data som credentials for databasebruker med omfattende rettigheter:
.env
database.sql

## requirements.txt ##
Her ligger alle pakkene som er benyttet i prosjektet, og som trengs for at prosjektet skal kjøre normalt:
- mysql-connector-python
- python-dotenv
- flask
- pytest

## pytest.ini ##
Denne filen hjelper pytest med å vite hvor i mappestrukturen den skal kjøre pytest fra.
NB: Jeg har ikke satt opp noen tests for dette prosjektet, ettersom jeg har prioritert andre funksjoner og det ikke var et krav.



### BRUK AV KI ###
Jeg har kun benyttet KI til å forstå lange, omfattende errorer underveis i koden.
Jeg har ikke brukt KI til å lage funksjoner eller skrive kode.

Utførelse av Python- og SQL-funksjoner har jeg brukt tidligere oppgaver og studiemateriale for å løse.
HTML og CSS har jeg flere års erfaring med, og kan veldig godt.