from app.core.database import execute_query, execute_update


# clasa pentru prezenta avocatilor la termene/sedinte (tabel de legatura M:N)
class TermenAvocat:
    def __init__(self, id_termen=None, id_avocat=None, prezenta_confirmata=False):
        self.id_termen = id_termen
        self.id_avocat = id_avocat
        self.prezenta_confirmata = bool(prezenta_confirmata)

    # ia avocatii asignati la o sedinta de judecata
    @staticmethod
    def get_by_termen(termen_id):
        sql = "SELECT * FROM TERMEN_AVOCAT WHERE id_termen = %s"
        randuri = execute_query(sql, (termen_id,))
        return [TermenAvocat(**r) for r in randuri]

    # asociaza un avocat la un termen
    @staticmethod
    def asociaza(id_termen, id_avocat, prezenta_confirmata=False):
        sql = """
            INSERT INTO TERMEN_AVOCAT (id_termen, id_avocat, prezenta_confirmata)
            VALUES (%s, %s, %s)
        """
        execute_update(sql, (id_termen, id_avocat, prezenta_confirmata))
        return TermenAvocat(id_termen=id_termen, id_avocat=id_avocat, prezenta_confirmata=prezenta_confirmata)

    # confirma prezenta avocatului la termen
    @staticmethod
    def confirma_prezenta(id_termen, id_avocat):
        sql = "UPDATE TERMEN_AVOCAT SET prezenta_confirmata = TRUE WHERE id_termen = %s AND id_avocat = %s"
        execute_update(sql, (id_termen, id_avocat))

    # revoca avocatul de la termen
    @staticmethod
    def elimina(id_termen, id_avocat):
        sql = "DELETE FROM TERMEN_AVOCAT WHERE id_termen = %s AND id_avocat = %s"
        return execute_update(sql, (id_termen, id_avocat))

    def __repr__(self):
        return f"<TermenAvocat termen #{self.id_termen} - avocat #{self.id_avocat} (confirmat: {self.prezenta_confirmata})>"
