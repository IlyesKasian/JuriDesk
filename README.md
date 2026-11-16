# JuriDesk

Aplicatie pentru gestiunea unui cabinet de avocatura, facuta pentru proiectul la disciplina Proiectarea Bazelor de Date.

## Despre ce e vorba

JuriDesk ajuta un cabinet de avocatura sa tina toata evidenta intr-un singur loc, fara foi sau tabele separate:
- clientii si datele lor de contact
- dosarele din cabinet si in ce stadiu sunt (fond, apel, recurs, inchis)
- instantele unde se judeca dosarele (judecatorii, tribunale, curti de apel)
- sedintele de judecata (termenele) si intalnirile programate cu clientii
- actele si probele incarcate la fiecare dosar
- facturile emise si platile facute de clienti (integral sau in rate)

## Tehnologii folosite

- Baza de date: MySQL (rulat prin Laragon)
- Backend: Python 3
- Driver: PyMySQL (folosit cu DictCursor ca sa lucreze usor cu dictionare)

## Structura fisierelor

- `app/core/` - configurarea si functiile simple de conectare la MySQL (`config.py`, `database.py`)
- `app/models/` - cele 14 modele care corespund exact cu tabelele din baza de date
- `db/schema/` - scriptul DDL care creeaza baza de date si tabelele (`schema.sql`)
- `db/seed/` - datele de test (`seed.sql`)
- `db/views/` - vederea pentru dosarele active (`v_dashboard_dosare_active.sql`)
- `db/queries/` - cele 20 de interogari SQL facute pentru proiect
- `db/diagrams/` - diagramele Draw.io (Model ER, Logic si Use Case)
- `docs/` - documentatia proiectului in format Word
- `main.py` - scriptul principal de rulare si verificare

## Cum se porneste

1. Porneste MySQL din Laragon (pe portul 3306, user `root`, fara parola).
2. Deschide HeidiSQL sau phpMyAdmin si ruleaza scripturile in ordinea asta:
   - `db/schema/schema.sql` (creeaza baza `juridesk_db` si tabelele)
   - `db/views/v_dashboard_dosare_active.sql` (creeaza vederea)
   - `db/seed/seed.sql` (populeaza cu datele de test)
3. Instaleaza libraria daca nu o ai deja:
   ```powershell
   pip install pymysql
   ```
4. Porneste scriptul:
   ```powershell
   python main.py
   ```

## Autor

Ilyes Kasian  
Calculatoare - UTCN CUNBM Baia Mare
