USE juridesk_db;

INSERT INTO UTILIZATOR (id_utilizator, nume, prenume, email, telefon, rol, parola_hash, activ) VALUES
(1, 'Pop', 'Ioan', 'avocat.pop@juridesk.ro', '0740123456', 'titular', 'parola_hash_123', TRUE),
(2, 'Muresan', 'Elena', 'elena.muresan@juridesk.ro', '0741987654', 'colaborator', 'parola_hash_123', TRUE),
(3, 'Radu', 'Andreea', 'secretariat@juridesk.ro', '0742555666', 'secretar', 'parola_hash_123', TRUE),
(4, 'Popescu', 'Vasile', 'vasile.popescu@gmail.com', '0740112233', 'client', 'parola_hash_123', TRUE);

INSERT INTO AVOCAT (id_avocat, id_utilizator, specializare, data_angajare) VALUES
(1, 1, 'Drept Civil si Comercial', '2016-03-01'),
(2, 2, 'Dreptul Muncii si Litigii', '2020-09-15');

INSERT INTO CLIENT (id_client, id_utilizator, tip_client, nume_denumire, cnp_cui, adresa, data_inregistrare) VALUES
(1, 4, 'PF', 'Popescu Vasile', '1980412245678', 'Str. Victoriei nr. 12, Baia Mare', '2024-01-10'),
(2, NULL, 'PJ', 'SC Construct Maramures SRL', 'RO14589230', 'Bd. Bucuresti nr. 45, Baia Mare', '2024-02-14'),
(3, NULL, 'PF', 'Ionescu Maria', '2890615241234', 'Str. Gheorghe Sincai nr. 5, Sighetu Marmatiei', '2024-03-01');

INSERT INTO CONTACT_CLIENT (id_contact, id_client, tip_contact, valoare, principal) VALUES
(1, 1, 'telefon', '0740112233', TRUE),
(2, 1, 'email', 'vasile.popescu@gmail.com', FALSE),
(3, 2, 'email', 'office@constructmm.ro', TRUE),
(4, 3, 'telefon', '0755998877', TRUE);

INSERT INTO INSTANTA (id_instanta, denumire, tip_instanta, localitate, adresa) VALUES
(1, 'Judecatoria Baia Mare', 'judecatorie', 'Baia Mare', 'Str. Crisan nr. 3'),
(2, 'Tribunalul Maramures', 'tribunal', 'Baia Mare', 'Bd. Republicii nr. 2A'),
(3, 'Curtea de Apel Cluj', 'curte de apel', 'Cluj-Napoca', 'Piata Stefan cel Mare nr. 1');

INSERT INTO DOSAR (id_dosar, id_client, id_instanta, numar_dosar, obiect_cauza, faza_procedurala, stare, data_deschidere, data_inchidere) VALUES
(1, 1, 2, '1420/100/2026', 'Revendicare imobiliara', 'fond', 'activ', '2026-01-15', NULL),
(2, 2, 2, '2540/100/2026', 'Pretentii comerciale', 'fond', 'activ', '2026-02-01', NULL),
(3, 1, 1, '310/182/2026', 'Plangere contraventionala', 'fond', 'activ', '2026-02-10', NULL),
(4, 3, 1, '120/182/2024', 'Raspundere delictuala', 'fond', 'solutionat', '2024-02-01', '2024-10-15'),
(5, 2, 3, '580/33/2024', 'Litigiu fiscal', 'apel', 'solutionat', '2024-03-10', '2025-01-20');

INSERT INTO DOSAR_AVOCAT (id_dosar, id_avocat, rol_in_dosar, data_asociere) VALUES
(1, 1, 'titular', '2026-01-15'),
(1, 2, 'colaborator', '2026-01-18'),
(2, 1, 'titular', '2026-02-01'),
(3, 2, 'titular', '2026-02-10'),
(4, 1, 'titular', '2024-02-01'),
(5, 2, 'titular', '2024-03-10');

