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

    # ia dosare filtrate dupa stare
    @staticmethod
    def get_by_stare(stare):
        sql = "SELECT * FROM DOSAR WHERE stare = %s ORDER BY data_deschidere DESC"
        randuri = execute_query(sql, (stare,))
        return [Dosar(**r) for r in randuri]

    # ia dosarele cu informatii complete despre client si instanta pentru afisare in tabel
    @staticmethod
    def get_detalii_all(cautare=None, filtru_stare=None, id_avocat=None):
        sql = """
            SELECT DISTINCT d.id_dosar, d.numar_dosar, d.obiect_cauza, d.faza_procedurala, d.stare,
                   d.data_deschidere, d.data_inchidere, d.id_client, d.id_instanta,
                   c.nume_denumire AS client, i.denumire AS instanta
            FROM DOSAR d
            JOIN CLIENT c ON d.id_client = c.id_client
            JOIN INSTANTA i ON d.id_instanta = i.id_instanta
        """
        params = []
        if id_avocat:
            sql += " JOIN DOSAR_AVOCAT da ON d.id_dosar = da.id_dosar WHERE da.id_avocat = %s"
            params.append(id_avocat)
        else:
            sql += " WHERE 1=1"

        if filtru_stare and filtru_stare != "toate":
            sql += " AND d.stare = %s"
            params.append(filtru_stare)
        if cautare:
            sql += " AND (d.numar_dosar LIKE %s OR d.obiect_cauza LIKE %s OR c.nume_denumire LIKE %s OR i.denumire LIKE %s)"
            termen = f"%{cautare}%"
            params.extend([termen, termen, termen, termen])
        sql += " ORDER BY d.data_deschidere DESC"
        return execute_query(sql, tuple(params))

    # statistici agregate pentru dashboard
    @staticmethod
    def get_statistici_sumar():
        sql = """
            SELECT
                (SELECT COUNT(*) FROM DOSAR WHERE stare = 'activ') AS dosare_active,
                (SELECT COUNT(*) FROM DOSAR) AS dosare_totale,
                (SELECT COUNT(*) FROM TERMEN WHERE data_termen BETWEEN NOW() AND DATE_ADD(NOW(), INTERVAL 7 DAY)) AS termene_urgente,
                (SELECT COUNT(*) FROM FACTURA WHERE stare IN ('neachitata', 'platita_partial')) AS facturi_neachitate,
                (SELECT COALESCE(SUM(f.suma_totala) - COALESCE(SUM(p.suma_platita), 0), 0)
                 FROM FACTURA f
                 LEFT JOIN (SELECT id_factura, SUM(suma_platita) AS suma_platita FROM PLATA GROUP BY id_factura) p ON f.id_factura = p.id_factura
                 WHERE f.stare IN ('neachitata', 'platita_partial')) AS total_de_incasat
        """
        randuri = execute_query(sql)
        return randuri[0] if randuri else {
            "dosare_active": 0, "dosare_totale": 0, "termene_urgente": 0, "facturi_neachitate": 0, "total_de_incasat": 0
        }

    # citeste din vederea v_dashboard_dosare_active
    @staticmethod
    def get_dashboard_active(cautare=None):
        if cautare:
            sql = """
                SELECT * FROM v_dashboard_dosare_active
                WHERE numar_dosar LIKE %s OR client LIKE %s OR instanta LIKE %s
                ORDER BY urmatorul_termen IS NULL, urmatorul_termen ASC
            """
            termen = f"%{cautare}%"
            return execute_query(sql, (termen, termen, termen))
        sql = "SELECT * FROM v_dashboard_dosare_active ORDER BY urmatorul_termen IS NULL, urmatorul_termen ASC"
        return execute_query(sql)

    # ia dosarele unui anumit client pentru portalul clientului
    @staticmethod
    def get_dosare_portal_client(id_client):
        sql = """
            SELECT d.id_dosar, d.numar_dosar, d.obiect_cauza, d.faza_procedurala, d.stare, d.data_deschidere,
                   i.denumire AS instanta,
                   (SELECT MIN(t.data_termen) FROM TERMEN t WHERE t.id_dosar = d.id_dosar AND t.data_termen >= NOW()) AS urmatorul_termen
            FROM DOSAR d
            JOIN INSTANTA i ON d.id_instanta = i.id_instanta
            WHERE d.id_client = %s
            ORDER BY d.data_deschidere DESC
        """
        return execute_query(sql, (id_client,))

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
            sql = "UPDATE DOSAR SET stare = %s, faza_procedurala = COALESCE(%s, faza_procedurala), data_inchidere = NULL WHERE id_dosar = %s"
        execute_update(sql, (stare, faza_procedurala, dosar_id))
        return Dosar.get_by_id(dosar_id)

    def __repr__(self):
        return f"<Dosar {self.numar_dosar} ({self.stare})>"
