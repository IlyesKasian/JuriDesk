from app.core.database import execute_query, execute_update, get_transaction


# clasa pentru plati
class Plata:
    def __init__(self, id_plata=None, id_factura=None, id_utilizator=None, data_plata=None, suma_platita=0.0, metoda_plata="transfer bancar"):
        self.id_plata = id_plata
        self.id_factura = id_factura
        self.id_utilizator = id_utilizator
        self.data_plata = data_plata
        self.suma_platita = float(suma_platita)
        self.metoda_plata = metoda_plata  # transfer bancar, ordin de plata, card, numerar

    # cauta o plata dupa id
    @staticmethod
    def get_by_id(plata_id):
        sql = "SELECT * FROM PLATA WHERE id_plata = %s"
        randuri = execute_query(sql, (plata_id,))
        return Plata(**randuri[0]) if randuri else None

    # ia toate incasarile facute pe o factura
    @staticmethod
    def get_by_factura(factura_id):
        sql = "SELECT * FROM PLATA WHERE id_factura = %s ORDER BY data_plata ASC"
        randuri = execute_query(sql, (factura_id,))
        return [Plata(**r) for r in randuri]

    # totalul incasarilor din luna curenta pe metode de plata
    @staticmethod
    def get_total_incasat_luna():
        sql = """
            SELECT 
                metoda_plata,
                COUNT(id_plata) AS numar_tranzactii,
                SUM(suma_platita) AS total_incasat
            FROM PLATA
            WHERE MONTH(data_plata) = MONTH(CURRENT_DATE())
              AND YEAR(data_plata) = YEAR(CURRENT_DATE())
            GROUP BY metoda_plata
            ORDER BY total_incasat DESC
        """
        return execute_query(sql)

    # inregistreaza plata noua si face update automat la starea facturii intr-o singura tranzactie atomica
    @staticmethod
    def inregistreaza(id_factura, id_utilizator, suma_platita, metoda_plata="transfer bancar"):
        sql_plata = """
            INSERT INTO PLATA (id_factura, id_utilizator, data_plata, suma_platita, metoda_plata)
            VALUES (%s, %s, NOW(), %s, %s)
        """
        sql_update_factura = """
            UPDATE FACTURA f
            SET stare = CASE 
                WHEN (SELECT COALESCE(SUM(suma_platita), 0) FROM PLATA WHERE id_factura = f.id_factura) >= f.suma_totala THEN 'achitata'
                ELSE 'platita_partial'
            END
            WHERE f.id_factura = %s
        """
        with get_transaction() as cursor:
            cursor.execute(sql_plata, (id_factura, id_utilizator, suma_platita, metoda_plata))
            new_id = cursor.lastrowid
            cursor.execute(sql_update_factura, (id_factura,))

        return Plata.get_by_id(new_id)

    def __repr__(self):
        return f"<Plata #{self.id_plata}: {self.suma_platita} RON ({self.metoda_plata})>"
