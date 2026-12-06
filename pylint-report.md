# Pylint-raportti

Koodin laatua on tarkistettu Pylint-työkalulla (versio 4.1.4, Python 3.14.7). Tarkistus on tehty kaikille repositorion Python-tiedostoille komennolla

`pylint app.py books.py users.py reviews.py db.py config.py seed.py measure.py init_db.py test_app.py`

## Pylintin palaute sovelluksen lopullisesta versiosta

    ------------------------------------
    Your code has been rated at 10.00/10

## Ilmoitukset

Pylint ei anna sovelluksen lopullisesta versiosta yhtään ilmoitusta, joten ei ole ilmoituksia, joiden korjaamatta jättämistä pitäisi perustella.

## Kehityksen aikana korjatut ilmoitukset

Pylintiä käytettiin sovelluksen kehityksen aikana, ja seuraavat ilmoitukset korjattiin koodista:

- `missing-module-docstring` ja `missing-function-docstring` (kaikki tiedostot): jokaiselle moduulille ja funktiolle lisättiin lyhyt docstring.
- `dangerous-default-value` (`db.py`): funktioiden `execute` ja `query` oletusarvona oli muokattava lista `params=[]`. Se vaihdettiin muuttumattomaan tuplaan `params=()`.
- `invalid-name` (`config.py`): vakio `secret_key` nimettiin uudelleen muotoon `SECRET_KEY`.
- `unspecified-encoding` (`init_db.py` ja `measure.py`): tiedoston avaukseen lisättiin `encoding="utf-8"`.

## Huomio koodityylistä

Pylint ei tarkasta funktioiden välisiä tyhjiä rivejä. Koodissa on funktioiden välissä yksi tyhjä rivi kurssimateriaalin esimerkkikoodin tapaan.
