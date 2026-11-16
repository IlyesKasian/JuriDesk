from app.core.database import execute_query, execute_update


# clasa pentru avocati
class Avocat:
    def __init__(self, id_avocat=None, id_utilizator=None, specializare=None, data_angajare=None):
        self.id_avocat = id_avocat
        self.id_utilizator = id_utilizator
        self.specializare = specializare
        self.data_angajare = data_angajare

    # ia toti avocatii
    @staticmethod
    def get_all():
        sql = "SELECT * FROM AVOCAT ORDER BY id_avocat"
        randuri = execute_query(sql)
        return [Avocat(**r) for r in randuri]

    # cauta avocat dupa id
    @staticmethod
    def get_by_id(avocat_id):
        sql = "SELECT * FROM AVOCAT WHERE id_avocat = %s"
        randuri = execute_query(sql, (avocat_id,))
        return Avocat(**randuri[0]) if randuri else None

    # cauta avocat dupa contul de utilizator
    @staticmethod
    def get_by_utilizator(id_utilizator):
        sql = "SELECT * FROM AVOCAT WHERE id_utilizator = %s"
        randuri = execute_query(sql, (id_utilizator,))
        return Avocat(**randuri[0]) if randuri else None

    # inregistreaza un avocat nou in cabinet
    @staticmethod
    def adauga(id_utilizator, specializare, data_angajare=None):
        if not data_angajare:
            sql = "INSERT INTO AVOCAT (id_utilizator, specializare, data_angajare) VALUES (%s, %s, CURRENT_DATE())"
            id_nou = execute_update(sql, (id_utilizator, specializare))
        else:
            sql = "INSERT INTO AVOCAT (id_utilizator, specializare, data_angajare) VALUES (%s, %s, %s)"
            id_nou = execute_update(sql, (id_utilizator, specializare, data_angajare))
        return Avocat.get_by_id(id_nou)

    def __repr__(self):
        return f"<Avocat #{self.id_avocat}: {self.specializare}>"
