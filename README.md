# Ruokaresepti

Ruokaresepti on web-sovellus, jossa käyttäjät voivat jakaa,
selata ja etsiä ruokareseptejä sekä kommentoida muiden
käyttäjien reseptejä.

Sovelluksen pääasiallinen tietokohde on ruokaresepti ja
toissijainen tietokohde on resepttiin liittyvä kommentti.

## Ominaisuudet

- Käyttäjä voi luoda tunnuksen, kirjautua sisään ja kirjautua ulos.
- Käyttäjä vahvistaa salasanansa rekisteröitymisen yhteydessä.
- Kirjautunut käyttäjä voi lisätä reseptejä.
- Käyttäjä voi muokata ja poistaa omia reseptejään.
- Resepti sisältää nimen, ainekset ja valmistusohjeen.
- Käyttäjä voi selata kaikkien käyttäjien lisäämiä reseptejä.
- Käyttäjä voi etsiä reseptejä niiden nimen perusteella.
- Jokaisella reseptillä on oma sivu.
- Käyttäjä voi valita reseptille luokitteluja:
    - Ruoan tyyppi: alkuruoka, pääruoka tai jälkiruoka.
    - Ruokavalio: laktoositon, gluteeniton tai vegaaninen.
- Käyttäjä voi muuttaa omien reseptiensä luokitteluja.
- Kirjautunut käyttäjä voi kommentoida muiden käyttäjien reseptejä.
- Kommentit näkyvät reseptisivulla yhdessä kirjoittajan
  käyttäjätunnuksen kanssa.
- Käyttäjäsivu näyttää käyttäjän reseptien ja kommenttien
  lukumäärän sekä listan käyttäjän lisäämistä resepteistä.
- Reseptin poistaminen poistaa myös siihen liittyvät kommentit
  ja luokitteluyhteydet.
- Sovelluksessa tarkistetaan käyttäjän lähettämät lomaketiedot
  ja näytetään virheellisistä syötteistä ilmoituksia.
- Sovelluksen ulkoasu on toteutettu itse HTML:llä ja CSS:llä.

## Käytetyt teknologiat

- Python
- Flask
- SQLite
- SQL
- HTML
- CSS
- Jinja
- Git ja GitHub

## Asennus ja käynnistäminen

### 1. Lataa sovellus GitHubista

1. Avaa projektin GitHub-repositorio.
2. Paina vihreää Code-painiketta.
3. Valitse Download ZIP.
4. Pura ladattu ZIP-tiedosto haluamaasi kansioon.
5. Avaa purettu projektikansio terminaalissa.

### 2. Luo ja aktivoi virtuaaliympäristö

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Asenna Flask

Kun virtuaaliympäristö on aktivoitu, suorita:

```bash
python -m pip install flask
```

### 4. Alusta tietokanta

Suorita projektin pääkansiossa:

```bash
python init_db.py
```

Tietokanta alustetaan vain ensimmäisellä asennuskerralla.

### 5. Määritä Flaskin salainen avain

Windows PowerShell:

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

Linux:

```bash
export SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
```

Salainen avain pitää määrittää uudelleen, jos sovellus
käynnistetään uudessa terminaali-istunnossa.

### 6. Käynnistä sovellus

Suorita projektin pääkansiossa:

```bash
python -m flask run
```

Avaa sovellus selaimessa osoitteessa:

http://127.0.0.1:5000

## Sovelluksen testaaminen

1. Luo kaksi käyttäjätunnusta.
2. Kirjaudu sisään ensimmäisellä käyttäjätunnuksella.
3. Lisää uusi resepti ja valitse sille ruoan tyyppi sekä
   haluamasi ruokavalioluokittelut.
4. Tarkista, että resepti ja sen luokittelut näkyvät etusivulla.
5. Kokeile reseptin hakemista hakukentällä.
6. Muokkaa reseptin tietoja ja luokitteluja.
7. Tarkista, että muutokset tallentuvat.
8. Avaa oma profiili ja tarkista reseptien lukumäärä
   sekä reseptilista.
9. Kirjaudu ulos ja kirjaudu sisään toisella käyttäjätunnuksella.
10. Avaa ensimmäisen käyttäjän resepti ja lisää siihen kommentti.
11. Tarkista, että kommentti näkyy reseptisivulla.
12. Avaa oma profiili ja tarkista kommenttien lukumäärä.
13. Varmista, ettei toinen käyttäjä voi muokata tai poistaa
    ensimmäisen käyttäjän reseptiä.
14. Kirjaudu takaisin ensimmäisellä käyttäjätunnuksella.
15. Poista resepti ja tarkista, että poistaminen onnistuu.
16. Kokeile virheellisiä lomaketietoja ja tarkista,
    että niiden tallentaminen estetään.