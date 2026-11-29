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

## Suuri tietomäärä

Sovellusta on testattu suurella tietomäärällä tiedostojen `seed.py` ja `measure.py` avulla.

- `python seed.py` luo testidatan: 1 000 käyttäjää, 100 000 kirjaa (yhteensä noin 200 000 luokittelua) ja 1 000 000 arvostelua. Komento poistaa tietokannan nykyisen sisällön.
- `python measure.py` mittaa sivujen latausajat Flaskin testiasiakkaalla (`app.test_client()`). Luvut ovat kolmen pyynnön keskiarvoja ja kuvaavat sovelluksen omaa käsittelyaikaa ilman selainta ja verkkoyhteyttä. Skripti mittaa ensin ajat indeksien kanssa, poistaa sitten indeksit, mittaa ajat uudelleen ja luo indeksit lopuksi takaisin.
- Testin jälkeen tietokannan saa takaisin puhtaaseen tilaan komennoilla `rm database.db` ja `python init_db.py`.

### Tulokset

| Sivu | Indeksien kanssa | Ilman indeksejä | Nopeutus |
|---|---|---|---|
| Etusivu (`/`) | 0,005 s | 0,886 s | noin 180-kertainen |
| Etusivu, sivu 5000 (`/?page=5000`) | 0,004 s | 0,942 s | noin 240-kertainen |
| Haku (`/?query=book500`) | 0,014 s | 0,957 s | noin 70-kertainen |
| Kirjan sivu (`/books/500`) | 0,003 s | 0,083 s | noin 30-kertainen |
| Käyttäjäsivu (`/users/500`) | 0,002 s | 0,060 s | noin 30-kertainen |

Ilman indeksejä etusivun lataaminen kestää lähes sekunnin, koska jokaisen listassa näkyvän kirjan arvostelujen määrä ja keskiarvo lasketaan koko arvostelutaulusta (miljoona riviä). Indeksien kanssa sama sivu latautuu muutamassa millisekunnissa. Mittauksessa kaikki kolme indeksiä poistettiin yhdessä.

### Sivutus

Etusivun kirjalista on sivutettu: yhdellä sivulla näytetään 10 kirjaa (`LIMIT` ja `OFFSET`). Sivutus toimii myös hakutuloksille, ja hakusana säilyy sivujen välillä. Näin sivun latausaika ei kasva kirjojen määrän mukana, koska vain yksi sivullinen rivejä haetaan ja näytetään.

### Indeksit

- `idx_book_reviews` (`reviews (book_id)`): etusivun listaus laskee jokaiselle kirjalle arvostelujen määrän ja keskiarvon, ja kirjan sivu hakee kirjan arvostelut.
- `idx_user_books` (`books (user_id)`): käyttäjäsivu hakee käyttäjän kirjat ja laskee niiden määrän.
- `idx_user_reviews` (`reviews (user_id)`): käyttäjäsivu laskee käyttäjän kirjoittamien arvostelujen määrän.

### Rajoitukset

- Haku käyttää ehtoa `LIKE '%hakusana%'`, jota indeksi ei nopeuta, joten haku käy läpi koko kirjataulun. Sadalla tuhannella kirjalla haku kestää silti vain noin 14 ms.
- Kirjan sivulla näytetään kaikki kirjan arvostelut ja käyttäjäsivulla kaikki käyttäjän kirjat ilman sivutusta. Testidatassa niitä oli keskimäärin noin 10 ja noin 100, joten sivut pysyivät nopeina.
