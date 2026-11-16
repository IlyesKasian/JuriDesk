from app.core.database import execute_query, execute_update


# clasa pentru participarea avocatilor la intalniri (tabel de legatura M:N)
class IntalnireAvocat:
    def __init__(self, id_intalnire=None, id_avocat=None):
        self.id_intalnire = id_intalnire
        self.id_avocat = id_avocat

    # ia avocatii care participa la o intalnire
    @staticmethod
    def get_by_intalnire(intalnire_id):
        sql = "SELECT * FROM INTALNIRE_AVOCAT WHERE id_intalnire = %s"
        randuri = execute_query(sql, (intalnire_id,))
        return [IntalnireAvocat(**r) for r in randuri]

    # asociaza avocat la intalnire
    @staticmethod
    def asociaza(id_intalnire, id_avocat):
        sql = "INSERT INTO INTALNIRE_AVOCAT (id_intalnire, id_avocat) VALUES (%s, %s)"
        execute_update(sql, (id_intalnire, id_avocat))
        return IntalnireAvocat(id_intalnire=id_intalnire, id_avocat=id_avocat)

    # revoca avocat de la intalnire
    @staticmethod
    def elimina(id_intalnire, id_avocat):
        sql = "DELETE FROM INTALNIRE_AVOCAT WHERE id_intalnire = %s AND id_avocat = %s"
        return execute_update(sql, (id_intalnire, id_avocat))

    def __repr__(self):
        return f"<IntalnireAvocat intalnire #{self.id_intalnire} - avocat #{self.id_avocat}>"
