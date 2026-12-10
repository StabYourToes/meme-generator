# Meme Generator

Preprosta spletna aplikacija za izdelavo memov. Uporabnik naloži sliko, vpiše zgornji in spodnji tekst, aplikacija pa vrne novo sliko s klasičnim meme tekstom (bele velike črke s črno obrobo).

## Tehnologije

- **Python 3.14**
- **Flask** – spletni okvir
- **Pillow** – obdelava slik
- **Docker** – kontejnerizacija

## Struktura projekta

```
meme-generator/
├── app.py                 # Flask aplikacija in obdelava slike
├── templates/index.html   # HTML obrazec in prikaz mema
├── requirements.txt       # Python odvisnosti
├── Dockerfile             # navodila za gradnjo Docker slike
├── docker-compose.yml     # zagon z docker compose
└── .github/workflows/     # GitHub Actions (preverjanje gradnje)
```

## Zagon z Dockerjem

Potrebuješ nameščen [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
# 1. gradnja slike
docker build -t meme-generator .

# 2. zagon kontejnerja
docker run -p 5000:5000 meme-generator
```

Aplikacija je dostopna na <http://localhost:5000>.

### Zagon z docker compose

```bash
docker compose up --build
```

Ustavitev: `docker compose down`

## Uporaba

1. Odpri <http://localhost:5000>.
2. Izberi sliko (PNG, JPG, GIF, WEBP, BMP; največ 10 MB).
3. Vpiši zgornji in/ali spodnji tekst.
4. Klikni **Generiraj meme** – meme se prikaže pod obrazcem, lahko ga tudi preneseš.

Na vrhu strani je oznaka, ki pove, ali aplikacija teče v Docker kontejnerju (prikazan je tudi ID kontejnerja).
