import sqlite3
import os
from datetime import datetime

DB_PATH = "mimicfaq.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS faq (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            guild_id        TEXT    NOT NULL,
            chiave          TEXT    NOT NULL,
            titolo          TEXT    NOT NULL,
            risposta        TEXT    NOT NULL,
            categoria       TEXT    DEFAULT 'generale',
            tag             TEXT    DEFAULT '',
            creato_da       TEXT    DEFAULT '',
            data_creazione  TEXT    DEFAULT '',
            utilizzi        INTEGER DEFAULT 0,
            UNIQUE(guild_id, chiave)
        )
    """)
    conn.commit()
    conn.close()
    print("✅ Database Multi-Server inizializzato!")

def aggiungi_faq(guild_id, chiave, titolo, risposta, categoria, tag, creato_da):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO faq (guild_id, chiave, titolo, risposta, categoria, tag, creato_da, data_creazione)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (str(guild_id), chiave.lower().strip(), titolo, risposta, categoria, tag,
              str(creato_da), datetime.now().strftime("%d/%m/%Y %H:%M")))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_faq(guild_id, chiave):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM faq WHERE guild_id = ? AND chiave = ?", 
                   (str(guild_id), chiave.lower().strip()))
    row = cursor.fetchone()
    conn.close()
    return row

def get_tutte_faq(guild_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM faq WHERE guild_id = ? ORDER BY categoria, chiave", 
                   (str(guild_id),))
    rows = cursor.fetchall()
    conn.close()
    return rows

def modifica_faq(guild_id, chiave, titolo, risposta, categoria, tag):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE faq 
        SET titolo = ?, risposta = ?, categoria = ?, tag = ?
        WHERE guild_id = ? AND chiave = ?
    """, (titolo, risposta, categoria, tag, str(guild_id), chiave.lower().strip()))
    updated = cursor.rowcount
    conn.commit()
    conn.close()
    return updated > 0

def elimina_faq(guild_id, chiave):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM faq WHERE guild_id = ? AND chiave = ?", 
                   (str(guild_id), chiave.lower().strip()))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted > 0

def incrementa_utilizzi(guild_id, chiave):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE faq SET utilizzi = utilizzi + 1 WHERE guild_id = ? AND chiave = ?", 
                   (str(guild_id), chiave.lower().strip()))
    conn.commit()
    conn.close()

def cerca_faq(guild_id, parola):
    conn = get_connection()
    cursor = conn.cursor()
    p = f"%{parola.lower()}%"
    cursor.execute("""
        SELECT * FROM faq 
        WHERE guild_id = ? 
        AND (LOWER(chiave) LIKE ? OR LOWER(titolo) LIKE ? OR LOWER(tag) LIKE ?)
        ORDER BY categoria, chiave
    """, (str(guild_id), p, p, p))
    rows = cursor.fetchall()
    conn.close()
    return rows