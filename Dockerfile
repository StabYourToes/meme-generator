# Uradna osnovna slika s Pythonom 3.14 (slim = manjsa velikost)
FROM python:3.14-slim

# Delovni direktorij v kontejnerju
WORKDIR /app

# Namestimo pisavo za tekst na memih (DejaVu Sans Bold)
RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Najprej kopiramo samo requirements.txt, da Docker lahko uporabi cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopiramo preostale datoteke projekta
COPY . .

# Okoljske spremenljivke
ENV PORT=5000 \
    RUNNING_IN_DOCKER=1 \
    PYTHONUNBUFFERED=1

# Port, na katerem posluša aplikacija
EXPOSE 5000

# Ukaz za zagon aplikacije
CMD ["python", "app.py"]
