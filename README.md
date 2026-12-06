# Bookclub

Bookclub on web-sovellus, jossa käyttäjät jakavat lukemiaan kirjoja ja arvostelevat niitä. Kirjasta tallennetaan nimi, kirjailija ja kuvaus. Sovelluksen käyttöliittymä on englanniksi.

## Sovelluksen toiminnot

- Käyttäjä voi luoda tunnuksen ja kirjautua sisään. Salasanan pitää olla vähintään 8 merkkiä pitkä, ja se syötetään kahteen kertaan.
- Käyttäjä voi lisätä kirjoja sekä muokata ja poistaa omia kirjojaan.
- Käyttäjä näkee sovellukseen lisätyt kirjat. Etusivun lista on sivutettu, ja jokaisella kirjalla on oma sivunsa, jolla näkyvät kirjan tiedot ja arvostelut. Kirjojen selaaminen ja hakeminen on tarkoituksella mahdollista ilman kirjautumista; kirjautuminen tarvitaan vasta kirjojen ja arvostelujen lisäämiseen, muokkaamiseen ja poistamiseen.
- Kirjoja voi hakea kirjan nimen tai kirjailijan perusteella.
- Käyttäjäsivu näyttää käyttäjän lisäämien kirjojen ja kirjoittamien arvostelujen määrän sekä listan käyttäjän lisäämistä kirjoista.
- Kirjalle voi valita luokitteluja: genre (esim. Fantasy, Science fiction, Biography) ja formaatti (esim. Paperback, Audiobook). Luokat on määritelty tietokannassa, ja kummankin luokittelun kohdalla voi valita yhden tai useamman vaihtoehdon.
- Käyttäjä voi kirjoittaa kirjalle arvostelun, jossa on arvosana 1-5 ja valinnainen kommentti. Jokainen käyttäjä voi kirjoittaa kirjasta yhden arvostelun (myös omasta kirjastaan), ja arvostelua voi muokata jälkeenpäin. Jos arvostelua on muokattu, sen kohdalla näkyy muokkausaika. Ajat tallennetaan palvelimen paikallisessa ajassa. Kirjan sivulla näkyvät arvostelut ja arvosanojen keskiarvo, ja keskiarvo näkyy myös etusivun listassa.
- Käyttäjän kirjoittamissa teksteissä rivinvaihdot näkyvät sivulla.
- Jos lomakkeen tiedoissa on virhe (esim. tyhjä otsikko), lomake näytetään uudelleen virheilmoituksen kanssa, ja käyttäjän syöttämät tiedot säilyvät lomakkeessa.

Pääasiallinen tietokohde on **kirja** ja toissijainen tietokohde on **arvostelu**.

## Tietoturva

- Salasanat tallennetaan tietokantaan hash-muodossa.
- Kaikki SQL-komennot käyttävät parametreja.
- Kirjan ja arvostelun muokkaus ja kirjan poisto on sallittu vain sen tekijälle, ja oikeudet tarkastetaan palvelimella.
- Lomakkeiden syötteet tarkastetaan palvelimella ennen tallennusta (pituudet, tyhjät ja pelkkiä välilyöntejä sisältävät kentät sekä luokittelujen ja arvosanan kelvollisuus). Syötteiden enimmäispituudet on määritelty vakioina tiedostossa `config.py`, ja samoja arvoja käytetään sekä lomakkeissa että palvelimen tarkistuksissa.
- Kirja ja sen luokittelut tallennetaan yhdessä transaktiossa, joten virhetilanteessa kirjaa ei tallenneta puutteellisena.
- Lomakkeissa on CSRF-suojaus.
- Sivut muodostetaan Flaskin sivupohjilla, jotka estävät käyttäjän kirjoittaman HTML-koodin suorittamisen (XSS).
- Virhetilanteissa (sivua ei löydy tai pääsy kielletty) käyttäjälle näytetään ymmärrettävä virhesivu.

## Sovelluksen rakenne

