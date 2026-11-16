USE juridesk_db;

SELECT 
    id_utilizator,
    nume,
    prenume,
    email,
    rol,
    parola_hash,
    activ
FROM UTILIZATOR
WHERE email = 'avocat.pop@juridesk.ro' 
  AND activ = TRUE;

SELECT 
    t.id_termen,
    d.numar_dosar,
    i.denumire AS instanta,
    i.localitate,
    t.data_termen,
    t.tip_termen,
    t.descriere AS detalii_sedinta,
    ta.prezenta_confirmata
FROM TERMEN t
JOIN TERMEN_AVOCAT ta ON t.id_termen = ta.id_termen
JOIN DOSAR d ON t.id_dosar = d.id_dosar
JOIN INSTANTA i ON d.id_instanta = i.id_instanta
WHERE ta.id_avocat = 1
  AND t.stare = 'programat'
  AND t.data_termen BETWEEN NOW() AND DATE_ADD(NOW(), INTERVAL 14 DAY)
ORDER BY t.data_termen ASC;

SELECT 
    d.id_dosar,
    d.numar_dosar,
    c.nume_denumire AS client,
    c.tip_client,
    d.obiect_cauza,
    d.faza_procedurala,
    da.rol_in_dosar,
    d.data_deschidere
FROM DOSAR d
JOIN DOSAR_AVOCAT da ON d.id_dosar = da.id_dosar
JOIN CLIENT c ON d.id_client = c.id_client
WHERE da.id_avocat = 1
  AND d.stare = 'activ'
ORDER BY d.data_deschidere DESC;

SELECT 
    d.id_dosar,
    d.numar_dosar,
    c.nume_denumire AS client,
    i.denumire AS instanta,
    d.faza_procedurala,
    d.stare
FROM DOSAR d
JOIN CLIENT c ON d.id_client = c.id_client
JOIN INSTANTA i ON d.id_instanta = i.id_instanta
WHERE d.numar_dosar LIKE '%2026%'
   OR c.nume_denumire LIKE '%Popescu%'
   OR i.denumire LIKE '%Tribunal%'
ORDER BY d.data_deschidere DESC
LIMIT 10;

SELECT 
    c.id_client,
    c.nume_denumire,
    c.tip_client,
    c.cnp_cui,
    cc.valoare AS contact_principal,
    cc.tip_contact,
    COUNT(DISTINCT d.id_dosar) AS total_dosare_active
FROM CLIENT c
LEFT JOIN CONTACT_CLIENT cc ON c.id_client = cc.id_client AND cc.principal = TRUE
LEFT JOIN DOSAR d ON c.id_client = d.id_client AND d.stare = 'activ'
GROUP BY c.id_client, c.nume_denumire, c.tip_client, c.cnp_cui, cc.valoare, cc.tip_contact
ORDER BY total_dosare_active DESC, c.nume_denumire ASC;

SELECT 
    c.id_client,
    c.nume_denumire,
    COUNT(DISTINCT f.id_factura) AS total_facturi_emise,
    COALESCE(SUM(f.suma_totala), 0) AS total_facturat_ron,
    COALESCE(SUM(p.suma_platita), 0) AS total_incasat_ron,
    (COALESCE(SUM(f.suma_totala), 0) - COALESCE(SUM(p.suma_platita), 0)) AS sold_restant_ron
FROM CLIENT c
JOIN DOSAR d ON c.id_client = d.id_client
JOIN FACTURA f ON d.id_dosar = f.id_dosar
LEFT JOIN PLATA p ON f.id_factura = p.id_factura
WHERE c.id_client = 1
GROUP BY c.id_client, c.nume_denumire;

SELECT COUNT(*) AS inregistrari_gasite
FROM CLIENT
WHERE cnp_cui = '1980412245678';

INSERT INTO DOSAR (id_client, id_instanta, numar_dosar, obiect_cauza, faza_procedurala, stare, data_deschidere)
VALUES (1, 2, '3850/100/2026', 'Contestatie la executare silita si suspendare urmarire', 'fond', 'activ', CURRENT_DATE());

INSERT INTO DOSAR_AVOCAT (id_dosar, id_avocat, rol_in_dosar, data_asociere)
VALUES (1, 2, 'colaborator', CURRENT_DATE());

SELECT 
    t.id_termen,
    t.data_termen,
    t.tip_termen,
    t.stare,
    t.descriere AS dispozitii_instanta,
    CONCAT(u.nume, ' ', u.prenume) AS avocat_delegat,
    ta.prezenta_confirmata
FROM TERMEN t
LEFT JOIN TERMEN_AVOCAT ta ON t.id_termen = ta.id_termen
LEFT JOIN AVOCAT a ON ta.id_avocat = a.id_avocat
LEFT JOIN UTILIZATOR u ON a.id_utilizator = u.id_utilizator
WHERE t.id_dosar = 1
ORDER BY t.data_termen ASC;

SELECT 
    d.id_document,
    d.denumire,
    d.tip_document,
    d.cale_fisier,
    d.data_incarcare,
    CONCAT(u.nume, ' ', u.prenume) AS autor_incarcare,
    u.rol AS rol_utilizator
FROM DOCUMENT d
JOIN UTILIZATOR u ON d.id_utilizator = u.id_utilizator
WHERE d.id_dosar = 1
ORDER BY d.data_incarcare DESC;

