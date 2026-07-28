\# MimicFAQ Bot - Versione Multi-Server



Bot Discord per gestire FAQ separate per ogni server.



\## Struttura Cartella
MimicFAQ/

├── bot.py

├── database.py

├── .env

├── requirements.txt

├── README.md

└── mimicfaq.db (creato automaticamente)


\## Comandi Disponibili



\### Per tutti:

\- `/faq <chiave>` → Mostra la FAQ

\- `/faq\_lista` → Elenco di tutte le FAQ del server

\- `/faq\_cerca <parola>` → Ricerca nelle FAQ



\### Solo chi ha "Gestisci Server":

\- `/faq\_aggiungi` → Apre modale per creare FAQ

\- `/faq\_modifica <chiave>` → Modifica una FAQ esistente

\- `/faq\_elimina <chiave>` → Elimina con conferma



\## Come eseguire in locale



1\. `python -m pip install discord.py python-dotenv`

2\. Crea `.env` con `DISCORD\_TOKEN=tuo\_token`

3\. `python bot.py`



\## Deploy su Railway (prossimo passo)



Ti farò una guida specifica quando sarai pronto.



\## Note Importanti



\- Ogni server ha le sue FAQ indipendenti.

\- Solo chi ha il permesso \*\*"Manage Server"\*\* può aggiungere/modificare/eliminare.

\- Il database è in SQLite per ora (lo cambieremo in PostgreSQL su Railway).



\---



\*\*Creato per te - Luglio 2026\*\*

