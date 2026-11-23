from app.core.database import execute_query, execute_update


# clasa pentru intalniri si consultatii cu clientii
class Intalnire:
    def __init__(self, id_intalnire=None, id_dosar=None, data_intalnire=None, locatie=None, subiect=""):
        self.id_intalnire = id_intalnire
        self.id_dosar = id_dosar
        self.data_intalnire = data_intalnire
        self.locatie = locatie
        self.subiect = subiect

    # cauta intalnire dupa id
    @staticmethod
    def get_by_id(intalnire_id):
        sql = "SELECT * FROM INTALNIRE WHERE id_intalnire = %s"
        randuri = execute_query(sql, (intalnire_id,))
        return Intalnire(**randuri[0]) if randuri else None

    # ia toate intalnirile pentru un dosar
    @staticmethod
    def get_by_dosar(dosar_id):
        sql = "SELECT * FROM INTALNIRE WHERE id_dosar = %s ORDER BY data_intalnire DESC"
        randuri = execute_query(sql, (dosar_id,))
        return [Intalnire(**r) for r in randuri]

    # ia intalnirile viitoare (implicit din urmatoarele 7 zile)
    @staticmethod
    def get_viitoare(zile=7):
        sql = """
            SELECT * FROM INTALNIRE 
            WHERE data_intalnire BETWEEN NOW() AND DATE_ADD(NOW(), INTERVAL %s DAY)
            ORDER BY data_intalnire ASC
        """
        randuri = execute_query(sql, (zile,))
        return [Intalnire(**r) for r in randuri]

    # programeaza o intalnire noua
    @staticmethod
    def adauga(id_dosar, data_intalnire, locatie, subiect):
        sql = """
            INSERT INTO INTALNIRE (id_dosar, data_intalnire, locatie, subiect)
            VALUES (%s, %s, %s, %s)
        """
        id_nou = execute_update(sql, (id_dosar, data_intalnire, locatie, subiect))
        return Intalnire.get_by_id(id_nou)

    # ia detalii despre intalniri cu date despre dosar, client si avocati
    @staticmethod
    def get_detalii_viitoare():
        sql = """
            SELECT i.id_intalnire, i.id_dosar, i.data_intalnire, i.locatie, i.subiect,
                   d.numar_dosar, c.nume_denumire AS client,
                   GROUP_CONCAT(CONCAT(u.nume, ' ', u.prenume) SEPARATOR ', ') AS avocat_nume
            FROM INTALNIRE i
            LEFT JOIN DOSAR d ON i.id_dosar = d.id_dosar
            LEFT JOIN CLIENT c ON d.id_client = c.id_client
            LEFT JOIN INTALNIRE_AVOCAT ia ON i.id_intalnire = ia.id_intalnire
            LEFT JOIN AVOCAT a ON ia.id_avocat = a.id_avocat
            LEFT JOIN UTILIZATOR u ON a.id_utilizator = u.id_utilizator
            GROUP BY i.id_intalnire, i.id_dosar, i.data_intalnire, i.locatie, i.subiect, d.numar_dosar, c.nume_denumire
            ORDER BY i.data_intalnire ASC
        """
        return execute_query(sql)

    def __repr__(self):
        return f"<Intalnire #{self.id_intalnire}: {self.subiect} la {self.data_intalnire}>"
