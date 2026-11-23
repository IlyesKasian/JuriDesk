import json
from datetime import datetime
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, mean_squared_error, r2_score, confusion_matrix

from app.core.database import execute_query, get_transaction
from app.models.metrici_model import MetriciModel
from app.models.predictie_plata import PredictiePlata


QUERY_EXTRAGERE_DATE = """
SELECT 
    f.id_factura,
    f.numar_factura,
    c.id_client,
    c.nume_denumire AS client,
    c.tip_client,
    CASE WHEN c.tip_client = 'PJ' THEN 1 ELSE 0 END AS tip_client_pj,
    CAST(f.suma_totala AS DECIMAL(10, 2)) AS suma_totala,
    DATEDIFF(f.data_emitere, c.data_inregistrare) AS vechime_client_zile,
    (SELECT COUNT(*) FROM TERMEN t WHERE t.id_dosar = d.id_dosar) AS numar_termene_dosar,
    (SELECT COUNT(*) FROM DOSAR d2 WHERE d2.id_client = c.id_client) AS total_dosare_client,
    DATEDIFF(MIN(p.data_plata), f.data_emitere) AS zile_pana_la_plata,
    CASE 
        WHEN DATEDIFF(MIN(p.data_plata), f.data_emitere) <= 30 THEN 1 
        ELSE 0 
    END AS platit_la_timp
FROM FACTURA f
JOIN DOSAR d ON f.id_dosar = d.id_dosar
JOIN CLIENT c ON d.id_client = c.id_client
JOIN PLATA p ON f.id_factura = p.id_factura
GROUP BY f.id_factura, f.numar_factura, c.id_client, c.nume_denumire, c.tip_client, f.suma_totala, f.data_emitere, c.data_inregistrare, d.id_dosar
ORDER BY f.data_emitere ASC;
"""


def asigura_tabele_ai_existente():
    
    #Creeaza tabelele METRICI_MODEL si PREDICTIE_PLATA in baza de date daca nu exista deja.

    sql_metrici = """
    CREATE TABLE IF NOT EXISTS METRICI_MODEL (
        id_metrica INT AUTO_INCREMENT PRIMARY KEY,
        nume_model VARCHAR(100) NOT NULL,
        tip_model VARCHAR(50) NOT NULL,
        data_antrenare DATETIME NOT NULL,
        acuratete DECIMAL(6, 4),
        f1_score DECIMAL(6, 4),
        r2_score DECIMAL(6, 4),
        mse DECIMAL(10, 4),
        numar_inregistrari INT NOT NULL,
        detalii TEXT
    );
    """
    sql_predictii = """
    CREATE TABLE IF NOT EXISTS PREDICTIE_PLATA (
        id_predictie INT AUTO_INCREMENT PRIMARY KEY,
        id_factura INT NOT NULL,
        id_metrica INT NOT NULL,
        probabilitate_plata_la_timp DECIMAL(6, 4),
        valoare_prezisa DECIMAL(10, 2),
        clasa_prezisa VARCHAR(50) NOT NULL,
        data_predictie DATETIME NOT NULL,
        FOREIGN KEY (id_factura) REFERENCES FACTURA(id_factura) ON DELETE CASCADE,
        FOREIGN KEY (id_metrica) REFERENCES METRICI_MODEL(id_metrica) ON DELETE CASCADE
    );
    """
    with get_transaction() as cursor:
        cursor.execute(sql_metrici)
        cursor.execute(sql_predictii)


def extrage_date_facturi():

    #Extrage din MySQL setul de date complet conform Interogarii nr. 20.
    #Returneaza un DataFrame pandas curatat.

    randuri = execute_query(QUERY_EXTRAGERE_DATE)
    if not randuri:
        raise ValueError("Nu s-au putut extrage inregistrari pentru antrenarea modelului AI.")
    
    df = pd.DataFrame(randuri)
    # Conversie tipuri numerice
    df["suma_totala"] = df["suma_totala"].astype(float)
    df["vechime_client_zile"] = df["vechime_client_zile"].astype(int)
    df["numar_termene_dosar"] = df["numar_termene_dosar"].astype(int)
    df["total_dosare_client"] = df["total_dosare_client"].astype(int)
    df["zile_pana_la_plata"] = df["zile_pana_la_plata"].astype(int)
    df["platit_la_timp"] = df["platit_la_timp"].astype(int)
    df["tip_client_pj"] = df["tip_client_pj"].astype(int)
    return df


