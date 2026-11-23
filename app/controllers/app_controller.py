from datetime import datetime
from app.core.database import execute_query
from app.models.dosar import Dosar
from app.models.client import Client
from app.models.contact_client import ContactClient
from app.models.document import Document
from app.models.factura import Factura
from app.models.plata import Plata
from app.models.termen import Termen
from app.models.termen_avocat import TermenAvocat
from app.models.intalnire import Intalnire
from app.models.intalnire_avocat import IntalnireAvocat
from app.models.instanta import Instanta
from app.models.avocat import Avocat
from app.models.dosar_avocat import DosarAvocat
from app.models.utilizator import Utilizator
from app.models.metrici_model import MetriciModel
from app.models.predictie_plata import PredictiePlata


# controllerul principal care leaga interfata grafica de baza de date si modele
class AppController:

    # ==========================================
    # VALIDARI RAPIDE
    # ==========================================

    # verificam daca data si ora respecta formatul corect
    @staticmethod
    def valideaza_data_ora(val_str):
        val = (val_str or "").strip()
        if not val:
            return False, "Data și ora sunt obligatorii."
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
            try:
                dt = datetime.strptime(val, fmt)
                return True, dt.strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
        return False, "Format dată/oră invalid! Folosiți formatul: YYYY-MM-DD HH:MM"

    # verificam daca suma e un numar pozitiv mai mare ca zero
    @staticmethod
    def valideaza_suma(val_str):
        if isinstance(val_str, (int, float)):
            if val_str <= 0:
                return False, "Suma trebuie să fie strict mai mare decât zero."
            return True, float(val_str)
        try:
            val = str(val_str or "").strip().replace(",", "")
            suma = float(val)
            if suma <= 0:
                return False, "Suma trebuie să fie strict mai mare decât zero."
            return True, suma
        except (ValueError, TypeError):
            return False, "Introduceți o valoare numerică validă pentru sumă."

    # ==========================================
    # DASHBOARD
    # ==========================================

    # numerele mari de pe prima pagina (dosare active, clienti, restante, termene azi)
    @staticmethod
    def get_dashboard_stats():
        return Dosar.get_statistici_sumar()

    # dosarele active din vederea sql, cu cautare optionala
    @staticmethod
    def get_dashboard_active(cautare=None):
        return Dosar.get_dashboard_active(cautare=cautare)

    # ==========================================
    # OPTIUNI PENTRU DROPDOWN-URI
    # ==========================================

    # lista simpla de clienti pentru selectoare
    @staticmethod
    def get_clienti_options():
        clienti = Client.get_all()
        return [{"id": c.id_client, "label": f"{c.nume_denumire} ({c.cnp_cui})"} for c in clienti]

    # clientii care nu au cont de utilizator inca
    @staticmethod
    def get_clienti_fara_cont():
        clienti = Client.get_fara_cont()
        return [{"id": c.id_client, "label": f"{c.nume_denumire} ({c.cnp_cui})"} for c in clienti]

    # instantele de judecata pentru selectoare
    @staticmethod
    def get_instante_options():
        instante = Instanta.get_all()
        return [{"id": i.id_instanta, "label": f"{i.denumire} ({i.tip_instanta or i.localitate or 'Instanță'})"} for i in instante]

    # avocatii din cabinet pentru selectoare
    @staticmethod
    def get_avocati_options():
        sql = """
            SELECT a.id_avocat, u.nume, u.prenume, a.specializare
            FROM AVOCAT a
            JOIN UTILIZATOR u ON a.id_utilizator = u.id_utilizator
            ORDER BY u.nume, u.prenume
        """
        randuri = execute_query(sql)
        return [{"id": r["id_avocat"], "label": f"{r['nume']} {r['prenume']} ({r['specializare'] or 'Avocat'})"} for r in randuri]

    # dosarele existente pentru selectoare
    @staticmethod
    def get_dosare_options():
        sql = "SELECT id_dosar, numar_dosar, obiect_cauza FROM DOSAR ORDER BY data_deschidere DESC"
        randuri = execute_query(sql)
        return [{"id": r["id_dosar"], "label": f"{r['numar_dosar']} - {r['obiect_cauza']}"} for r in randuri]

    # ==========================================
    # CLIENTI & CONTACTE
    # ==========================================

    # tabelul cu toti clientii, numarul de dosare si soldul restant
    @staticmethod
    def get_clienti_cu_sumar(cautare=None):
        return Client.get_clienti_cu_sumar(cautare=cautare)

    # adaugam un client nou si verificam unicitatea CNP/CUI
    @staticmethod
    def adauga_client(tip_client, nume_denumire, cnp_cui, adresa):
        nume = (nume_denumire or "").strip()
        identificator = (cnp_cui or "").strip()
        if not nume:
            return False, "Numele/Denumirea clientului este obligatorie."
        if not identificator:
            return False, "CNP sau CUI este obligatoriu."

        # verificam sa nu existe deja un client cu acelasi CNP/CUI
        sql_check = "SELECT id_client FROM CLIENT WHERE cnp_cui = %s"
        existent = execute_query(sql_check, (identificator,))
        if existent:
            return False, f"Există deja un client înregistrat cu codul {identificator}."

        try:
            client = Client.adauga(tip_client=tip_client, nume_denumire=nume, cnp_cui=identificator, adresa=(adresa or "").strip())
            return True, client
        except Exception as e:
            return False, f"Eroare la adăugarea clientului: {e}"

    # actualizam datele clientului
    @staticmethod
    def actualizeaza_client(id_client, nume_denumire, adresa):
        nume = (nume_denumire or "").strip()
        if not nume:
            return False, "Numele clientului nu poate fi gol."
        try:
            client = Client.actualizeaza(client_id=id_client, nume_denumire=nume, adresa=(adresa or "").strip())
            return True, client
        except Exception as e:
            return False, f"Eroare la actualizarea clientului: {e}"

    # stergem clientul doar daca nu are dosare asociate
    @staticmethod
    def sterge_client(id_client):
        sql_check = "SELECT COUNT(*) AS count FROM DOSAR WHERE id_client = %s"
        count = execute_query(sql_check, (id_client,))[0]["count"]
        if count > 0:
            return False, f"Nu se poate șterge clientul deoarece are {count} dosare asociate în sistem."
        try:
            Client.sterge(id_client)
            return True, "Clientul a fost șters cu succes."
        except Exception as e:
            return False, f"Eroare la ștergerea clientului: {e}"

    # sumar financiar: cat a fost facturat, cat s-a incasat si cat a ramas
    @staticmethod
    def get_situatie_financiara(id_client):
        return Client.get_situatie_financiara(id_client)

    # telefoanele si emailurile unui client
    @staticmethod
    def get_contacte_client(id_client):
        return ContactClient.get_by_client(id_client)

    # adaugam un contact nou (daca e principal, le deselectam pe celelalte automat)
    @staticmethod
    def adauga_contact(id_client, tip_contact, valoare, principal=False):
        val = (valoare or "").strip()
        if not val:
            return False, "Valoarea contactului nu poate fi goală."
        try:
            contact = ContactClient.adauga(id_client=id_client, tip_contact=tip_contact, valoare=val, principal=principal)
            return True, contact
        except Exception as e:
            return False, f"Eroare la adăugarea contactului: {e}"

    # stergem o metoda de contact
    @staticmethod
    def sterge_contact(id_contact):
        try:
            ContactClient.sterge(id_contact)
            return True, "Contactul a fost șters."
        except Exception as e:
            return False, f"Eroare la ștergerea contactului: {e}"

    # ==========================================
    # DOSARE
    # ==========================================

    # lista dosarelor cu filtrare dupa stare si cautare text
    @staticmethod
    def get_dosare(cautare=None, filtru_stare="toate", id_avocat=None):
        return Dosar.get_detalii_all(cautare=cautare, filtru_stare=filtru_stare, id_avocat=id_avocat)

    # deschidem un dosar nou si verificam unicitatea numarului
    @staticmethod
    def adauga_dosar(id_client, id_instanta, numar_dosar, obiect_cauza, faza_procedurala="fond"):
        numar = (numar_dosar or "").strip()
        obiect = (obiect_cauza or "").strip()
        if not id_client:
            return False, "Selectați clientul."
        if not id_instanta:
            return False, "Selectați instanța."
        if not numar:
            return False, "Introduceți numărul de dosar."
        if not obiect:
            return False, "Introduceți obiectul cauzei."

        # verificam daca exista deja dosarul
        existent = Dosar.get_by_numar(numar)
        if existent:
            return False, f"Există deja un dosar cu numărul {numar}."

        try:
            dosar = Dosar.adauga(id_client=id_client, id_instanta=id_instanta, numar_dosar=numar, obiect_cauza=obiect, faza_procedurala=faza_procedurala)
            return True, dosar
        except Exception as e:
            return False, f"Eroare la deschiderea dosarului: {e}"

    # schimbam starea si faza dosarului (seteaza automat data inchiderii)
    @staticmethod
    def actualizeaza_stare_dosar(id_dosar, stare, faza_procedurala=None):
        try:
            dosar = Dosar.actualizeaza_stare(dosar_id=id_dosar, stare=stare, faza_procedurala=faza_procedurala)
            return True, dosar
        except Exception as e:
            return False, f"Eroare la actualizarea dosarului: {e}"

    # asignam un avocat pe dosar cu rolul ales
    @staticmethod
    def aloca_avocat_dosar(id_dosar, id_avocat, rol_avocat="pleadant"):
        if not id_dosar or not id_avocat:
            return False, "Dosarul și avocatul sunt obligatorii."

        sql_check = "SELECT 1 FROM DOSAR_AVOCAT WHERE id_dosar = %s AND id_avocat = %s"
        if execute_query(sql_check, (id_dosar, id_avocat)):
            return False, "Acest avocat este deja alocat pe dosarul selectat."

        try:
            DosarAvocat.asociaza(id_dosar=id_dosar, id_avocat=id_avocat, rol_in_dosar=rol_avocat)
            return True, "Avocatul a fost alocat dosarului."
        except Exception as e:
            return False, f"Eroare la alocarea avocatului: {e}"

    # revocam un avocat din echipa dosarului
    @staticmethod
    def elimina_avocat_dosar(id_dosar, id_avocat):
        try:
            DosarAvocat.elimina(id_dosar, id_avocat)
            return True, "Avocatul a fost revocat din dosar."
        except Exception as e:
            return False, f"Eroare la revocarea avocatului: {e}"

    # lista avocatilor care lucreaza pe un anumit dosar
    @staticmethod
    def get_avocati_dosar(id_dosar):
        sql = """
            SELECT da.id_dosar, da.id_avocat, da.rol_in_dosar, da.data_asociere,
                   u.nume, u.prenume, a.specializare
            FROM DOSAR_AVOCAT da
            JOIN AVOCAT a ON da.id_avocat = a.id_avocat
            JOIN UTILIZATOR u ON a.id_utilizator = u.id_utilizator
            WHERE da.id_dosar = %s
            ORDER BY da.data_asociere ASC
        """
        return execute_query(sql, (id_dosar,))

    # ==========================================
    # TERMENE & INTALNIRI
    # ==========================================

    # lista termenelor de judecata
    @staticmethod
    def get_termene(doar_viitoare=False, id_avocat=None):
        return Termen.get_detalii_termen(doar_viitoare=doar_viitoare, id_avocat=id_avocat)

    # programam un termen nou la instanta
    @staticmethod
    def adauga_termen(id_dosar, data_termen, tip_termen="sedinta de judecata", descriere=None):
        if not id_dosar:
            return False, "Selectați dosarul."
        ok_d, res_d = AppController.valideaza_data_ora(data_termen)
        if not ok_d:
            return False, res_d

        try:
            termen = Termen.adauga(id_dosar=id_dosar, data_termen=res_d, tip_termen=tip_termen, descriere=(descriere or "").strip())
            return True, termen
        except Exception as e:
            return False, f"Eroare la programarea termenului: {e}"

    # actualizam starea si solutia data de instanta
    @staticmethod
    def actualizeaza_stare_termen(id_termen, stare, descriere=None):
        try:
            Termen.actualizeaza_stare(termen_id=id_termen, stare=stare, descriere=descriere)
            return True, "Termenul a fost actualizat cu succes."
        except Exception as e:
            return False, f"Eroare la actualizarea termenului: {e}"

    # confirmam prezenta avocatului la termen
    @staticmethod
    def confirma_prezenta_termen(id_termen, id_avocat):
        try:
            sql_check = "SELECT * FROM TERMEN_AVOCAT WHERE id_termen = %s AND id_avocat = %s"
            randuri = execute_query(sql_check, (id_termen, id_avocat))
            if not randuri:
                TermenAvocat.asociaza(id_termen=id_termen, id_avocat=id_avocat, prezenta_confirmata=True)
            else:
                TermenAvocat.confirma_prezenta(id_termen=id_termen, id_avocat=id_avocat)
            return True, "Prezența a fost confirmată cu succes."
        except Exception as e:
            return False, f"Eroare la confirmarea prezenței: {e}"

    # consultarile si intalnirile viitoare
    @staticmethod
    def get_intalniri():
        return Intalnire.get_detalii_viitoare()

    # programam o intalnire si asociem avocatul din cabinet
    @staticmethod
    def adauga_intalnire(id_dosar, data_intalnire, locatie, subiect, id_avocat=None):
        sub = (subiect or "").strip()
        if not id_dosar:
            return False, "Selectați dosarul."
        ok_d, res_d = AppController.valideaza_data_ora(data_intalnire)
        if not ok_d:
            return False, res_d
        if not sub:
            return False, "Subiectul întâlnirii este obligatoriu."

        try:
            intalnire = Intalnire.adauga(id_dosar=id_dosar, data_intalnire=res_d, locatie=(locatie or "").strip(), subiect=sub)
            if id_avocat:
                IntalnireAvocat.asociaza(intalnire.id_intalnire, id_avocat)
            return True, intalnire
        except Exception as e:
            return False, f"Eroare la programarea întâlnirii: {e}"

    # ==========================================
    # FACTURI & PLATI
    # ==========================================

    # lista facturilor cu rest de plata si filtru pentru cele neachitate
    @staticmethod
    def get_facturi(doar_neachitate=False):
        return Factura.get_detalii_facturi(doar_neachitate=doar_neachitate)

    # emitem o factura noua pe dosar
    @staticmethod
    def emite_factura(id_dosar, numar_factura, suma_totala):
        numar = (numar_factura or "").strip()
        if not id_dosar:
            return False, "Selectați dosarul."
        if not numar:
            return False, "Introduceți seria/numărul facturii."
        ok_s, res_s = AppController.valideaza_suma(suma_totala)
        if not ok_s:
            return False, res_s

        sql_check = "SELECT id_factura FROM FACTURA WHERE numar_factura = %s"
        if execute_query(sql_check, (numar,)):
            return False, f"Există deja o factură cu seria {numar}."

        try:
            factura = Factura.adauga(id_dosar=id_dosar, numar_factura=numar, suma_totala=res_s)
            return True, factura
        except Exception as e:
            return False, f"Eroare la emiterea facturii: {e}"

    # inregistram o plata atomica si verificam sa nu depaseasca restul de plata
    @staticmethod
    def inregistreaza_plata(id_factura, id_utilizator, suma_platita, metoda_plata="transfer_bancar"):
        if not id_factura:
            return False, "Selectați factura."
        ok_s, suma = AppController.valideaza_suma(suma_platita)
        if not ok_s:
            return False, suma

        factura = Factura.get_by_id(id_factura)
        if not factura:
            return False, "Factura selectată nu există în sistem."
        if factura.stare == "achitata":
            return False, "Această factură este deja achitată integral."

        # calculam cat mai are de platit
        sql_platit = "SELECT COALESCE(SUM(suma_platita), 0) AS total_platit FROM PLATA WHERE id_factura = %s"
        total_platit = float(execute_query(sql_platit, (id_factura,))[0]["total_platit"])
        rest_plata = factura.suma_totala - total_platit

        if suma > rest_plata + 0.001:
            return False, f"Suma introdusă ({suma:,.2f} RON) depășește restul de plată ({rest_plata:,.2f} RON)."

        try:
            plata = Plata.inregistreaza(id_factura=id_factura, id_utilizator=id_utilizator, suma_platita=suma, metoda_plata=metoda_plata)
            return True, plata
        except Exception as e:
            return False, f"Eroare la înregistrarea plății: {e}"

    # istoricul platilor pe o anumita factura
    @staticmethod
    def get_plati_factura(id_factura):
        return Plata.get_by_factura(id_factura)

    # ==========================================
    # MODUL AI
    # ==========================================

    # acuratetea si metricile ultimului model antrenat
    @staticmethod
    def get_metrici_ai():
        return MetriciModel.get_latest()

    # predictiile salvate pe ultima rulare cu filtru optional de neachitate
    @staticmethod
    def get_predictii_ai(doar_neachitate=False):
        return PredictiePlata.get_detalii_predictii(doar_neachitate=doar_neachitate)

    # antrenam modelul AI si salvam predictiile in baza de date
    @staticmethod
    def ruleaza_modul_ai():
        try:
            from app.ai.predictie_plati import antreneaza_model_predictie
            rezultate = antreneaza_model_predictie()
            return True, rezultate
        except Exception as e:
            return False, f"Eroare la rularea modulului AI: {e}"

    # ==========================================
    # UTILIZATORI
    # ==========================================

    # lista tuturor utilizatorilor din aplicatie
    @staticmethod
    def get_utilizatori():
        return Utilizator.get_all()

    # adaugam un utilizator nou cu parola bcrypt si legatura corespunzatoare
    @staticmethod
    def adauga_utilizator(nume, prenume, email, telefon, rol, parola, id_client=None, specializare="Drept general"):
        n = (nume or "").strip()
        p = (prenume or "").strip()
        e = (email or "").strip()
        pwd = (parola or "").strip()

        if not n:
            return False, "Numele este obligatoriu."
        if not p:
            return False, "Prenumele este obligatoriu."
        if not e or "@" not in e:
            return False, "Adresa de email este obligatorie și trebuie să fie validă."
        if not pwd or len(pwd) < 4:
            return False, "Parola trebuie să aibă minim 4 caractere."

        # verificam unicitatea adresei de email
        sql_check = "SELECT id_utilizator FROM UTILIZATOR WHERE email = %s"
        if execute_query(sql_check, (e,)):
            return False, f"Există deja un cont cu adresa de email {e}."

        try:
            user = Utilizator.adauga(nume=n, prenume=p, email=e, telefon=(telefon or "").strip(), rol=rol, parola=pwd)

            # daca e avocat, ii facem intrare in AVOCAT
            if rol in ("titular", "colaborator"):
                Avocat.adauga(id_utilizator=user.id_utilizator, specializare=(specializare or "Drept general").strip())

            # daca e client si am ales un client existent fara cont, il legam
            if rol == "client" and id_client:
                Client.asociaza_utilizator(id_client, user.id_utilizator)

            return True, user
        except Exception as err:
            return False, f"Eroare la adăugarea utilizatorului: {err}"

    # activam sau dezactivam contul unui utilizator
    @staticmethod
    def toggle_utilizator_activ(id_utilizator, activeaza: bool, current_user_id=None):
        if current_user_id and id_utilizator == current_user_id and not activeaza:
            return False, "Nu vă puteți dezactiva propriul cont de administrator conectat!"
        try:
            if activeaza:
                Utilizator.activeaza(id_utilizator)
                return True, "Contul utilizatorului a fost activat."
            else:
                Utilizator.dezactiveaza(id_utilizator)
                return True, "Contul utilizatorului a fost dezactivat."
        except Exception as e:
            return False, f"Eroare la modificarea stării utilizatorului: {e}"

    # ==========================================
    # DOCUMENTE & PORTAL CLIENT
    # ==========================================

    # documentele atasate unui dosar
    @staticmethod
    def get_documente_dosar(id_dosar):
        return Document.get_by_dosar(id_dosar)

    # adaugam un document la dosar
    @staticmethod
    def adauga_document(id_dosar, id_utilizator, denumire, tip_document, cale_fisier):
        den = (denumire or "").strip()
        cale = (cale_fisier or "").strip()
        if not id_dosar:
            return False, "Dosarul este obligatoriu."
        if not den:
            return False, "Denumirea documentului este obligatorie."
        if not cale:
            return False, "Calea fișierului este obligatorie."
        try:
            doc = Document.adauga(id_dosar=id_dosar, id_utilizator=id_utilizator, denumire=den, tip_document=tip_document, cale_fisier=cale)
            return True, doc
        except Exception as e:
            return False, f"Eroare la adăugarea documentului: {e}"

    # dosarele proprii ale clientului conectat
    @staticmethod
    def get_dosare_portal_client(id_client):
        if not id_client:
            return []
        return Dosar.get_dosare_portal_client(id_client)

    # documentele proprii ale clientului conectat
    @staticmethod
    def get_documente_portal_client(id_client):
        if not id_client:
            return []
        return Document.get_documente_client(id_client)
