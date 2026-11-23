from app.core.database import execute_query, execute_update


# clasa pentru datele de contact ale clientilor (telefon, email etc)
class ContactClient:
    def __init__(self, id_contact=None, id_client=None, tip_contact="telefon", valoare="", principal=False):
        self.id_contact = id_contact
        self.id_client = id_client
        self.tip_contact = tip_contact  # telefon, email, fax
        self.valoare = valoare
        self.principal = bool(principal)

    # ia toate contactele pentru un client
    @staticmethod
    def get_by_client(client_id):
        sql = "SELECT * FROM CONTACT_CLIENT WHERE id_client = %s ORDER BY principal DESC"
        randuri = execute_query(sql, (client_id,))
        return [ContactClient(**r) for r in randuri]

    # ia contactul principal al unui client
    @staticmethod
    def get_principal(client_id):
        sql = "SELECT * FROM CONTACT_CLIENT WHERE id_client = %s AND principal = TRUE LIMIT 1"
        randuri = execute_query(sql, (client_id,))
        return ContactClient(**randuri[0]) if randuri else None

    # adauga un contact nou
    @staticmethod
    def adauga(id_client, tip_contact, valoare, principal=False):
        if principal:
            execute_update("UPDATE CONTACT_CLIENT SET principal = FALSE WHERE id_client = %s", (id_client,))
        sql = """
            INSERT INTO CONTACT_CLIENT (id_client, tip_contact, valoare, principal)
            VALUES (%s, %s, %s, %s)
        """
        id_nou = execute_update(sql, (id_client, tip_contact, valoare, bool(principal)))
        sql_get = "SELECT * FROM CONTACT_CLIENT WHERE id_contact = %s"
        randuri = execute_query(sql_get, (id_nou,))
        return ContactClient(**randuri[0]) if randuri else None

    # sterge un contact
    @staticmethod
    def sterge(id_contact):
        sql = "DELETE FROM CONTACT_CLIENT WHERE id_contact = %s"
        return execute_update(sql, (id_contact,))

    def __repr__(self):
        return f"<ContactClient {self.tip_contact}: {self.valoare}>"
