from app.core.database import execute_query, execute_update


# clasa pentru instante de judecata
class Instanta:
    def __init__(self, id_instanta=None, denumire="", tip_instanta="judecatorie", localitate="", adresa=None):
        self.id_instanta = id_instanta
        self.denumire = denumire
        self.tip_instanta = tip_instanta  # judecatorie, tribunal, curte de apel
        self.localitate = localitate
        self.adresa = adresa

    # ia toate instantele
    @staticmethod
    def get_all():
        sql = "SELECT * FROM INSTANTA ORDER BY denumire"
        randuri = execute_query(sql)
        return [Instanta(**r) for r in randuri]

    # cauta instanta dupa id
    @staticmethod
    def get_by_id(instanta_id):
        sql = "SELECT * FROM INSTANTA WHERE id_instanta = %s"
        randuri = execute_query(sql, (instanta_id,))
        return Instanta(**randuri[0]) if randuri else None

    # cautare rapida instanta dupa nume sau localitate
    @staticmethod
    def cauta(text):
        sql = "SELECT * FROM INSTANTA WHERE denumire LIKE %s OR localitate LIKE %s ORDER BY denumire"
        termen = f"%{text}%"
        randuri = execute_query(sql, (termen, termen))
        return [Instanta(**r) for r in randuri]

    # adauga instanta noua
    @staticmethod
    def adauga(denumire, tip_instanta, localitate, adresa=None):
        sql = """
            INSERT INTO INSTANTA (denumire, tip_instanta, localitate, adresa)
            VALUES (%s, %s, %s, %s)
        """
        id_nou = execute_update(sql, (denumire, tip_instanta, localitate, adresa))
        return Instanta.get_by_id(id_nou)

    def __repr__(self):
        return f"<Instanta {self.denumire} ({self.localitate})>"
