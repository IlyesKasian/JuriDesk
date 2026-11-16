USE juridesk_db;

DROP VIEW IF EXISTS v_dashboard_dosare_active;

CREATE OR REPLACE VIEW v_dashboard_dosare_active AS
SELECT 
    d.id_dosar,
    d.numar_dosar,
    c.nume_denumire AS client,
    i.denumire AS instanta,
    d.faza_procedurala,
    (SELECT COUNT(*) FROM TERMEN t WHERE t.id_dosar = d.id_dosar) AS total_termene,
    (SELECT MIN(t.data_termen) FROM TERMEN t WHERE t.id_dosar = d.id_dosar AND t.data_termen >= NOW()) AS urmatorul_termen
FROM DOSAR d
JOIN CLIENT c ON d.id_client = c.id_client
JOIN INSTANTA i ON d.id_instanta = i.id_instanta
WHERE d.stare = 'activ';