- `app.py`: sivupyyntöjen käsittelijät
- `books.py`, `users.py`, `reviews.py`: tietokantakyselyt
- `db.py`: tietokantayhteys ja apufunktiot (`query`, `execute` ja `execute_all`, joka suorittaa useita komentoja yhdessä transaktiossa)
- `config.py`: sovelluksen salainen avain, syötteiden pituusrajat ja sivun koko
- `schema.sql`: tietokannan rakenne, luokat ja indeksit. Tiedosto `init_db.py` luo tietokannan sen perusteella.
- `seed.py` ja `measure.py`: suuren tietomäärän testaus
- `test_app.py`: automaattiset testit
- `run.sh`, `test.sh` ja `setup_env.sh`: skriptit sovelluksen käynnistämiseen ja testien ajamiseen
- `templates/`: sivupohjat, `static/main.css`: ulkoasun tyylit

## Sovelluksen testaaminen

Tarvitset Pythonin ja Git-ohjelman. Sovellus on kehitetty Pythonin versiolla 3.14, ja se on testattu toimivaksi myös versiolla 3.10.

### Nopea käynnistys skriptillä

Linuxissa, macOS:ssä ja Windowsin Git Bashissa sovelluksen saa käyntiin yhdellä komennolla repositorion hakemistossa:

```
bash run.sh
```

Skripti luo tarvittaessa virtuaaliympäristön, asentaa Flaskin ja luo tietokannan, ja käynnistää sitten sovelluksen osoitteeseen `http://127.0.0.1:5000`. Vastaavasti `bash test.sh` ajaa automaattiset testit (ks. alla).

### Käynnistys käsin

1. Hae koodi ja siirry sen hakemistoon: `git clone https://github.com/santerry/bookclub.git` ja sen jälkeen `cd bookclub`
2. Luo virtuaaliympäristö ja ota se käyttöön. Linuxissa ja macOS:ssä: `python3 -m venv venv` ja `source venv/bin/activate`. Windowsissa (Git Bash): `python -m venv venv` ja `source venv/Scripts/activate`
3. Asenna Flask: `pip install flask`
4. Luo tietokanta: `python init_db.py` (vaihtoehtoisesti `sqlite3 database.db < schema.sql`)
5. Käynnistä sovellus: `flask run`
6. Avaa selaimessa osoite `http://127.0.0.1:5000`

### Automaattiset testit

Tiedostossa `test_app.py` on automaattisia testejä, jotka käyttävät Pythonin mukana tulevaa `unittest`-kirjastoa. Testit kattavat mm. rekisteröitymisen ja kirjautumisen, kirjojen lisäämisen, muokkaamisen ja poistamisen, oikeuksien ja CSRF-tunnisteen tarkastuksen, syötteiden tarkastuksen, haun, sivutuksen ja arvostelut. Jokainen testi käyttää omaa väliaikaista tietokantaa, joten testit eivät muuta tiedostoa `database.db`.

Testit ajetaan komennolla `bash test.sh` tai virtuaaliympäristössä komennolla `python -m unittest -v`.

### Kokeiluohje

1. Luo kaksi tunnusta (Register). Toisen tunnuksen voi käyttää yksityisessä selainikkunassa.
2. Kirjaudu ensimmäisellä tunnuksella, lisää kirja (Add a book) ja valitse sille genre ja formaatti.
3. Kirjaudu toisella tunnuksella ja kirjoita kirjalle arvostelu. Huomaat, että toisen käyttäjän kirjaa ei voi muokata tai poistaa, eikä samasta kirjasta voi kirjoittaa toista arvostelua. Kokeile myös muokata omaa arvosteluasi.
4. Kokeile hakua etusivulla sekä käyttäjäsivua (My page tai kirjan sivun Added by -linkki).

### Tietokannan nollaus

Tiedosto `database.db` ei kuulu repositorioon. Jos tietokannan rakenne muuttuu tai haluat aloittaa alusta, poista `database.db` ja suorita `python init_db.py` uudelleen.

## Suuri tietomäärä

Sovellusta on testattu suurella tietomäärällä tiedostojen `seed.py` ja `measure.py` avulla.

