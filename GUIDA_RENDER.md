# Guida Deploy su Render.com

## Passo 1: Crea un account Render

1. Vai su **https://render.com**
2. Clicca **Get Started** / **Sign Up**
3. Registrati con GitHub (consigliato) o email.

---

## Passo 2: Prepara i file (metodo più semplice)

Hai due modi:

### Metodo A — Upload diretto (più veloce per iniziare)

1. Scarica tutti i file di questa cartella:
   - `app.py`
   - `index.html`
   - `agencies_data.json`
   - `agency_pins.json`
   - `requirements.txt`
   - `render.yaml` (opzionale)

2. Crea un file ZIP con questi file.

### Metodo B — GitHub (consigliato a lungo termine)

1. Crea un nuovo repository su GitHub (pubblico o privato).
2. Carica tutti i file sopra.
3. Render si collegherà direttamente al repo.

---

## Passo 3: Crea il Web Service su Render

1. Nella dashboard di Render clicca **New +** → **Web Service**.
2. Scegli:
   - Se hai GitHub: collega il repository.
   - Se hai lo ZIP: usa **Deploy a static site** no, meglio **Web Service** e poi “Upload” oppure carica su GitHub prima.
3. Impostazioni principali:

| Campo | Valore |
|-------|--------|
| **Name** | mappatura-spazi (o come preferisci) |
| **Runtime** | Python 3 |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2` |
| **Instance Type** | Free (per iniziare) |

4. Clicca **Create Web Service**.

Render inizierà a buildare e deployare. Ci mette 2-5 minuti.

---

## Passo 4: Ottieni l’URL

Quando il deploy è finito vedrai un URL tipo:

```
https://mappatura-spazi.onrender.com
```

Questo è il link da dare alle agenzie.

---

## Passo 5: Testa

1. Apri l’URL.
2. Prova a entrare con un’agenzia e il suo PIN (es. `2B TORINO S.N.C.` + `224256`).
3. Inserisci qualche dato e ricarica la pagina: devono restare salvati.

---

## Note importanti

### Persistenza dei dati (importante)
Sul piano **Free** di Render il filesystem è temporaneo: se il servizio si riavvia o fai un nuovo deploy, il file `mapping.db` può essere cancellato.

**Soluzioni:**
- Per uso reale: passa a un piano a pagamento e aggiungi un **Disk** persistente, oppure usa PostgreSQL (Render lo offre).
- Per test/prototipo: va bene così.

### PIN delle agenzie
I PIN sono nel file `agency_pins.json`. Distribuiscili privatamente a ciascuna agenzia.

### Aggiornare l’app
- Se usi GitHub: fai push delle modifiche → Render rideploya automaticamente.
- Se hai caricato lo ZIP: dovrai ricreare il servizio o caricare di nuovo.

### Piano Free
Il servizio free si “addormenta” dopo 15 minuti di inattività. Il primo accesso dopo l’inattività impiega 30-50 secondi (cold start). È normale.

---

## Comandi utili (se usi GitHub)

```bash
# Nella cartella dei file
git init
git add .
git commit -m "Mappatura spazi - prima versione"
git remote add origin https://github.com/TUO-USER/mappatura-spazi.git
git push -u origin main
```

Poi su Render colleghi quel repository.
