# Mappatura Spazi - Cellularline

Web app per la mappatura di ganci e metri (Cellularline vs Competitors) sui punti vendita di elettronica di consumo.

## Isolamento dati

**Ogni agenzia vede e modifica solo i propri punti vendita.**

- Accesso tramite **nome agenzia + PIN dedicato** (6 cifre).
- Senza PIN corretto non è possibile vedere i dati di nessun'altra agenzia.
- I collaboratori della stessa agenzia condividono gli stessi dati in tempo reale.

I PIN sono in `agency_pins.json`. Distribuiscili privatamente a ciascuna agenzia.

## Caratteristiche

- Accesso remoto via browser
- Dati condivisi in tempo reale tra collaboratori della stessa agenzia
- Calcolo automatico dei totali con warning se non coincidono con la "situazione attuale"
- Export CSV
- Protezione obbligatoria con PIN

## Avvio locale (per test)

```bash
pip install -r requirements.txt
python app.py
```

Poi apri http://localhost:5000

## Deploy in produzione

### Render.com (consigliato)

1. Crea un account su [render.com](https://render.com)
2. Crea un nuovo **Web Service**
3. Carica i file (o collega un repository)
4. Impostazioni:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
5. Deploy. Riceverai un URL pubblico.

### Altre opzioni

Railway, Fly.io, PythonAnywhere o VPS con gunicorn + nginx.

## File importanti

- `app.py` — backend Flask
- `index.html` — frontend
- `agencies_data.json` — elenco punti vendita per agenzia
- `agency_pins.json` — PIN di accesso per ogni agenzia
- `mapping.db` — database SQLite (creato automaticamente)
- `requirements.txt` — dipendenze

## Sicurezza

- Ogni richiesta API (lettura/scrittura) verifica il PIN.
- Non è possibile elencare o accedere ai dati di altre agenzie.
- Per maggiore sicurezza in produzione puoi spostare i PIN in variabili d'ambiente.