- `python seed.py` luo testidatan: 1 000 käyttäjää, 100 000 kirjaa (yhteensä noin 200 000 luokittelua) ja 1 000 000 arvostelua (enintään yksi arvostelu käyttäjää ja kirjaa kohden). Komento poistaa tietokannan nykyisen sisällön.
- `python measure.py` mittaa sivujen latausajat Flaskin testiasiakkaalla (`app.test_client()`). Luvut ovat kolmen pyynnön keskiarvoja ja kuvaavat sovelluksen omaa käsittelyaikaa ilman selainta ja verkkoyhteyttä. Skripti mittaa ensin ajat indeksien kanssa, poistaa sitten erillisesti luodut indeksit (`idx_book_reviews` ja `idx_user_books`), mittaa ajat uudelleen ja luo indeksit lopuksi takaisin.
- Testin jälkeen tietokannan saa takaisin puhtaaseen tilaan komennoilla `rm database.db` ja `python init_db.py`.

### Tulokset

| Sivu | Indeksien kanssa | Ilman indeksejä | Nopeutus |
|---|---|---|---|
| Etusivu (`/`) | 0,005 s | 0,715 s | noin 140-kertainen |
| Etusivu, sivu 5000 (`/?page=5000`) | 0,004 s | 0,723 s | noin 180-kertainen |
| Haku (`/?query=book500`) | 0,014 s | 0,745 s | noin 50-kertainen |
| Kirjan sivu (`/books/500`) | 0,003 s | 0,077 s | noin 25-kertainen |
| Käyttäjäsivu (`/users/500`) | 0,002 s | 0,010 s | noin 5-kertainen |

Nopeutus on laskettu pyöristetyistä ajoista, joten se on suuntaa antava.

Ilman indeksejä etusivun lataaminen kestää lähes sekunnin, koska jokaisen listassa näkyvän kirjan arvostelujen määrä ja keskiarvo lasketaan koko arvostelutaulusta (miljoona riviä). Haku on ilman indeksejä yhtä hidas, koska hakutulosten kirjoille lasketaan samat arvostelutiedot. Indeksien kanssa sama sivu latautuu muutamassa millisekunnissa.

Käyttäjäsivun ero on pieni, koska taulun `reviews` ehto `UNIQUE (user_id, book_id)` luo automaattisesti indeksin, jota ei voi poistaa mittauksen ajaksi. SQLite käyttää tätä indeksiä, kun arvosteluja haetaan käyttäjän perusteella. Mittauksessa poistettiin vain erillisesti luodut indeksit, joten käyttäjäsivun ilman indeksejä -aika sisältää enää kirjojen määrän laskemisen ilman indeksiä.

### Sivutus

Etusivun kirjalista on sivutettu: yhdellä sivulla näytetään 10 kirjaa (`LIMIT` ja `OFFSET`). Sivutus toimii myös hakutuloksille, ja hakusana säilyy sivujen välillä. Näin sivun latausaika ei kasva kirjojen määrän mukana, koska vain yksi sivullinen rivejä haetaan ja näytetään.

### Indeksit

- `idx_book_reviews` (`reviews (book_id)`): etusivun listaus laskee jokaiselle kirjalle arvostelujen määrän ja keskiarvon, ja kirjan sivu hakee kirjan arvostelut.
- `idx_user_books` (`books (user_id)`): käyttäjäsivu hakee käyttäjän kirjat ja laskee niiden määrän.
- `UNIQUE (user_id, book_id)` (taulu `reviews`): varmistaa, että käyttäjä voi arvostella kirjan vain kerran. Ehdon automaattisesti luoma indeksi nopeuttaa käyttäjäsivun arvostelujen laskemista ja sen tarkistamista, onko käyttäjä jo arvostellut kirjan, joten erillistä indeksiä `reviews (user_id)` ei tarvita.

### Rajoitukset

- Haku käyttää ehtoa `LIKE '%hakusana%'`, jota indeksi ei nopeuta, joten haku käy läpi koko kirjataulun. Sadalla tuhannella kirjalla haku kestää silti vain noin 14 ms.
- Kirjan sivulla näytetään kaikki kirjan arvostelut ja käyttäjäsivulla kaikki käyttäjän kirjat ilman sivutusta. Testidatassa niitä oli keskimäärin noin 10 ja noin 100, joten sivut pysyivät nopeina.

## Pylint

Koodin laatua on tarkistettu Pylint-työkalulla. Raportti löytyy tiedostosta [pylint-report.md](pylint-report.md).
