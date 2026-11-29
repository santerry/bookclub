# Bookclub

Bookclub on web-sovellus, jossa käyttäjät jakavat lukemiaan kirjoja ja arvostelevat niitä. Kirjasta tallennetaan nimi, kirjailija ja kuvaus. Sovelluksen käyttöliittymä on englanniksi.

## Sovelluksen toiminnot

- Käyttäjä voi luoda tunnuksen ja kirjautua sisään.
- Käyttäjä voi lisätä kirjoja sekä muokata ja poistaa omia kirjojaan.
- Käyttäjä näkee sovellukseen lisätyt kirjat ja voi avata yksittäisen kirjan oman sivun.
- Kirjoja voi hakea kirjan nimen tai kirjailijan perusteella.
- Käyttäjäsivu näyttää käyttäjän lisäämien kirjojen ja kirjoittamien arvostelujen määrän sekä listan käyttäjän lisäämistä kirjoista.
- Kirjalle voi valita luokitteluja: genre (esim. Fantasy, Science fiction, Biography) ja formaatti (esim. Paperback, Audiobook). Luokat on määritelty tietokannassa, ja kummankin luokittelun kohdalla voi valita yhden tai useamman vaihtoehdon.
- Käyttäjä voi kirjoittaa kirjalle arvostelun, jossa on arvosana 1-5 ja valinnainen kommentti. Kirjan sivulla näkyvät arvostelut ja arvosanojen keskiarvo, ja keskiarvo näkyy myös etusivun listassa.

Pääasiallinen tietokohde on **kirja** ja toissijainen tietokohde on **arvostelu**.

## Tietoturva

- Salasanat tallennetaan tietokantaan hash-muodossa.
- Kaikki SQL-komennot käyttävät parametreja.
- Muokkaus ja poisto on sallittu vain kirjan lisänneelle käyttäjälle, ja oikeudet tarkastetaan palvelimella.
- Lomakkeiden syötteet tarkastetaan palvelimella ennen tallennusta.
- Lomakkeissa on CSRF-suojaus.

## Sovelluksen testaaminen

Tarvitset Pythonin (sovellus on kehitetty versiolla 3.14) ja Git-ohjelman.

1. Hae koodi ja siirry sen hakemistoon: `git clone https://github.com/santerry/bookclub.git` ja sen jälkeen `cd bookclub`
2. Luo virtuaaliympäristö ja ota se käyttöön. Linuxissa ja macOS:ssä: `python3 -m venv venv` ja `source venv/bin/activate`. Windowsissa (Git Bash): `python -m venv venv` ja `source venv/Scripts/activate`
3. Asenna Flask: `pip install flask`
4. Luo tietokanta: `python init_db.py` (vaihtoehtoisesti `sqlite3 database.db < schema.sql`)
5. Käynnistä sovellus: `flask run`
6. Avaa selaimessa osoite `http://127.0.0.1:5000`

### Kokeiluohje

1. Luo kaksi tunnusta (Register). Toisen tunnuksen voi käyttää yksityisessä selainikkunassa.
2. Kirjaudu ensimmäisellä tunnuksella, lisää kirja (Add a book) ja valitse sille genre ja formaatti.
3. Kirjaudu toisella tunnuksella ja kirjoita kirjalle arvostelu. Huomaat, että toisen käyttäjän kirjaa ei voi muokata tai poistaa.
4. Kokeile hakua etusivulla sekä käyttäjäsivua (My page tai kirjan sivun Added by -linkki).

### Tietokannan nollaus

Tiedosto `database.db` ei kuulu repositorioon. Jos tietokannan rakenne muuttuu tai haluat aloittaa alusta, poista `database.db` ja suorita `python init_db.py` uudelleen.