UPDATE DOSAR
SET stare = 'solutionat',
    faza_procedurala = 'apel',
    data_inchidere = CURRENT_DATE()
WHERE id_dosar = 1;

INSERT INTO TERMEN (id_dosar, data_termen, tip_termen, descriere, stare)
VALUES (1, '2026-05-20 09:00:00', 'sedinta de judecata', 'Administrare probatoriu - proba testimoniala', 'programat');

INSERT INTO TERMEN_AVOCAT (id_termen, id_avocat, prezenta_confirmata)
VALUES (LAST_INSERT_ID(), 1, FALSE);

UPDATE TERMEN_AVOCAT
SET prezenta_confirmata = TRUE
WHERE id_termen = 1 AND id_avocat = 1;

SELECT 
    i.id_intalnire,
    i.data_intalnire,
    i.locatie,
    i.subiect,
    d.numar_dosar,
    c.nume_denumire AS client,
    GROUP_CONCAT(CONCAT(u.nume, ' ', u.prenume) SEPARATOR ', ') AS echipa_avocati
FROM INTALNIRE i
JOIN DOSAR d ON i.id_dosar = d.id_dosar
JOIN CLIENT c ON d.id_client = c.id_client
LEFT JOIN INTALNIRE_AVOCAT ia ON i.id_intalnire = ia.id_intalnire
LEFT JOIN AVOCAT a ON ia.id_avocat = a.id_avocat
LEFT JOIN UTILIZATOR u ON a.id_utilizator = u.id_utilizator
WHERE i.data_intalnire >= CURRENT_DATE()
  AND i.data_intalnire < DATE_ADD(CURRENT_DATE(), INTERVAL 7 DAY)
GROUP BY i.id_intalnire, i.data_intalnire, i.locatie, i.subiect, d.numar_dosar, c.nume_denumire
ORDER BY i.data_intalnire ASC;

SELECT 
    f.id_factura,
    f.numar_factura,
    f.data_emitere,
    c.nume_denumire AS client,
    d.numar_dosar,
    f.suma_totala,
    COALESCE(SUM(p.suma_platita), 0) AS total_incasat,
    (f.suma_totala - COALESCE(SUM(p.suma_platita), 0)) AS rest_de_plata,
    f.stare
FROM FACTURA f
JOIN DOSAR d ON f.id_dosar = d.id_dosar
JOIN CLIENT c ON d.id_client = c.id_client
LEFT JOIN PLATA p ON f.id_factura = p.id_factura
GROUP BY f.id_factura, f.numar_factura, f.data_emitere, c.nume_denumire, d.numar_dosar, f.suma_totala, f.stare
HAVING rest_de_plata > 0
ORDER BY f.data_emitere ASC;

INSERT INTO PLATA (id_factura, id_utilizator, data_plata, suma_platita, metoda_plata)
VALUES (1, 3, NOW(), 1500.00, 'ordin de plata');

UPDATE FACTURA f
SET stare = CASE 
    WHEN (SELECT COALESCE(SUM(suma_platita), 0) FROM PLATA WHERE id_factura = f.id_factura) >= f.suma_totala THEN 'achitata'
    ELSE 'platita_partial'
END
WHERE f.id_factura = 1;

SELECT 
    p.metoda_plata,
    COUNT(p.id_plata) AS numar_tranzactii,
    SUM(p.suma_platita) AS total_incasat_luna_curenta,
    ROUND(AVG(p.suma_platita), 2) AS valoare_medie_tranzactie
FROM PLATA p
WHERE MONTH(p.data_plata) = MONTH(CURRENT_DATE())
  AND YEAR(p.data_plata) = YEAR(CURRENT_DATE())
GROUP BY p.metoda_plata
ORDER BY total_incasat_luna_curenta DESC;

SELECT 
    d.id_dosar,
    d.numar_dosar,
    d.obiect_cauza,
    d.faza_procedurala,
    d.stare,
    i.denumire AS instanta,
    (
        SELECT MIN(t.data_termen)
        FROM TERMEN t
        WHERE t.id_dosar = d.id_dosar
          AND t.data_termen >= NOW()
    ) AS urmatorul_termen_sedinta
FROM DOSAR d
JOIN CLIENT c ON d.id_client = c.id_client
JOIN INSTANTA i ON d.id_instanta = i.id_instanta
WHERE c.id_utilizator = 4
  AND d.stare = 'activ'
ORDER BY d.data_deschidere DESC;

-- Interogarea 20: Extragerea setului de date pentru modelul de Inteligenta Artificiala (Regresie Liniara)
-- Extrage factorii determinanti (suma facturii, tip client, vechime relatie, termene) si variabila dependenta (durata de achitare in zile si indicatorul platii la timp)
SELECT 
    f.id_factura,
    f.numar_factura,
    c.nume_denumire AS client,
    c.tip_client,
    CASE WHEN c.tip_client = 'PJ' THEN 1 ELSE 0 END AS tip_client_pj,
    f.suma_totala,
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
GROUP BY f.id_factura, f.numar_factura, c.nume_denumire, c.tip_client, f.suma_totala, f.data_emitere, c.data_inregistrare, d.id_dosar
ORDER BY f.data_emitere ASC;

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
