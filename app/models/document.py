from app.core.database import execute_query, execute_update


# clasa pentru documente si acte atasate la dosar
class Document:
    def __init__(self, id_document=None, id_dosar=None, id_utilizator=None, denumire="", tip_document="cerere", cale_fisier="", data_incarcare=None):
        self.id_document = id_document
        self.id_dosar = id_dosar
        self.id_utilizator = id_utilizator
        self.denumire = denumire
        self.tip_document = tip_document  # cerere, intampinare, probatoriu, hotarare
        self.cale_fisier = cale_fisier
        self.data_incarcare = data_incarcare

    # cauta document dupa id
    @staticmethod
    def get_by_id(document_id):
        sql = "SELECT * FROM DOCUMENT WHERE id_document = %s"
        randuri = execute_query(sql, (document_id,))
        return Document(**randuri[0]) if randuri else None

    # ia toate documentele unui dosar
    @staticmethod
    def get_by_dosar(dosar_id):
        sql = "SELECT * FROM DOCUMENT WHERE id_dosar = %s ORDER BY data_incarcare DESC"
        randuri = execute_query(sql, (dosar_id,))
        return [Document(**r) for r in randuri]

    # adauga document nou la dosar
    @staticmethod
    def adauga(id_dosar, id_utilizator, denumire, tip_document, cale_fisier):
        sql = """
            INSERT INTO DOCUMENT (id_dosar, id_utilizator, denumire, tip_document, cale_fisier, data_incarcare)
            VALUES (%s, %s, %s, %s, %s, NOW())
        """
        id_nou = execute_update(sql, (id_dosar, id_utilizator, denumire, tip_document, cale_fisier))
        return Document.get_by_id(id_nou)

    # sterge un document din baza de date
    @staticmethod
    def sterge(document_id):
        sql = "DELETE FROM DOCUMENT WHERE id_document = %s"
        return execute_update(sql, (document_id,))

    # ia toate documentele unui client (prin dosarele sale)
    @staticmethod
    def get_documente_client(id_client):
        sql = """
            SELECT doc.id_document, doc.id_dosar, doc.denumire, doc.tip_document, doc.cale_fisier, doc.data_incarcare,
                   d.numar_dosar, u.nume, u.prenume
            FROM DOCUMENT doc
            JOIN DOSAR d ON doc.id_dosar = d.id_dosar
            LEFT JOIN UTILIZATOR u ON doc.id_utilizator = u.id_utilizator
            WHERE d.id_client = %s
            ORDER BY doc.data_incarcare DESC
        """
        return execute_query(sql, (id_client,))

    def __repr__(self):
        return f"<Document {self.denumire} ({self.tip_document})>"
