# testam modelele si conexiunea cu baza de date
from app.models import (
    Utilizator, Avocat, Client, ContactClient, Instanta,
    Dosar, DosarAvocat, Termen, TermenAvocat, Intalnire,
    IntalnireAvocat, Document, Factura, Plata
)


def main():
    print(f"test juridesk")
    try:
        # cauta un avocat dupa email pentru login
        user = Utilizator.get_by_email("avocat.pop@juridesk.ro")
        if user:
            print(f"Cont gasit: {user.nume} {user.prenume} Rol: {user.rol} Email: {user.email}\n")
        else:
            print(f"Utilizatorul nu a fost gasit.")

        # afiseaza clientii din baza de date
        clienti = Client.get_all()
        print(f"Avem {len(clienti)} clienti inregistrati:")
        for c in clienti[:3]:
            tip = "Persoana Fizica" if c.tip_client == "PF" else "Persoana Juridica"
            print(f"{c.nume_denumire} ({tip}) - CNP/CUI: {c.cnp_cui}")
        print()

        # ia dosarele active care sunt in lucru
        dosare_active = Dosar.get_all_active()
        print(f"Avem {len(dosare_active)} dosare in lucru:")
        for d in dosare_active[:3]:
            print(f"Nr. {d.numar_dosar} | Obiect: {d.obiect_cauza} | Faza: {d.faza_procedurala}")
        print()

        # cautare rapida de dosare dupa text
        rezultate = Dosar.cauta("2026")
        print(f"Dosare gasite dupa cautarea '2026': {len(rezultate)} dosare\n")

        # ia toate instantele din baza de date
        instante = Instanta.get_all()
        print(f"Instante in baza de date: {len(instante)}")
        for inst in instante[:3]:
            print(f"{inst.denumire} ({inst.localitate}) - Tip: {inst.tip_instanta}")
        print()

        # ia termenele si sedintele de judecata viitoare
        termene = Termen.get_viitoare()
        print(f"Sunt programate {len(termene)} sedinte viitoare:")
        for t in termene[:3]:
            print(f"Dosar #{t.id_dosar} la data de {t.data_termen} | {t.tip_termen} ({t.stare})")
        print()

        # ia facturile restante
        facturi_restante = Factura.get_neachitate()
        print(f"Facturi neachitate sau platite partial: {len(facturi_restante)}")
        for f in facturi_restante[:3]:
            print(f"Factura {f.numar_factura}: {f.suma_totala:.2f} RON ({f.stare})")
        print()

        # calculeaza incasarile din luna curenta
        print("Incasari in luna curenta:")
        for stat in Plata.get_total_incasat_luna():
            print(f"{stat['metoda_plata'].title()}: {stat['total_incasat']:.2f} RON ({stat['numar_tranzactii']} plati)")
        print()

        # ia intalnirile programate cu clientii
        intalniri = Intalnire.get_viitoare(60)
        print(f"Intalniri programate in urmatoarele 60 de zile: {len(intalniri)}")
        for i in intalniri[:3]:
            locatie = i.locatie or "La sediul cabinetului"
            print(f"{i.subiect} la {i.data_intalnire} (Locatie: {locatie})")

    except Exception as e:
        print(f"Nu s-a putut realiza conexiunea: {e}")


if __name__ == "__main__":
    main()
