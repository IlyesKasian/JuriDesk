CREATE DATABASE IF NOT EXISTS juridesk_db;
USE juridesk_db;

DROP VIEW IF EXISTS v_dashboard_dosare_active;
DROP TABLE IF EXISTS PLATA, FACTURA, DOCUMENT, INTALNIRE_AVOCAT, INTALNIRE, TERMEN_AVOCAT, TERMEN, DOSAR_AVOCAT, DOSAR, INSTANTA, CONTACT_CLIENT, CLIENT, AVOCAT, UTILIZATOR;

CREATE TABLE UTILIZATOR (
    id_utilizator INT AUTO_INCREMENT PRIMARY KEY,
    nume VARCHAR(100) NOT NULL,
    prenume VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    telefon VARCHAR(20),
    rol VARCHAR(50) NOT NULL,
    parola_hash VARCHAR(255) NOT NULL,
    activ BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE AVOCAT (
    id_avocat INT AUTO_INCREMENT PRIMARY KEY,
    id_utilizator INT NOT NULL UNIQUE,
    specializare VARCHAR(100),
    data_angajare DATE NOT NULL,
    FOREIGN KEY (id_utilizator) REFERENCES UTILIZATOR(id_utilizator) ON DELETE CASCADE
);

CREATE TABLE CLIENT (
    id_client INT AUTO_INCREMENT PRIMARY KEY,
    id_utilizator INT UNIQUE,
    tip_client VARCHAR(50) NOT NULL,
    nume_denumire VARCHAR(200) NOT NULL,
    cnp_cui VARCHAR(50) NOT NULL UNIQUE,
    adresa VARCHAR(255),
    data_inregistrare DATE NOT NULL,
    FOREIGN KEY (id_utilizator) REFERENCES UTILIZATOR(id_utilizator) ON DELETE SET NULL
);

CREATE TABLE CONTACT_CLIENT (
    id_contact INT AUTO_INCREMENT PRIMARY KEY,
    id_client INT NOT NULL,
    tip_contact VARCHAR(50) NOT NULL,
    valoare VARCHAR(150) NOT NULL,
    principal BOOLEAN NOT NULL DEFAULT FALSE,
    FOREIGN KEY (id_client) REFERENCES CLIENT(id_client) ON DELETE CASCADE
);

CREATE TABLE INSTANTA (
    id_instanta INT AUTO_INCREMENT PRIMARY KEY,
    denumire VARCHAR(200) NOT NULL,
    tip_instanta VARCHAR(50) NOT NULL,
    localitate VARCHAR(100) NOT NULL,
    adresa VARCHAR(255)
);

CREATE TABLE DOSAR (
    id_dosar INT AUTO_INCREMENT PRIMARY KEY,
    id_client INT NOT NULL,
    id_instanta INT NOT NULL,
    numar_dosar VARCHAR(100) NOT NULL UNIQUE,
    obiect_cauza VARCHAR(255) NOT NULL,
    faza_procedurala VARCHAR(50) NOT NULL,
    stare VARCHAR(50) NOT NULL,
    data_deschidere DATE NOT NULL,
    data_inchidere DATE,
    FOREIGN KEY (id_client) REFERENCES CLIENT(id_client),
    FOREIGN KEY (id_instanta) REFERENCES INSTANTA(id_instanta)
);

CREATE TABLE DOSAR_AVOCAT (
    id_dosar INT NOT NULL,
    id_avocat INT NOT NULL,
    rol_in_dosar VARCHAR(50) NOT NULL,
    data_asociere DATE NOT NULL,
    PRIMARY KEY (id_dosar, id_avocat),
    FOREIGN KEY (id_dosar) REFERENCES DOSAR(id_dosar) ON DELETE CASCADE,
    FOREIGN KEY (id_avocat) REFERENCES AVOCAT(id_avocat) ON DELETE CASCADE
);

CREATE TABLE TERMEN (
    id_termen INT AUTO_INCREMENT PRIMARY KEY,
    id_dosar INT NOT NULL,
    data_termen DATETIME NOT NULL,
    tip_termen VARCHAR(100) NOT NULL,
    descriere TEXT,
    stare VARCHAR(50) NOT NULL,
    FOREIGN KEY (id_dosar) REFERENCES DOSAR(id_dosar) ON DELETE CASCADE
);

CREATE TABLE TERMEN_AVOCAT (
    id_termen INT NOT NULL,
    id_avocat INT NOT NULL,
    prezenta_confirmata BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (id_termen, id_avocat),
    FOREIGN KEY (id_termen) REFERENCES TERMEN(id_termen) ON DELETE CASCADE,
    FOREIGN KEY (id_avocat) REFERENCES AVOCAT(id_avocat) ON DELETE CASCADE
);

CREATE TABLE INTALNIRE (
    id_intalnire INT AUTO_INCREMENT PRIMARY KEY,
    id_dosar INT NOT NULL,
    data_intalnire DATETIME NOT NULL,
    locatie VARCHAR(255),
    subiect VARCHAR(255) NOT NULL,
    FOREIGN KEY (id_dosar) REFERENCES DOSAR(id_dosar) ON DELETE CASCADE
);

CREATE TABLE INTALNIRE_AVOCAT (
    id_intalnire INT NOT NULL,
    id_avocat INT NOT NULL,
    PRIMARY KEY (id_intalnire, id_avocat),
    FOREIGN KEY (id_intalnire) REFERENCES INTALNIRE(id_intalnire) ON DELETE CASCADE,
    FOREIGN KEY (id_avocat) REFERENCES AVOCAT(id_avocat) ON DELETE CASCADE
);

CREATE TABLE DOCUMENT (
    id_document INT AUTO_INCREMENT PRIMARY KEY,
    id_dosar INT NOT NULL,
    id_utilizator INT NOT NULL,
    denumire VARCHAR(200) NOT NULL,
    tip_document VARCHAR(100) NOT NULL,
    cale_fisier VARCHAR(255) NOT NULL,
    data_incarcare DATETIME NOT NULL,
    FOREIGN KEY (id_dosar) REFERENCES DOSAR(id_dosar) ON DELETE CASCADE,
    FOREIGN KEY (id_utilizator) REFERENCES UTILIZATOR(id_utilizator)
);

CREATE TABLE FACTURA (
    id_factura INT AUTO_INCREMENT PRIMARY KEY,
    id_dosar INT NOT NULL,
    numar_factura VARCHAR(100) NOT NULL UNIQUE,
    data_emitere DATE NOT NULL,
    suma_totala DECIMAL(10, 2) NOT NULL,
    stare VARCHAR(50) NOT NULL,
    FOREIGN KEY (id_dosar) REFERENCES DOSAR(id_dosar)
);

CREATE TABLE PLATA (
    id_plata INT AUTO_INCREMENT PRIMARY KEY,
    id_factura INT NOT NULL,
    id_utilizator INT NOT NULL,
    data_plata DATETIME NOT NULL,
    suma_platita DECIMAL(10, 2) NOT NULL,
    metoda_plata VARCHAR(50) NOT NULL,
    FOREIGN KEY (id_factura) REFERENCES FACTURA(id_factura) ON DELETE CASCADE,
    FOREIGN KEY (id_utilizator) REFERENCES UTILIZATOR(id_utilizator)
);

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