def antreneaza_model_predictie(salveaza_in_db=True):

    #Pipeline complet de Inteligenta Artificiala:
    #1. Extragere date din baza de date
    #2. Pregatire si preprocesare date cu pandas
    #3. Antrenare model de clasificare (Logistic Regression) pentru probabilitatea platii la timp
    #4. Antrenare model de regresie (Linear Regression) pentru durata estimata (zile pana la plata)
    #5. Evaluare metrici (Acuratete, F1-score, Precision, Recall, MSE, R2)
    #6. Salvarea rezultatelor in METRICI_MODEL si PREDICTIE_PLATA

    asigura_tabele_ai_existente()

    print("=" * 70)
    print("   JuriDesk AI - Antrenare si Evaluare Predictie Plati Facturi")
    print("=" * 70)

    # 1. Extragere date
    df = extrage_date_facturi()
    numar_total = len(df)
    print(f"[*] Inregistrari extrase din BD: {numar_total} facturi cu plati asociate.")

    # 2. Definire trasaturi (features) si variabile tinta (targets)
    features = [
        "tip_client_pj",
        "suma_totala",
        "vechime_client_zile",
        "numar_termene_dosar",
        "total_dosare_client"
    ]
    
    X = df[features]
    y_clf = df["platit_la_timp"]          # Target binar (1 = La timp <= 30 zile, 0 = Intarziat)
    y_reg = df["zile_pana_la_plata"]       # Target continuu (numar zile)

    # Split Train (80%) / Test (20%)
    X_train, X_test, y_train_clf, y_test_clf, y_train_reg, y_test_reg = train_test_split(
        X, y_clf, y_reg, test_size=0.20, random_state=42, stratify=y_clf
    )

    print(f"[*] Set antrenare: {len(X_train)} mostre | Set testare: {len(X_test)} mostre.")

    # 3. Antrenare Model Clasificare (Regresie Logistica)
    clf = LogisticRegression(max_iter=1000, random_state=42)
    clf.fit(X_train, y_train_clf)

    # 4. Antrenare Model Regresie (Regresie Liniara)
    reg = LinearRegression()
    reg.fit(X_train, y_train_reg)

    # 5. Evaluare pe setul de test
    y_pred_clf = clf.predict(X_test)
    y_prob_clf = clf.predict_proba(X_test)[:, 1]
    y_pred_reg = reg.predict(X_test)

    acc = float(accuracy_score(y_test_clf, y_pred_clf))
    f1 = float(f1_score(y_test_clf, y_pred_clf, zero_division=0))
    prec = float(precision_score(y_test_clf, y_pred_clf, zero_division=0))
    rec = float(recall_score(y_test_clf, y_pred_clf, zero_division=0))
    
    mse = float(mean_squared_error(y_test_reg, y_pred_reg))
    r2 = float(r2_score(y_test_reg, y_pred_reg))

    print("\n--- METRICI EVALUARE (Set Test) ---")
    print(f" > Acuratete clasificare: {acc * 100:.2f}%")
    print(f" > F1-Score:             {f1:.4f}")
    print(f" > Precizie (Precision): {prec:.4f}")
    print(f" > Sensibilitate (Recall):{rec:.4f}")
    print(f" > R2 Score (Regresie):  {r2:.4f}")
    print(f" > MSE (Zile plata):     {mse:.2f}")

    cm = confusion_matrix(y_test_clf, y_pred_clf)
    print(f" > Matrice de confuzie:\n{cm}")

    # Coeficienti model
    coef_dict = {feat: round(float(coef), 5) for feat, coef in zip(features, clf.coef_[0])}
    print(f" > Coeficienti regresie logistica: {coef_dict}")

    # Pregatire detalii pentru salvare
    detalii_dict = {
        "features": features,
        "coeficienti_clasificare": coef_dict,
        "intercept_clasificare": round(float(clf.intercept_[0]), 5),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "test_size": 0.20,
        "random_state": 42
    }

    metrica_id = None
    if salveaza_in_db:
        # Salvare in tabela METRICI_MODEL
        metrica = MetriciModel.salveaza(
            nume_model="LogisticRegression + LinearRegression Plati",
            tip_model="clasificare_si_regresie",
            acuratete=acc,
            f1_score=f1,
            r2_score=r2,
            mse=mse,
            numar_inregistrari=numar_total,
            detalii=json.dumps(detalii_dict, ensure_ascii=False)
        )
        metrica_id = metrica.id_metrica
        print(f"\n[+] Metrici salvate in baza de date cu id_metrica = {metrica_id}")

        # Generare predictii pe toate facturile din dataset
        toate_probabilitatile = clf.predict_proba(X)[:, 1]
        toate_clasele = clf.predict(X)
        toate_zilele_estimate = reg.predict(X)

        lista_predictii = []
        for idx, row in df.iterrows():
            prob = float(toate_probabilitatile[idx])
            clasa_eticheta = "La timp" if toate_clasele[idx] == 1 else "Intarziat"
            zile_est = round(float(max(0, toate_zilele_estimate[idx])), 1)
            
            lista_predictii.append({
                "id_factura": int(row["id_factura"]),
                "id_metrica": metrica_id,
                "probabilitate_plata_la_timp": round(prob, 4),
                "valoare_prezisa": zile_est,
                "clasa_prezisa": clasa_eticheta
            })

        numar_salvate = PredictiePlata.salveaza_batch(lista_predictii)
        print(f"[+] Au fost salvate {numar_salvate} predictii in tabela PREDICTIE_PLATA.")

    return {
        "id_metrica": metrica_id,
        "acuratete": acc,
        "f1_score": f1,
        "precision": prec,
        "recall": rec,
        "mse": mse,
        "r2": r2,
        "numar_inregistrari": numar_total,
        "model_clf": clf,
        "model_reg": reg
    }


if __name__ == "__main__":
    antreneaza_model_predictie(salveaza_in_db=True)
