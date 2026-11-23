# Pachetul AI JuriDesk pentru predictia si analiza comportamentului de plata
def antreneaza_model_predictie(*args, **kwargs):
    from app.ai.predictie_plati import antreneaza_model_predictie as _train
    return _train(*args, **kwargs)

def extrage_date_facturi(*args, **kwargs):
    from app.ai.predictie_plati import extrage_date_facturi as _extract
    return _extract(*args, **kwargs)
