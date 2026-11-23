from app.core.database import execute_query, execute_update, get_transaction


# clasa pentru salvarea predictiilor AI la nivel de factura
class PredictiePlata:
    def __init__(self, id_predictie=None, id_factura=None, id_metrica=None, probabilitate_plata_la_timp=None, valoare_prezisa=None, clasa_prezisa="", data_predictie=None):
        self.id_predictie = id_predictie
        self.id_factura = id_factura
        self.id_metrica = id_metrica
        self.probabilitate_plata_la_timp = float(probabilitate_plata_la_timp) if probabilitate_plata_la_timp is not None else None
        self.valoare_prezisa = float(valoare_prezisa) if valoare_prezisa is not None else None
        self.clasa_prezisa = clasa_prezisa
        self.data_predictie = data_predictie

    @staticmethod
    def get_all():
        sql = "SELECT * FROM PREDICTIE_PLATA ORDER BY data_predictie DESC"
        randuri = execute_query(sql)
        return [PredictiePlata(**r) for r in randuri]

    @staticmethod
    def get_by_id(predictie_id):
        sql = "SELECT * FROM PREDICTIE_PLATA WHERE id_predictie = %s"
        randuri = execute_query(sql, (predictie_id,))
        return PredictiePlata(**randuri[0]) if randuri else None

    @staticmethod
    def get_by_factura(factura_id):
        sql = "SELECT * FROM PREDICTIE_PLATA WHERE id_factura = %s ORDER BY data_predictie DESC"
        randuri = execute_query(sql, (factura_id,))
        return [PredictiePlata(**r) for r in randuri]

    @staticmethod
    def get_by_metrica(metrica_id):
        sql = "SELECT * FROM PREDICTIE_PLATA WHERE id_metrica = %s ORDER BY id_predictie ASC"
        randuri = execute_query(sql, (metrica_id,))
        return [PredictiePlata(**r) for r in randuri]

    # returneaza lista de predictii cu detalii factura si client pentru afisare in Treeview
    @staticmethod
    def get_detalii_predictii(metrica_id=None, doar_neachitate=False):
        sql = """
            SELECT p.id_predictie, p.id_factura, f.numar_factura, c.nume_denumire AS client,
                   c.tip_client, f.suma_totala, f.stare, p.probabilitate_plata_la_timp,
                   p.valoare_prezisa, p.clasa_prezisa, p.data_predictie
            FROM PREDICTIE_PLATA p
            JOIN FACTURA f ON p.id_factura = f.id_factura
            JOIN DOSAR d ON f.id_dosar = d.id_dosar
            JOIN CLIENT c ON d.id_client = c.id_client
        """
        conditions = []
        params = []
        if metrica_id:
            conditions.append("p.id_metrica = %s")
            params.append(metrica_id)
        else:
            # Afiseaza strict predictiile din ultima rulare
            conditions.append("p.id_metrica = (SELECT MAX(id_metrica) FROM METRICI_MODEL)")

        if doar_neachitate:
            conditions.append("f.stare IN ('neachitata', 'platita_partial')")

        if conditions:
            sql += " WHERE " + " AND ".join(conditions)

        sql += " ORDER BY p.id_predictie ASC"
        return execute_query(sql, tuple(params) if params else None)

    @staticmethod
    def adauga(id_factura, id_metrica, probabilitate_plata_la_timp=None, valoare_prezisa=None, clasa_prezisa=""):
        sql = """
            INSERT INTO PREDICTIE_PLATA (id_factura, id_metrica, probabilitate_plata_la_timp, valoare_prezisa, clasa_prezisa, data_predictie)
            VALUES (%s, %s, %s, %s, %s, NOW())
        """
        id_nou = execute_update(sql, (id_factura, id_metrica, probabilitate_plata_la_timp, valoare_prezisa, clasa_prezisa))
        return PredictiePlata.get_by_id(id_nou)

    @staticmethod
    def salveaza_batch(predictii_list):
        if not predictii_list:
            return 0

        sql = """
            INSERT INTO PREDICTIE_PLATA (id_factura, id_metrica, probabilitate_plata_la_timp, valoare_prezisa, clasa_prezisa, data_predictie)
            VALUES (%s, %s, %s, %s, %s, NOW())
        """
        with get_transaction() as cursor:
            for item in predictii_list:
                cursor.execute(sql, (
                    item["id_factura"],
                    item["id_metrica"],
                    item.get("probabilitate_plata_la_timp"),
                    item.get("valoare_prezisa"),
                    item.get("clasa_prezisa", "")
                ))
        return len(predictii_list)

    def __repr__(self):
        return f"<PredictiePlata Factura #{self.id_factura}: {self.clasa_prezisa} (Prob: {self.probabilitate_plata_la_timp})>"
