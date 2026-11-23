from app.core.database import execute_query, execute_update


# clasa pentru facturi
class Factura:
    def __init__(self, id_factura=None, id_dosar=None, numar_factura="", data_emitere=None, suma_totala=0.0, stare="neachitata"):
        self.id_factura = id_factura
        self.id_dosar = id_dosar
        self.numar_factura = numar_factura
        self.data_emitere = data_emitere
        self.suma_totala = float(suma_totala)
        self.stare = stare  # achitata, platita_partial, neachitata

    # ia toate facturile emise
    @staticmethod
    def get_all():
        sql = "SELECT * FROM FACTURA ORDER BY data_emitere DESC"
        randuri = execute_query(sql)
        return [Factura(**r) for r in randuri]

    # cauta factura dupa id
    @staticmethod
    def get_by_id(factura_id):
        sql = "SELECT * FROM FACTURA WHERE id_factura = %s"
        randuri = execute_query(sql, (factura_id,))
        return Factura(**randuri[0]) if randuri else None

    # ia facturile restante (neplatite sau platite partial)
    @staticmethod
    def get_neachitate():
        sql = "SELECT * FROM FACTURA WHERE stare IN ('neachitata', 'platita_partial') ORDER BY data_emitere ASC"
        randuri = execute_query(sql)
        return [Factura(**r) for r in randuri]

    # ia facturile cu informatii complete despre dosar, client si sold restant
    @staticmethod
    def get_detalii_facturi(doar_neachitate=False):
        sql = """
            SELECT f.id_factura, f.id_dosar, f.numar_factura, f.data_emitere, f.suma_totala, f.stare,
                   d.numar_dosar, c.nume_denumire AS client,
                   COALESCE(SUM(p.suma_platita), 0) AS total_platit,
                   (f.suma_totala - COALESCE(SUM(p.suma_platita), 0)) AS rest_plata
            FROM FACTURA f
            JOIN DOSAR d ON f.id_dosar = d.id_dosar
            JOIN CLIENT c ON d.id_client = c.id_client
            LEFT JOIN PLATA p ON f.id_factura = p.id_factura
        """
        if doar_neachitate:
            sql += " GROUP BY f.id_factura, f.id_dosar, f.numar_factura, f.data_emitere, f.suma_totala, f.stare, d.numar_dosar, c.nume_denumire HAVING f.stare IN ('neachitata', 'platita_partial') ORDER BY f.data_emitere DESC"
        else:
            sql += " GROUP BY f.id_factura, f.id_dosar, f.numar_factura, f.data_emitere, f.suma_totala, f.stare, d.numar_dosar, c.nume_denumire ORDER BY f.data_emitere DESC"
        return execute_query(sql)

    # ia facturile emise pe un dosar
    @staticmethod
    def get_by_dosar(dosar_id):
        sql = "SELECT * FROM FACTURA WHERE id_dosar = %s ORDER BY data_emitere DESC"
        randuri = execute_query(sql, (dosar_id,))
        return [Factura(**r) for r in randuri]

    # emite o factura noua pe dosar
    @staticmethod
    def adauga(id_dosar, numar_factura, suma_totala):
        sql = """
            INSERT INTO FACTURA (id_dosar, numar_factura, data_emitere, suma_totala, stare)
            VALUES (%s, %s, CURRENT_DATE(), %s, 'neachitata')
        """
        id_nou = execute_update(sql, (id_dosar, numar_factura, suma_totala))
        return Factura.get_by_id(id_nou)

    # recalculeaza automat starea facturii in functie de totalul platit
    @staticmethod
    def actualizeaza_stare(factura_id):
        sql = """
            UPDATE FACTURA f
            SET stare = CASE 
                WHEN (SELECT COALESCE(SUM(suma_platita), 0) FROM PLATA WHERE id_factura = f.id_factura) >= f.suma_totala THEN 'achitata'
                WHEN (SELECT COALESCE(SUM(suma_platita), 0) FROM PLATA WHERE id_factura = f.id_factura) > 0 THEN 'platita_partial'
                ELSE 'neachitata'
            END
            WHERE f.id_factura = %s
        """
        execute_update(sql, (factura_id,))
        return Factura.get_by_id(factura_id)

    def __repr__(self):
        return f"<Factura {self.numar_factura}: {self.suma_totala} RON ({self.stare})>"
