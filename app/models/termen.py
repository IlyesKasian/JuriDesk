from app.core.database import execute_query, execute_update


# clasa pentru termene si sedinte de judecata
class Termen:
    def __init__(self, id_termen=None, id_dosar=None, data_termen=None, tip_termen="sedinta de judecata", descriere=None, stare="programat"):
        self.id_termen = id_termen
        self.id_dosar = id_dosar
        self.data_termen = data_termen
        self.tip_termen = tip_termen
        self.descriere = descriere
        self.stare = stare  # programat, finalizat, amanat

    # cauta un termen dupa id
    @staticmethod
    def get_by_id(termen_id):
        sql = "SELECT * FROM TERMEN WHERE id_termen = %s"
        randuri = execute_query(sql, (termen_id,))
        return Termen(**randuri[0]) if randuri else None

    # ia toate sedintele si termenele unui dosar
    @staticmethod
    def get_by_dosar(dosar_id):
        sql = "SELECT * FROM TERMEN WHERE id_dosar = %s ORDER BY data_termen ASC"
        randuri = execute_query(sql, (dosar_id,))
        return [Termen(**r) for r in randuri]

    # ia termenele programate in viitor
    @staticmethod
    def get_viitoare():
        sql = "SELECT * FROM TERMEN WHERE stare = 'programat' AND data_termen >= NOW() ORDER BY data_termen ASC"
        randuri = execute_query(sql)
        return [Termen(**r) for r in randuri]

    # ia termenele urgente din urmatoarele zile (implicit 14 zile)
    @staticmethod
    def get_urgente(zile=14):
        sql = """
            SELECT * FROM TERMEN 
            WHERE stare = 'programat' 
              AND data_termen BETWEEN NOW() AND DATE_ADD(NOW(), INTERVAL %s DAY)
            ORDER BY data_termen ASC
        """
        randuri = execute_query(sql, (zile,))
        return [Termen(**r) for r in randuri]

    # programeaza un termen nou
    @staticmethod
    def adauga(id_dosar, data_termen, tip_termen="sedinta de judecata", descriere=None):
        sql = """
            INSERT INTO TERMEN (id_dosar, data_termen, tip_termen, descriere, stare)
            VALUES (%s, %s, %s, %s, 'programat')
        """
        id_nou = execute_update(sql, (id_dosar, data_termen, tip_termen, descriere))
        return Termen.get_by_id(id_nou)

    # actualizeaza starea termenului (finalizat, amanat) si solutia pe scurt
    @staticmethod
    def actualizeaza_stare(termen_id, stare, descriere=None):
        if descriere:
            sql = "UPDATE TERMEN SET stare = %s, descriere = %s WHERE id_termen = %s"
            execute_update(sql, (stare, descriere, termen_id))
        else:
            sql = "UPDATE TERMEN SET stare = %s WHERE id_termen = %s"
            execute_update(sql, (stare, termen_id))
        return Termen.get_by_id(termen_id)

    def __repr__(self):
        return f"<Termen dosar #{self.id_dosar} la {self.data_termen} ({self.stare})>"
