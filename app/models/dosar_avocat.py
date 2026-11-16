from app.core.database import execute_query, execute_update


# clasa pentru asocierea avocatilor la dosare (tabel de legatura M:N)
class DosarAvocat:
    def __init__(self, id_dosar=None, id_avocat=None, rol_in_dosar="pleadant", data_asociere=None):
        self.id_dosar = id_dosar
        self.id_avocat = id_avocat
        self.rol_in_dosar = rol_in_dosar  # coordonator, pleadant, consultant
        self.data_asociere = data_asociere

    # ia avocatii care se ocupa de un dosar
    @staticmethod
    def get_by_dosar(dosar_id):
        sql = "SELECT * FROM DOSAR_AVOCAT WHERE id_dosar = %s"
        randuri = execute_query(sql, (dosar_id,))
        return [DosarAvocat(**r) for r in randuri]

    # ia dosarele de care se ocupa un avocat
    @staticmethod
    def get_by_avocat(avocat_id):
        sql = "SELECT * FROM DOSAR_AVOCAT WHERE id_avocat = %s"
        randuri = execute_query(sql, (avocat_id,))
        return [DosarAvocat(**r) for r in randuri]

    # asociaza un avocat la un dosar
    @staticmethod
    def asociaza(id_dosar, id_avocat, rol_in_dosar="pleadant"):
        sql = """
            INSERT INTO DOSAR_AVOCAT (id_dosar, id_avocat, rol_in_dosar, data_asociere)
            VALUES (%s, %s, %s, CURRENT_DATE())
        """
        execute_update(sql, (id_dosar, id_avocat, rol_in_dosar))
        return DosarAvocat(id_dosar=id_dosar, id_avocat=id_avocat, rol_in_dosar=rol_in_dosar)

    # revoca un avocat dintr-un dosar
    @staticmethod
    def elimina(id_dosar, id_avocat):
        sql = "DELETE FROM DOSAR_AVOCAT WHERE id_dosar = %s AND id_avocat = %s"
        return execute_update(sql, (id_dosar, id_avocat))

    def __repr__(self):
        return f"<DosarAvocat dosar #{self.id_dosar} - avocat #{self.id_avocat} ({self.rol_in_dosar})>"