INSERT INTO TERMEN (id_termen, id_dosar, data_termen, tip_termen, descriere, stare) VALUES
(1, 1, DATE_ADD(NOW(), INTERVAL 4 DAY), 'sedinta de judecata', 'Audire martori', 'programat'),
(2, 1, DATE_SUB(NOW(), INTERVAL 20 DAY), 'sedinta de judecata', 'Depunere intampinare', 'finalizat'),
(3, 2, DATE_ADD(NOW(), INTERVAL 8 DAY), 'sedinta de judecata', 'Expertiza contabila', 'programat'),
(4, 4, '2024-05-10 10:00:00', 'sedinta de judecata', 'Administrare probe', 'finalizat'),
(5, 4, '2024-10-15 12:00:00', 'pronuntare', 'Solutie fond admisa', 'finalizat'),
(6, 5, '2024-06-20 11:00:00', 'sedinta de judecata', 'Dezbateri apel', 'finalizat'),
(7, 5, '2025-01-20 12:00:00', 'pronuntare', 'Decizie definitiva', 'finalizat');

INSERT INTO TERMEN_AVOCAT (id_termen, id_avocat, prezenta_confirmata) VALUES
(1, 1, TRUE),
(2, 1, TRUE),
(3, 1, FALSE),
(4, 1, TRUE),
(5, 1, TRUE),
(6, 2, TRUE),
(7, 2, TRUE);

INSERT INTO INTALNIRE (id_intalnire, id_dosar, data_intalnire, locatie, subiect) VALUES
(1, 1, DATE_ADD(NOW(), INTERVAL 2 DAY), 'Sediul Cabinetului', 'Pregatire dosar si martori'),
(2, 2, DATE_ADD(NOW(), INTERVAL 5 DAY), 'Online Teams', 'Analiza raport expertiza');

INSERT INTO INTALNIRE_AVOCAT (id_intalnire, id_avocat) VALUES
(1, 1),
(1, 2),
(2, 1);

INSERT INTO DOCUMENT (id_document, id_dosar, id_utilizator, denumire, tip_document, cale_fisier, data_incarcare) VALUES
(1, 1, 1, 'Cerere introductiva', 'cerere', '/doc/cerere.pdf', '2026-01-16 10:00:00'),
(2, 1, 4, 'Extras Carte Funciara', 'proba', '/doc/cf.pdf', '2026-01-18 14:00:00'),
(3, 2, 1, 'Contract executie', 'proba', '/doc/contract.pdf', '2026-02-02 11:00:00'),
(4, 4, 1, 'Hotarare definitiva', 'hotarare', '/doc/hotarare.pdf', '2024-10-16 15:00:00'),
(5, 5, 2, 'Decizie Curte de Apel', 'hotarare', '/doc/decizie.pdf', '2025-01-21 11:00:00');

INSERT INTO FACTURA (id_factura, id_dosar, numar_factura, data_emitere, suma_totala, stare) VALUES
(1, 1, 'JD-2026-001', '2026-01-20', 4500.00, 'platita_partial'),
(2, 2, 'JD-2026-002', '2026-02-05', 3000.00, 'neachitata'),
(3, 4, 'JD-2024-001', '2024-02-10', 5000.00, 'achitata'),
(4, 5, 'JD-2024-002', '2024-03-15', 7000.00, 'achitata');

INSERT INTO PLATA (id_plata, id_factura, id_utilizator, data_plata, suma_platita, metoda_plata) VALUES
(1, 1, 3, NOW(), 1500.00, 'transfer bancar'),
(2, 1, 3, DATE_SUB(NOW(), INTERVAL 5 DAY), 1000.00, 'ordin de plata'),
(3, 3, 3, '2024-02-15 10:00:00', 5000.00, 'card'),
(4, 4, 3, '2024-04-01 14:00:00', 7000.00, 'transfer bancar');
