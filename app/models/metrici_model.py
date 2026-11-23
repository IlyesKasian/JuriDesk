from app.core.database import execute_query, execute_update


# clasa pentru salvarea metricilor de performanta ale modelelor AI
class MetriciModel:
    def __init__(self, id_metrica=None, nume_model="", tip_model="clasificare", data_antrenare=None, acuratete=None, f1_score=None, r2_score=None, mse=None, numar_inregistrari=0, detalii=None):
        self.id_metrica = id_metrica
        self.nume_model = nume_model
        self.tip_model = tip_model  # clasificare, regresie
        self.data_antrenare = data_antrenare
        self.acuratete = float(acuratete) if acuratete is not None else None
        self.f1_score = float(f1_score) if f1_score is not None else None
        self.r2_score = float(r2_score) if r2_score is not None else None
        self.mse = float(mse) if mse is not None else None
        self.numar_inregistrari = int(numar_inregistrari or 0)
        self.detalii = detalii

    @staticmethod
    def get_all():
        sql = "SELECT * FROM METRICI_MODEL ORDER BY data_antrenare DESC"
        randuri = execute_query(sql)
        return [MetriciModel(**r) for r in randuri]

    @staticmethod
    def get_by_id(metrica_id):
        sql = "SELECT * FROM METRICI_MODEL WHERE id_metrica = %s"
        randuri = execute_query(sql, (metrica_id,))
        return MetriciModel(**randuri[0]) if randuri else None

    @staticmethod
    def get_ultimul():
        sql = "SELECT * FROM METRICI_MODEL ORDER BY id_metrica DESC LIMIT 1"
        randuri = execute_query(sql)
        return MetriciModel(**randuri[0]) if randuri else None

    # alias pentru consistenta
    get_latest = get_ultimul

    @staticmethod
    def salveaza(nume_model, tip_model="clasificare", acuratete=None, f1_score=None, r2_score=None, mse=None, numar_inregistrari=0, detalii=None):
        sql = """
            INSERT INTO METRICI_MODEL (nume_model, tip_model, data_antrenare, acuratete, f1_score, r2_score, mse, numar_inregistrari, detalii)
            VALUES (%s, %s, NOW(), %s, %s, %s, %s, %s, %s)
        """
        id_nou = execute_update(sql, (nume_model, tip_model, acuratete, f1_score, r2_score, mse, numar_inregistrari, detalii))
        return MetriciModel.get_by_id(id_nou)

    def __repr__(self):
        return f"<MetriciModel #{self.id_metrica}: {self.nume_model} ({self.tip_model}) - Acc: {self.acuratete}>"
