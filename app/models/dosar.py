from app.core.database import execute_query, execute_update


# clasa pentru dosare
class Dosar:
    def __init__(self, id_dosar=None, id_client=None, id_instanta=None, numar_dosar="", obiect_cauza="", faza_procedurala="fond", stare="activ", data_deschidere=None, data_inchidere=None):
        self.id_dosar = id_dosar
        self.id_client = id_client
        self.id_instanta = id_instanta
        self.numar_dosar = numar_dosar
        self.obiect_cauza = obiect_cauza
        self.faza_procedurala = faza_procedurala  # fond, apel, recurs
        self.stare = stare  # activ, solutionat, suspendat
        self.data_deschidere = data_deschidere
        self.data_inchidere = data_inchidere

    # ia toate dosarele din cabinet
    @staticmethod
    def get_all():
        sql = "SELECT * FROM DOSAR ORDER BY data_deschidere DESC"
        randuri = execute_query(sql)
        return [Dosar(**r) for r in randuri]

    # ia doar dosarele active care sunt in lucru
    @staticmethod
    def get_all_active():
        sql = "SELECT * FROM DOSAR WHERE stare = 'activ' ORDER BY data_deschidere DESC"
        randuri = execute_query(sql)
        return [Dosar(**r) for r in randuri]

    # cauta dosar dupa id
    @staticmethod
    def get_by_id(dosar_id):
        sql = "SELECT * FROM DOSAR WHERE id_dosar = %s"
        randuri = execute_query(sql, (dosar_id,))
        return Dosar(**randuri[0]) if randuri else None

    # cauta dupa numarul oficial de dosar
    @staticmethod
    def get_by_numar(numar_dosar):
        sql = "SELECT * FROM DOSAR WHERE numar_dosar = %s"
        randuri = execute_query(sql, (numar_dosar,))
        return Dosar(**randuri[0]) if randuri else None

    # ia dosarele unui anumit client
    @staticmethod
    def get_by_client(client_id):
        sql = "SELECT * FROM DOSAR WHERE id_client = %s ORDER BY data_deschidere DESC"
        randuri = execute_query(sql, (client_id,))
        return [Dosar(**r) for r in randuri]

    # cautare rapida dupa numar sau obiect
    @staticmethod
    def cauta(text):
        sql = """
            SELECT * FROM DOSAR 
            WHERE numar_dosar LIKE %s OR obiect_cauza LIKE %s
            ORDER BY data_deschidere DESC
        """
        termen = f"%{text}%"
        randuri = execute_query(sql, (termen, termen))
        return [Dosar(**r) for r in randuri]

    # deschide dosar nou
    @staticmethod
    def adauga(id_client, id_instanta, numar_dosar, obiect_cauza, faza_procedurala="fond"):
        sql = """
            INSERT INTO DOSAR (id_client, id_instanta, numar_dosar, obiect_cauza, faza_procedurala, stare, data_deschidere)
            VALUES (%s, %s, %s, %s, %s, 'activ', CURRENT_DATE())
        """
        id_nou = execute_update(sql, (id_client, id_instanta, numar_dosar, obiect_cauza, faza_procedurala))
        return Dosar.get_by_id(id_nou)

    # actualizeaza starea si faza procesuala a unui dosar
    @staticmethod
    def actualizeaza_stare(dosar_id, stare, faza_procedurala=None):
        if stare in ("solutionat", "arhivat"):
            sql = "UPDATE DOSAR SET stare = %s, faza_procedurala = COALESCE(%s, faza_procedurala), data_inchidere = CURRENT_DATE() WHERE id_dosar = %s"
        else:
            sql = "UPDATE DOSAR SET stare = %s, faza_procedurala = COALESCE(%s, faza_procedurala) WHERE id_dosar = %s"
        execute_update(sql, (stare, faza_procedurala, dosar_id))
        return Dosar.get_by_id(dosar_id)

    def __repr__(self):
        return f"<Dosar {self.numar_dosar} ({self.stare})>"
