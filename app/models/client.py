from app.core.database import execute_query, execute_update


# clasa pentru clienti
class Client:
    def __init__(self, id_client=None, tip_client="PF", nume_denumire="", cnp_cui="", adresa=None, data_inregistrare=None, id_utilizator=None):
        self.id_client = id_client
        self.tip_client = tip_client  # PF (fizica) sau PJ (juridica)
        self.nume_denumire = nume_denumire
        self.cnp_cui = cnp_cui
        self.adresa = adresa
        self.data_inregistrare = data_inregistrare
        self.id_utilizator = id_utilizator

    # ia toti clientii din baza de date
    @staticmethod
    def get_all():
        sql = "SELECT * FROM CLIENT ORDER BY nume_denumire"
        randuri = execute_query(sql)
        return [Client(**r) for r in randuri]

    # cauta client dupa id
    @staticmethod
    def get_by_id(client_id):
        sql = "SELECT * FROM CLIENT WHERE id_client = %s"
        randuri = execute_query(sql, (client_id,))
        return Client(**randuri[0]) if randuri else None

    # cauta dupa CNP sau CUI (pentru verificare dubluri)
    @staticmethod
    def get_by_cnp_cui(cnp_cui):
        sql = "SELECT * FROM CLIENT WHERE cnp_cui = %s"
        randuri = execute_query(sql, (cnp_cui,))
        return Client(**randuri[0]) if randuri else None

    # cauta clientul asociat unui cont de utilizator
    @staticmethod
    def get_by_utilizator(id_utilizator):
        sql = "SELECT * FROM CLIENT WHERE id_utilizator = %s"
        randuri = execute_query(sql, (id_utilizator,))
        return Client(**randuri[0]) if randuri else None

    # cautare rapida dupa nume sau cnp/cui
    @staticmethod
    def cauta(text):
        sql = """
            SELECT * FROM CLIENT 
            WHERE nume_denumire LIKE %s OR cnp_cui LIKE %s
            ORDER BY nume_denumire
        """
        termen = f"%{text}%"
        randuri = execute_query(sql, (termen, termen))
        return [Client(**r) for r in randuri]

    # adauga un client nou
    @staticmethod
    def adauga(tip_client, nume_denumire, cnp_cui, adresa=None, id_utilizator=None):
        sql = """
            INSERT INTO CLIENT (tip_client, nume_denumire, cnp_cui, adresa, data_inregistrare, id_utilizator)
            VALUES (%s, %s, %s, %s, CURRENT_DATE(), %s)
        """
        id_nou = execute_update(sql, (tip_client, nume_denumire, cnp_cui, adresa, id_utilizator))
        return Client.get_by_id(id_nou)

    # actualizeaza datele de contact ale unui client
    @staticmethod
    def actualizeaza(client_id, nume_denumire, adresa=None):
        sql = "UPDATE CLIENT SET nume_denumire = %s, adresa = %s WHERE id_client = %s"
        execute_update(sql, (nume_denumire, adresa, client_id))
        return Client.get_by_id(client_id)

    def __repr__(self):
        return f"<Client {self.nume_denumire} ({self.tip_client})>"
