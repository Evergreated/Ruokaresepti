# Ruokaresepti

Aiheena on ruokaresepti esimerkkiaiheista. 

## Ominaisuudet:

- Sovelluksessa käyttäjät pystyvät jakamaan ruokareseptejään. Reseptissä lukee tarvittavat ainekset ja valmistusohje.
- Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään sovellukseen.
- Käyttäjä pystyy lisäämään reseptejä ja muokkaamaan ja poistamaan niitä.
- Käyttäjä näkee sovellukseen lisätyt reseptit.
- Käyttäjä pystyy etsimään reseptejä hakusanalla.
- Käyttäjäsivu näyttää, montako reseptiä käyttäjä on lisännyt ja listan käyttäjän lisäämistä resepteistä.
- Käyttäjä pystyy valitsemaan esimerkiksi seuraavia luokitteluja:
- Ruoan tyyppi: alkuruoka, pääruoka tai jälkiruoka
- Ruokavalio: laktoositon, gluteeniton tai vegaaninen
- Käyttäjä pystyy antamaan reseptille kommentin ja arvosanan. Reseptistä näytetään kommentit ja keskimääräinen arvosana.
- Tässä pääasiallinen tietokohde on ruokaresepti ja toissijainen tietokohde on kommentti reseptiin.


Ominaisuudet kopioitu esimerkkiaiheen ruokaresepti kohdasta. 



## Välipalautus 2 Update

### Tämän hetkisen vaiheen sovelluksessa on toimintoja: 
- Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään. 
- Käyttäjä pystyy kirjautumaan ulos.
- Kirjautunut käyttäjä pystyy lisäämään reseptejä.
- Käyttäjä pystyy muokkaamaan ja poistamaan omia reseptejään.
- Käyttäjä pystyy selaamaan kaikkien käyttäjien lisäämiä reseptejä.
- Käyttäjä pystyy etsimään reseptejä niiden nimellä. 
- Resepti sisältää nimen, ainekset ja valmistusohjeen. *


### Asennus ja käynnistäminen

#### 1. Lataa sovellus Githubista

1. Avaa projektin Github-repositorio 
2. Paina vihreää code painiketta
3. Valitse download ZIP
4. Pura ladattu ZIP tiedosto haluamasi kansioon
5. Avaa purettu projektikansio terminaalissa

#### 2. Luo virtuaaliympäristö

Terminaalissa: ```python -m venv venv```

Aktivoi virtuaaliympäristö: ```.venv\Scripts\Active.ps1``` 

Linuxissa ```python3 -m venv venv``` ```source venv/bin/activate```


#### Asenna Flask 

Kun virtuaaliympäristö on aktivoitu, suorita tämän: 
```python -m pip install flask```

#### Luo tietokanta
Suorita projektin pääkansiossa: 

```python init_db.py```

#### Määritä Flaskin salainen avain

Windows: ```$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"```
Linux ```export SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')```
### Sovelluksen testaaminen 


#### Käynnistä sovellus

Suorita: ```python -m flask run```



### Sovelluksen testaaminen

1. Luo uusi käyttäjätunnus Rekisteröidy-sivulla.
2. Kirjaudu sisään luomallasi tunnuksella.
3. Lisää uusi ruokaresepti.
4. Tarkista, että resepti näkyy etusivulla.
5. Muokkaa reseptiä ja tallenna muutokset.
6. Kokeile reseptien hakemista hakukentällä.
7. Poista lisäämäsi testiresepti.
8. Luo toinen käyttäjätunnus ja varmista, ettei sillä voi muokata tai poistaa ensimmäisen käyttäjän reseptejä.



## Välipalautus 4 Update

### Uudet ominaisuudet

Sovellukseen on lisätty seuraavat ominaisuudet:

- Käyttäjällä on oma käyttäjäsivu, jossa näkyvät käyttäjän lisäämien reseptien lukumäärä sekä lista hänen resepteistään.
- Jokaisella reseptillä on oma sivu, jossa näkyvät reseptin nimi, ainekset, valmistusohje ja kommentit. 
- Resepteille voi valita luokitteluja niitä lisättäessä, kuten ruoan tyyppi (alkuruoka, pääruoka ja jälkiruoka) ja ruokavalio (laktoositon, gluteeniton ja vegaaninen)
- Reseptille valitut luokittelut näkyvät etusivulla.
- Käyttäjä voi muuttaa reseptinsä luokitteluja myöhemmin. 
- Kirjautunut käyttäjä voi kommentoida toisen käyttäjän reseptiä. 
- Kommentit näkyvät reseptien omalla sivulla yhdessä kommentin kirjoittajan käyttäjätunnuksen kanssa.
- Reseptin poistaminen poistaa myös siihen liittyvät kommentit ja luokitteluyhteydet. 


### Uusien ominaisuuksien testaaminen

1. Luo kaksi käyttäjätunnusta esim käyttäjä A ja B.
2. Kirjaudu sisään käyttäjällä A ja lisää uusi resepti.
3. Valitse reseptille ruoan tyyppi ja haluamasi ruokavalioluokittelut. 
4. Tarkista, että resepti ja sen luokittelut näkyvät etusivulla.
5. Muokkaa reseptiä, vaihda luokitteluja ja tarkista, että muutokset tallentuvat.
6. Avaa käyttäjän A käyttäjäsivu ja tarkista reseptien lukumäärä sekä reseptilista.
7. Avaa reseptin oma sivu klikkaamalla reseptin nimeä.
8. Kirjaudu ulos ja kirjaudu sisään käyttäjällä B.
9. Avaa käyttäjän A resepti ja lisää siihen kommentti.
10. Tarkista, että kommentti näkyy reseptin omalla sivulla.
11. Varmista, ettei käyttäjä B voi muokata tai poistaa käyttäjän A reseptiä.
12. Kirjaudu takaisin käyttäjällä A ja poista resepti, johon käyttäjä B lisäsi kommentin.
13. Tarkista, että resepti poistuu onnistuneesti ilman virheilmoitusta.