#!/usr/bin/env python3
"""
Backend per Mappatura Spazi - Cellularline
Accessibile in remoto, dati condivisi per agenzia.
Isolamento: ogni agenzia accede solo ai propri dati tramite PIN.
"""
import json
import os
import sqlite3
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory, abort

app = Flask(__name__, static_folder='.')

# Percorsi
BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / 'mapping.db'
AGENCIES_JSON = BASE_DIR / 'agencies_data.json'
PINS_JSON = BASE_DIR / 'agency_pins.json'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS mapping (
            agency TEXT NOT NULL,
            pos_code TEXT NOT NULL,
            ganci_cl REAL DEFAULT 0,
            ganci_comp REAL DEFAULT 0,
            metri_cl REAL DEFAULT 0,
            metri_comp REAL DEFAULT 0,
            ganci_attuali REAL,
            metri_attuali REAL,
            prev_ganci_cl REAL,
            prev_ganci_comp REAL,
            prev_metri_cl REAL,
            prev_metri_comp REAL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (agency, pos_code)
        )
    ''')
    conn.commit()
    conn.close()

def load_agencies():
    if AGENCIES_JSON.exists():
        with open(AGENCIES_JSON, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def load_pins():
    if PINS_JSON.exists():
        with open(PINS_JSON, 'r', encoding='utf-8') as f:
            return {k: str(v) for k, v in json.load(f).items()}
    return {}

# Inizializza
init_db()
AGENCIES = load_agencies()
AGENCY_PINS = load_pins()

def check_pin(agency, pin):
    """Verifica che il PIN sia corretto per l'agenzia"""
    expected = AGENCY_PINS.get(agency)
    if not expected:
        return False
    return str(pin).strip() == expected

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    """Login: agenzia + PIN. Restituisce solo se corretto."""
    data = request.get_json() or {}
    agency = data.get('agency', '').strip()
    pin = str(data.get('pin', '')).strip()
    
    if agency not in AGENCIES:
        return jsonify({'error': 'Agenzia non trovata'}), 404
    
    if not check_pin(agency, pin):
        return jsonify({'error': 'PIN non valido'}), 401
    
    return jsonify({
        'status': 'ok',
        'agency': agency,
        'pos_count': AGENCIES[agency]['count']
    })

@app.route('/api/agencies-names')
def api_agencies_names():
    """Solo nomi delle agenzie (per autocomplete login), senza dati"""
    return jsonify(sorted(AGENCIES.keys()))

@app.route('/api/pos/<path:agency>')
def api_pos(agency):
    """Punti vendita di un'agenzia - richiede PIN"""
    pin = request.args.get('pin', '')
    if not check_pin(agency, pin):
        return jsonify({'error': 'Accesso negato'}), 401
    if agency not in AGENCIES:
        abort(404, 'Agenzia non trovata')
    return jsonify(AGENCIES[agency]['pos'])

@app.route('/api/data/<path:agency>', methods=['GET'])
def api_get_data(agency):
    """Dati di mappatura - richiede PIN"""
    pin = request.args.get('pin', '')
    if not check_pin(agency, pin):
        return jsonify({'error': 'Accesso negato'}), 401
    if agency not in AGENCIES:
        abort(404, 'Agenzia non trovata')
    
    conn = get_db()
    rows = conn.execute(
        'SELECT * FROM mapping WHERE agency = ?', (agency,)
    ).fetchall()
    conn.close()
    
    data = {}
    for row in rows:
        data[row['pos_code']] = {
            'ganci_cl': row['ganci_cl'],
            'ganci_comp': row['ganci_comp'],
            'metri_cl': row['metri_cl'],
            'metri_comp': row['metri_comp'],
            'ganci_attuali': row['ganci_attuali'],
            'metri_attuali': row['metri_attuali'],
            'prev_ganci_cl': row['prev_ganci_cl'],
            'prev_ganci_comp': row['prev_ganci_comp'],
            'prev_metri_cl': row['prev_metri_cl'],
            'prev_metri_comp': row['prev_metri_comp'],
            'updated_at': row['updated_at'],
        }
    return jsonify(data)

@app.route('/api/data/<path:agency>', methods=['POST'])
def api_save_data(agency):
    """Salva dati - richiede PIN"""
    data = request.get_json() or {}
    pin = str(data.get('pin', '')).strip()
    if not check_pin(agency, pin):
        return jsonify({'error': 'Accesso negato'}), 401
    if agency not in AGENCIES:
        abort(404, 'Agenzia non trovata')
    
    updates = data.get('data', {})
    
    conn = get_db()
    for pos_code, values in updates.items():
        # First get current to set as previous if changing
        cur = conn.execute('SELECT ganci_cl, ganci_comp, metri_cl, metri_comp FROM mapping WHERE agency=? AND pos_code=?', (agency, pos_code)).fetchone()
        prev_gcl = prev_gc = prev_mcl = prev_mc = None
        if cur:
            prev_gcl, prev_gc, prev_mcl, prev_mc = cur['ganci_cl'], cur['ganci_comp'], cur['metri_cl'], cur['metri_comp']

        conn.execute('''
            INSERT INTO mapping (agency, pos_code, ganci_cl, ganci_comp, metri_cl, metri_comp, ganci_attuali, metri_attuali, 
                                 prev_ganci_cl, prev_ganci_comp, prev_metri_cl, prev_metri_comp, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(agency, pos_code) DO UPDATE SET
                prev_ganci_cl = mapping.ganci_cl,
                prev_ganci_comp = mapping.ganci_comp,
                prev_metri_cl = mapping.metri_cl,
                prev_metri_comp = mapping.metri_comp,
                ganci_cl = excluded.ganci_cl,
                ganci_comp = excluded.ganci_comp,
                metri_cl = excluded.metri_cl,
                metri_comp = excluded.metri_comp,
                ganci_attuali = excluded.ganci_attuali,
                metri_attuali = excluded.metri_attuali,
                updated_at = CURRENT_TIMESTAMP
        ''', (
            agency, pos_code,
            values.get('ganci_cl') or 0,
            values.get('ganci_comp') or 0,
            values.get('metri_cl') or 0,
            values.get('metri_comp') or 0,
            values.get('ganci_attuali'),
            values.get('metri_attuali'),
            prev_gcl, prev_gc, prev_mcl, prev_mc
        ))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'updated': len(updates)})

@app.route('/api/summary/<path:agency>')
def api_summary(agency):
    """Riepilogo - richiede PIN"""
    pin = request.args.get('pin', '')
    if not check_pin(agency, pin):
        return jsonify({'error': 'Accesso negato'}), 401
    if agency not in AGENCIES:
        abort(404, 'Agenzia non trovata')
    
    conn = get_db()
    row = conn.execute('''
        SELECT 
            COUNT(*) as mapped,
            SUM(ganci_cl) as tot_ganci_cl,
            SUM(ganci_comp) as tot_ganci_comp,
            SUM(metri_cl) as tot_metri_cl,
            SUM(metri_comp) as tot_metri_comp
        FROM mapping WHERE agency = ?
    ''', (agency,)).fetchone()
    conn.close()
    
    return jsonify({
        'pos_totali': AGENCIES[agency]['count'],
        'pos_mappati': row['mapped'] or 0,
        'ganci_cl': row['tot_ganci_cl'] or 0,
        'ganci_comp': row['tot_ganci_comp'] or 0,
        'metri_cl': round(row['tot_metri_cl'] or 0, 1),
        'metri_comp': round(row['tot_metri_comp'] or 0, 1),
    })

if __name__ == '__main__':
    print("Avvio server Mappatura Spazi...")
    print(f"Agenzie caricate: {len(AGENCIES)}")
    print(f"PIN configurati: {len(AGENCY_PINS)}")
    print(f"Database: {DB_PATH}")
    app.run(host='0.0.0.0', port=5000, debug=True)
