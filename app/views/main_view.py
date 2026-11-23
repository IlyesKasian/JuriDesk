import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from app.controllers.auth_controller import AuthController
from app.controllers.app_controller import AppController
from app.views.dialogs import (
    ClientDialog,
    ContactsDialog,
    SituatieFinanciaraDialog,
    DosarDialog,
    StareDosarDialog,
    AlocaAvocatDialog,
    EchipaAvocatiDialog,
    DocumenteDosarDialog,
    TermenDialog,
    ActualizeazaStareTermenDialog,
    IntalnireDialog,
    InvoiceDialog,
    PaymentDialog,
    IstoricPlatiDialog,
    UtilizatorDialog,
)


# fereastra principala a aplicatiei - organizeaza tab-urile pe roluri si trimite comenzile spre controllere
class MainView:

    def __init__(self, root, on_logout):
        self.root = root
        self.on_logout = on_logout
        self.session = AuthController.get_session()
        self.rol = self.session.get("rol", "client")
        self.id_avocat = self.session.get("id_avocat")
        self.id_client = self.session.get("id_client")
        self.id_utilizator = self.session.get("id_utilizator")

        nume = self.session.get("nume_complet", "Utilizator")
        self.root.title(f"JuriDesk | {nume} ({self.rol.upper()})")
        self.root.geometry("1200x780")
        self.root.minsize(1020, 660)

        self._configure_styles()
        self._center_window()
        self._build_ui()

    def _center_window(self):
        self.root.update_idletasks()
        w = 1200
        h = 780
        x = max(0, (self.root.winfo_screenwidth() // 2) - (w // 2))
        y = max(0, (self.root.winfo_screenheight() // 2) - (h // 2))
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _configure_styles(self):
        self.style = ttk.Style(self.root)
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")

        # Configurare culori si fonturi uniforme
        self.style.configure("TopBar.TFrame", background="#1a365d")
        self.style.configure("TopBarTitle.TLabel", font=("Segoe UI", 16, "bold"), foreground="#ffffff", background="#1a365d")
        self.style.configure("TopBarUser.TLabel", font=("Segoe UI", 10), foreground="#e2e8f0", background="#1a365d")
        self.style.configure("Logout.TButton", font=("Segoe UI", 9, "bold"), padding=4)

        # Butoane actiuni
        self.style.configure("Action.TButton", font=("Segoe UI", 9, "bold"), padding=5)

        # Carduri statistice Dashboard
        self.style.configure("Card.TFrame", background="#ffffff", relief="solid", borderwidth=1)
        self.style.configure("CardVal.TLabel", font=("Segoe UI", 18, "bold"), foreground="#1a365d", background="#ffffff")
        self.style.configure("CardTitle.TLabel", font=("Segoe UI", 9), foreground="#718096", background="#ffffff")

        # Treeview aspect
        self.style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        self.style.configure("Treeview", font=("Segoe UI", 9), rowheight=26)

    def _build_ui(self):
        # 1. Bara de sus (Header)
        header = ttk.Frame(self.root, style="TopBar.TFrame", padding=(16, 12))
        header.pack(fill=tk.X)

        title_lbl = ttk.Label(header, text="⚖ JuriDesk - Sistem Integrat de Evidență Juridică", style="TopBarTitle.TLabel")
        title_lbl.pack(side=tk.LEFT)

        user_text = f"Conectat: {self.session.get('nume_complet', '')} | Rol: {self.rol.upper()} ({self.session.get('email', '')})"
        user_lbl = ttk.Label(header, text=user_text, style="TopBarUser.TLabel")
        user_lbl.pack(side=tk.LEFT, padx=(30, 0))

        btn_logout = ttk.Button(header, text="Deconectare", style="Logout.TButton", command=self._do_logout)
        btn_logout.pack(side=tk.RIGHT)

        # 2. Notebook (Tab-uri filtrate in functie de rol)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        if self.rol == "client":
            self._build_portal_client_tab()
        else:
            self._build_dashboard_tab()
            if self.rol in ("titular", "secretar"):
                self._build_clienti_tab()
            self._build_dosare_tab()
            self._build_termene_intalniri_tab()
            if self.rol in ("titular", "secretar"):
                self._build_financiar_tab()
                self._build_ai_tab()
            if self.rol == "titular":
                self._build_utilizatori_tab()

    def _do_logout(self):
        if messagebox.askyesno("Confirmare Deconectare", "Sigur doriți să vă deconectați?"):
            AuthController.logout()
            self.on_logout()

    # =========================================================================
    # TAB 1: DASHBOARD (Carduri sintetice + v_dashboard_dosare_active)
    # =========================================================================
    def _build_dashboard_tab(self):
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text=" 📊 Tablou de Bord ")

        # 1. Zona de sus: 4 Carduri statistice
        cards_frame = ttk.Frame(tab)
        cards_frame.pack(fill=tk.X, pady=(0, 15))
        for col_idx in range(4):
            cards_frame.columnconfigure(col_idx, weight=1)

        self.card_active = self._create_card(cards_frame, 0, "Dosare Active", "0")
        self.card_totale = self._create_card(cards_frame, 1, "Dosare Totale", "0")
        self.card_urgente = self._create_card(cards_frame, 2, "Termene Urgente (7 zile)", "0")
        self.card_incasat = self._create_card(cards_frame, 3, "Total de Încasat (Restant)", "0 RON")

        # 2. Zona de filtrare si cautare rapida
        filter_bar = ttk.Frame(tab)
        filter_bar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(filter_bar, text="Căutare rapidă dosar activ (număr, client, instanță):", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(0, 8))
        self.dash_search = ttk.Entry(filter_bar, width=32)
        self.dash_search.pack(side=tk.LEFT, padx=(0, 8))
        self.dash_search.bind("<Return>", lambda e: self._load_dashboard())

        ttk.Button(filter_bar, text="Caută", command=self._load_dashboard).pack(side=tk.LEFT, padx=4)
        ttk.Button(filter_bar, text="Reîmprospătează", command=self._load_dashboard).pack(side=tk.LEFT, padx=4)

        # 3. Zona centrala: Tabel cu v_dashboard_dosare_active
        cols = ("id", "numar", "client", "instanta", "faza", "total_termene", "urmatorul_termen")
        self.tree_dash = ttk.Treeview(tab, columns=cols, show="headings")
        self.tree_dash.heading("id", text="ID")
        self.tree_dash.heading("numar", text="Număr Dosar")
        self.tree_dash.heading("client", text="Client")
        self.tree_dash.heading("instanta", text="Instanță")
        self.tree_dash.heading("faza", text="Fază Procedurală")
        self.tree_dash.heading("total_termene", text="Total Ședințe")
        self.tree_dash.heading("urmatorul_termen", text="Următorul Termen")

        self.tree_dash.column("id", width=45, anchor=tk.CENTER)
        self.tree_dash.column("numar", width=140)
        self.tree_dash.column("client", width=220)
        self.tree_dash.column("instanta", width=190)
        self.tree_dash.column("faza", width=120, anchor=tk.CENTER)
        self.tree_dash.column("total_termene", width=95, anchor=tk.CENTER)
        self.tree_dash.column("urmatorul_termen", width=160, anchor=tk.CENTER)

        scroll = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.tree_dash.yview)
        self.tree_dash.configure(yscrollcommand=scroll.set)
        self.tree_dash.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._load_dashboard()

    def _create_card(self, parent, col, title, initial_val):
        f = ttk.Frame(parent, style="Card.TFrame", padding=12)
        f.grid(row=0, column=col, padx=6, sticky="nsew")
        val_lbl = ttk.Label(f, text=initial_val, style="CardVal.TLabel")
        val_lbl.pack(anchor=tk.W)
        title_lbl = ttk.Label(f, text=title, style="CardTitle.TLabel")
        title_lbl.pack(anchor=tk.W, pady=(2, 0))
        return val_lbl

    def _load_dashboard(self):
        stats = AppController.get_dashboard_stats()
        self.card_active.config(text=str(stats.get("dosare_active", 0)))
        self.card_totale.config(text=str(stats.get("dosare_totale", 0)))
        self.card_urgente.config(text=str(stats.get("termene_urgente", 0)))
        tot = float(stats.get("total_de_incasat", 0))
        self.card_incasat.config(text=f"{tot:,.2f} RON")

        for row in self.tree_dash.get_children():
            self.tree_dash.delete(row)
        q = self.dash_search.get()
        dosare = AppController.get_dashboard_active(cautare=q)
        for d in dosare:
            termen = str(d["urmatorul_termen"]) if d["urmatorul_termen"] else "Niciunul programat"
            self.tree_dash.insert("", tk.END, values=(
                d["id_dosar"], d["numar_dosar"], d["client"], d["instanta"],
                str(d["faza_procedurala"]).capitalize(), d["total_termene"], termen
            ))

    # =========================================================================
    # TAB 2: CLIENTI (titular, secretar)
    # =========================================================================
    def _build_clienti_tab(self):
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text=" 👥 Clienți ")

        top_bar = ttk.Frame(tab)
        top_bar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(top_bar, text="Filtru / Caută client:", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(0, 8))
        self.client_search = ttk.Entry(top_bar, width=28)
        self.client_search.pack(side=tk.LEFT, padx=(0, 8))
        self.client_search.bind("<Return>", lambda e: self._load_clients())

        ttk.Button(top_bar, text="Caută", command=self._load_clients).pack(side=tk.LEFT, padx=4)
        ttk.Button(top_bar, text="Toți Clienții", command=lambda: [self.client_search.delete(0, tk.END), self._load_clients()]).pack(side=tk.LEFT, padx=4)

        act_box = ttk.Frame(top_bar)
        act_box.pack(side=tk.RIGHT)
        ttk.Button(act_box, text="➕ Adaugă Client Nou", style="Action.TButton", command=self._on_add_client).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="✏ Editează", command=self._on_edit_client).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="📞 Contacte", command=self._on_view_contacts).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="💰 Situație Financiară", command=self._on_view_client_financial).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="🗑 Șterge", command=self._on_delete_client).pack(side=tk.LEFT, padx=4)

        cols = ("id", "tip", "nume", "cnp_cui", "nr_dosare", "sold_restant", "adresa", "data_inreg")
        self.tree_clienti = ttk.Treeview(tab, columns=cols, show="headings")
        self.tree_clienti.heading("id", text="ID")
        self.tree_clienti.heading("tip", text="Tip")
        self.tree_clienti.heading("nume", text="Nume / Denumire")
        self.tree_clienti.heading("cnp_cui", text="CNP / CUI")
        self.tree_clienti.heading("nr_dosare", text="Dosare")
        self.tree_clienti.heading("sold_restant", text="Sold Restant")
        self.tree_clienti.heading("adresa", text="Adresă")
        self.tree_clienti.heading("data_inreg", text="Data Înregistrării")

        self.tree_clienti.column("id", width=45, anchor=tk.CENTER)
        self.tree_clienti.column("tip", width=65, anchor=tk.CENTER)
        self.tree_clienti.column("nume", width=220)
        self.tree_clienti.column("cnp_cui", width=130)
        self.tree_clienti.column("nr_dosare", width=70, anchor=tk.CENTER)
        self.tree_clienti.column("sold_restant", width=110, anchor=tk.E)
        self.tree_clienti.column("adresa", width=260)
        self.tree_clienti.column("data_inreg", width=110, anchor=tk.CENTER)

        scroll = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.tree_clienti.yview)
        self.tree_clienti.configure(yscrollcommand=scroll.set)
        self.tree_clienti.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._load_clients()

    def _load_clients(self):
        for r in self.tree_clienti.get_children():
            self.tree_clienti.delete(r)
        q = self.client_search.get()
        clienti = AppController.get_clienti_cu_sumar(cautare=q)
        for c in clienti:
            tip = "PF" if c["tip_client"] == "PF" else "PJ"
            sold = float(c["sold_restant"])
            self.tree_clienti.insert("", tk.END, values=(
                c["id_client"], tip, c["nume_denumire"], c["cnp_cui"],
                c["nr_dosare"], f"{sold:,.2f} RON", c["adresa"] or "-", str(c["data_inregistrare"])
            ))

    def _on_add_client(self):
        dlg = ClientDialog(self.root, title="Adăugare Client Nou", on_save=AppController.adauga_client)
        self.root.wait_window(dlg)
        self._load_clients()

    def _on_edit_client(self):
        sel = self.tree_clienti.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un client din tabel pentru editare.")
            return
        cid, tip, nume, cnp, _, _, adresa, _ = self.tree_clienti.item(sel[0])["values"]

        def save_callback(t, n, c, a):
            return AppController.actualizeaza_client(cid, n, a)

        c_data = {"id_client": cid, "tip_client": tip, "nume_denumire": nume, "cnp_cui": cnp, "adresa": adresa}
        dlg = ClientDialog(self.root, title=f"Editare Client #{cid}", client_data=c_data, on_save=save_callback)
        self.root.wait_window(dlg)
        self._load_clients()

    def _on_view_contacts(self):
        sel = self.tree_clienti.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un client pentru a-i vedea contactele.")
            return
        cid, _, nume, _, _, _, _, _ = self.tree_clienti.item(sel[0])["values"]
        dlg = ContactsDialog(self.root, client_id=cid, client_nume=nume)
        self.root.wait_window(dlg)

    def _on_view_client_financial(self):
        sel = self.tree_clienti.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un client pentru a-i consulta situația financiară.")
            return
        cid = self.tree_clienti.item(sel[0])["values"][0]
        dlg = SituatieFinanciaraDialog(self.root, client_id=cid)
        self.root.wait_window(dlg)

    def _on_delete_client(self):
        sel = self.tree_clienti.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un client din tabel pentru ștergere.")
            return
        cid, _, nume, _, _, _, _, _ = self.tree_clienti.item(sel[0])["values"]
        if messagebox.askyesno("Confirmare Ștergere", f"Sigur doriți să ștergeți clientul '{nume}' (ID #{cid})?"):
            ok, msg = AppController.sterge_client(cid)
            if ok:
                messagebox.showinfo("Succes", msg)
                self._load_clients()
            else:
                messagebox.showerror("Eroare", msg)

    # =========================================================================
    # TAB 3: DOSARE (titular, colaborator, secretar)
    # =========================================================================
    def _build_dosare_tab(self):
        tab = ttk.Frame(self.notebook, padding=12)
        tab_title = " 📁 Dosarele Mele " if self.rol == "colaborator" else " 📁 Dosare "
        self.notebook.add(tab, text=tab_title)

        top_bar = ttk.Frame(tab)
        top_bar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(top_bar, text="Filtru stare:", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(0, 6))
        self.dosar_filter_stare = ttk.Combobox(top_bar, values=["toate", "activ", "solutionat", "suspendat"], width=12, state="readonly")
        self.dosar_filter_stare.set("toate")
        self.dosar_filter_stare.pack(side=tk.LEFT, padx=(0, 10))
        self.dosar_filter_stare.bind("<<ComboboxSelected>>", lambda e: self._load_dosare())

        ttk.Label(top_bar, text="Caută:").pack(side=tk.LEFT, padx=(0, 6))
        self.dosar_search = ttk.Entry(top_bar, width=22)
        self.dosar_search.pack(side=tk.LEFT, padx=(0, 8))
        self.dosar_search.bind("<Return>", lambda e: self._load_dosare())

        ttk.Button(top_bar, text="Filtrează", command=self._load_dosare).pack(side=tk.LEFT, padx=4)
        ttk.Button(top_bar, text="Refresh", command=self._load_dosare).pack(side=tk.LEFT, padx=4)

        act_box = ttk.Frame(top_bar)
        act_box.pack(side=tk.RIGHT)
        if self.rol in ("titular", "secretar"):
            ttk.Button(act_box, text="➕ Deschide Dosar Nou", style="Action.TButton", command=self._on_add_dosar).pack(side=tk.LEFT, padx=4)
            ttk.Button(act_box, text="⚖ Alocă Avocat", command=self._on_assign_lawyer).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="👥 Echipa de Avocați", command=self._on_view_lawyers_team).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="🔄 Stare / Fază", command=self._on_update_dosar_stare).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="📄 Documente Dosar", command=self._on_view_dossier_documents).pack(side=tk.LEFT, padx=4)

        cols = ("id", "numar", "client", "instanta", "obiect", "faza", "stare", "data_deschidere")
        self.tree_dosare = ttk.Treeview(tab, columns=cols, show="headings")
        self.tree_dosare.heading("id", text="ID")
        self.tree_dosare.heading("numar", text="Număr Dosar")
        self.tree_dosare.heading("client", text="Client")
        self.tree_dosare.heading("instanta", text="Instanță")
        self.tree_dosare.heading("obiect", text="Obiect Cauză")
        self.tree_dosare.heading("faza", text="Fază")
        self.tree_dosare.heading("stare", text="Stare")
        self.tree_dosare.heading("data_deschidere", text="Data Deschiderii")

        self.tree_dosare.column("id", width=45, anchor=tk.CENTER)
        self.tree_dosare.column("numar", width=140)
        self.tree_dosare.column("client", width=200)
        self.tree_dosare.column("instanta", width=160)
        self.tree_dosare.column("obiect", width=250)
        self.tree_dosare.column("faza", width=85, anchor=tk.CENTER)
        self.tree_dosare.column("stare", width=85, anchor=tk.CENTER)
        self.tree_dosare.column("data_deschidere", width=110, anchor=tk.CENTER)

        scroll = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.tree_dosare.yview)
        self.tree_dosare.configure(yscrollcommand=scroll.set)
        self.tree_dosare.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._load_dosare()

    def _load_dosare(self):
        for r in self.tree_dosare.get_children():
            self.tree_dosare.delete(r)
        stare = self.dosar_filter_stare.get()
        q = self.dosar_search.get()
        id_av = self.id_avocat if self.rol == "colaborator" else None

        dosare = AppController.get_dosare(cautare=q, filtru_stare=stare, id_avocat=id_av)
        for d in dosare:
            self.tree_dosare.insert("", tk.END, values=(
                d["id_dosar"], d["numar_dosar"], d["client"], d["instanta"],
                d["obiect_cauza"], str(d["faza_procedurala"]).capitalize(),
                str(d["stare"]).upper(), str(d["data_deschidere"])
            ))

    def _on_add_dosar(self):
        dlg = DosarDialog(self.root, on_save=AppController.adauga_dosar)
        self.root.wait_window(dlg)
        self._load_dosare()

    def _on_update_dosar_stare(self):
        sel = self.tree_dosare.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un dosar din listă.")
            return
        did, nr, _, _, _, faza_curr, stare_curr, _ = self.tree_dosare.item(sel[0])["values"]
        dlg = StareDosarDialog(self.root, did, nr, stare_curr, faza_curr, on_save=AppController.actualizeaza_stare_dosar)
        self.root.wait_window(dlg)
        self._load_dosare()

    def _on_assign_lawyer(self):
        sel = self.tree_dosare.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un dosar din listă.")
            return
        did, nr, _, _, _, _, _, _ = self.tree_dosare.item(sel[0])["values"]
        dlg = AlocaAvocatDialog(self.root, did, nr, on_save=AppController.aloca_avocat_dosar)
        self.root.wait_window(dlg)

    def _on_view_lawyers_team(self):
        sel = self.tree_dosare.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un dosar pentru a consulta echipa de avocați.")
            return
        did, nr, _, _, _, _, _, _ = self.tree_dosare.item(sel[0])["values"]
        dlg = EchipaAvocatiDialog(self.root, dosar_id=did, numar_dosar=nr)
        self.root.wait_window(dlg)

    def _on_view_dossier_documents(self):
        sel = self.tree_dosare.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un dosar pentru a consulta documentele.")
            return
        did, nr, _, _, _, _, _, _ = self.tree_dosare.item(sel[0])["values"]
        dlg = DocumenteDosarDialog(self.root, did, nr, id_utilizator=self.id_utilizator)
        self.root.wait_window(dlg)

    # =========================================================================
    # TAB 4: TERMENE & INTALNIRI (titular, colaborator, secretar)
    # =========================================================================
    def _build_termene_intalniri_tab(self):
        tab = ttk.Frame(self.notebook, padding=12)
        tab_title = " 📅 Termenele Mele " if self.rol == "colaborator" else " 📅 Termene & Întâlniri "
        self.notebook.add(tab, text=tab_title)

        sub_nb = ttk.Notebook(tab)
        sub_nb.pack(fill=tk.BOTH, expand=True)

        # 1. Subtab: Sedinte de Judecata (TERMEN)
        sub_termene = ttk.Frame(sub_nb, padding=10)
        sub_nb.add(sub_termene, text=" ⚖ Ședințe de Judecată (Termene Instanță) ")

        top_t = ttk.Frame(sub_termene)
        top_t.pack(fill=tk.X, pady=(0, 10))

        self.chk_urgente_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(top_t, text="Doar termene viitoare", variable=self.chk_urgente_var, command=self._load_termene).pack(side=tk.LEFT, padx=(0, 15))
        ttk.Button(top_t, text="Refresh", command=self._load_termene).pack(side=tk.LEFT, padx=4)

        act_t = ttk.Frame(top_t)
        act_t.pack(side=tk.RIGHT)
        if self.rol in ("titular", "secretar"):
            ttk.Button(act_t, text="➕ Programează Termen", style="Action.TButton", command=self._on_add_termen).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_t, text="📝 Actualizează Stare / Soluție", command=self._on_update_termen_solutie).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_t, text="✔ Confirmă Prezență Avocat", command=self._on_confirm_presence).pack(side=tk.LEFT, padx=4)

        cols_t = ("id", "dosar", "client", "instanta", "data_termen", "tip", "descriere", "stare")
        self.tree_termene = ttk.Treeview(sub_termene, columns=cols_t, show="headings")
        self.tree_termene.heading("id", text="ID")
        self.tree_termene.heading("dosar", text="Dosar")
        self.tree_termene.heading("client", text="Client")
        self.tree_termene.heading("instanta", text="Instanță")
        self.tree_termene.heading("data_termen", text="Data și Ora")
        self.tree_termene.heading("tip", text="Tip Termen")
        self.tree_termene.heading("descriere", text="Detalii / Soluție pe scurt")
        self.tree_termene.heading("stare", text="Stare")

        self.tree_termene.column("id", width=45, anchor=tk.CENTER)
        self.tree_termene.column("dosar", width=140)
        self.tree_termene.column("client", width=180)
        self.tree_termene.column("instanta", width=160)
        self.tree_termene.column("data_termen", width=140, anchor=tk.CENTER)
        self.tree_termene.column("tip", width=140)
        self.tree_termene.column("descriere", width=250)
        self.tree_termene.column("stare", width=95, anchor=tk.CENTER)

        s_t = ttk.Scrollbar(sub_termene, orient=tk.VERTICAL, command=self.tree_termene.yview)
        self.tree_termene.configure(yscrollcommand=s_t.set)
        self.tree_termene.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        s_t.pack(side=tk.RIGHT, fill=tk.Y)

        # 2. Subtab: Consultari si Intalniri (INTALNIRE)
        sub_intalniri = ttk.Frame(sub_nb, padding=10)
        sub_nb.add(sub_intalniri, text=" 🤝 Consultări & Întâlniri Birou ")

        top_i = ttk.Frame(sub_intalniri)
        top_i.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(top_i, text="Refresh", command=self._load_intalniri).pack(side=tk.LEFT, padx=4)

        if self.rol in ("titular", "secretar"):
            ttk.Button(top_i, text="➕ Programează Întâlnire", style="Action.TButton", command=self._on_add_intalnire).pack(side=tk.RIGHT, padx=4)

        cols_i = ("id", "dosar", "client", "avocat", "data_intalnire", "locatie", "subiect")
        self.tree_intalniri = ttk.Treeview(sub_intalniri, columns=cols_i, show="headings")
        self.tree_intalniri.heading("id", text="ID")
        self.tree_intalniri.heading("dosar", text="Dosar")
        self.tree_intalniri.heading("client", text="Client")
        self.tree_intalniri.heading("avocat", text="Avocat Participant")
        self.tree_intalniri.heading("data_intalnire", text="Data și Ora")
        self.tree_intalniri.heading("locatie", text="Locație")
        self.tree_intalniri.heading("subiect", text="Subiect Consultare")

        self.tree_intalniri.column("id", width=45, anchor=tk.CENTER)
        self.tree_intalniri.column("dosar", width=140)
        self.tree_intalniri.column("client", width=180)
        self.tree_intalniri.column("avocat", width=160)
        self.tree_intalniri.column("data_intalnire", width=140, anchor=tk.CENTER)
        self.tree_intalniri.column("locatie", width=200)
        self.tree_intalniri.column("subiect", width=260)

        s_i = ttk.Scrollbar(sub_intalniri, orient=tk.VERTICAL, command=self.tree_intalniri.yview)
        self.tree_intalniri.configure(yscrollcommand=s_i.set)
        self.tree_intalniri.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        s_i.pack(side=tk.RIGHT, fill=tk.Y)

        self._load_termene()
        self._load_intalniri()

    def _load_termene(self):
        for r in self.tree_termene.get_children():
            self.tree_termene.delete(r)
        id_av = self.id_avocat if self.rol == "colaborator" else None
        doar_v = self.chk_urgente_var.get()
        termene = AppController.get_termene(doar_viitoare=doar_v, id_avocat=id_av)
        for t in termene:
            self.tree_termene.insert("", tk.END, values=(
                t["id_termen"], t["numar_dosar"], t["client"], t.get("instanta") or "-",
                str(t["data_termen"]), t.get("tip_termen") or "-", t.get("descriere") or "-",
                str(t["stare"]).upper()
            ))

    def _load_intalniri(self):
        for r in self.tree_intalniri.get_children():
            self.tree_intalniri.delete(r)
        intalniri = AppController.get_intalniri()
        for i in intalniri:
            self.tree_intalniri.insert("", tk.END, values=(
                i["id_intalnire"], i["numar_dosar"] or "-", i["client"] or "-",
                i.get("avocat_nume") or "Nealocat",
                str(i["data_intalnire"]), i["locatie"] or "-", i["subiect"]
            ))

    def _on_add_termen(self):
        dlg = TermenDialog(self.root, on_save=AppController.adauga_termen)
        self.root.wait_window(dlg)
        self._load_termene()

    def _on_update_termen_solutie(self):
        sel = self.tree_termene.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un termen din listă.")
            return
        tid, nr, _, _, _, _, desc_curr, stare_curr = self.tree_termene.item(sel[0])["values"]
        dlg = ActualizeazaStareTermenDialog(
            self.root,
            termen_id=tid,
            numar_dosar=nr,
            stare_curenta=stare_curr,
            descriere_curenta=desc_curr,
            on_save=AppController.actualizeaza_stare_termen
        )
        self.root.wait_window(dlg)
        self._load_termene()

    def _on_add_intalnire(self):
        dlg = IntalnireDialog(self.root, on_save=AppController.adauga_intalnire)
        self.root.wait_window(dlg)
        self._load_intalniri()

    def _on_confirm_presence(self):
        sel = self.tree_termene.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un termen din tabel.")
            return
        tid = self.tree_termene.item(sel[0])["values"][0]

        aid = self.id_avocat
        if not aid:
            avocati = AppController.get_avocati_options()
            if not avocati:
                messagebox.showwarning("Atenție", "Nu există avocați înregistrați.")
                return
            aid = avocati[0]["id"]

        ok, msg = AppController.confirma_prezenta_termen(tid, aid)
        if ok:
            messagebox.showinfo("Succes", msg)
            self._load_termene()
        else:
            messagebox.showerror("Eroare", msg)

    # =========================================================================
    # TAB 5: FACTURI & PLATI (titular, secretar)
    # =========================================================================
    def _build_financiar_tab(self):
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text=" 💰 Facturi & Plăți ")

        top_bar = ttk.Frame(tab)
        top_bar.pack(fill=tk.X, pady=(0, 10))

        self.chk_neachitate_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(top_bar, text="Doar neachitate / parțiale", variable=self.chk_neachitate_var, command=self._load_facturi).pack(side=tk.LEFT, padx=(0, 15))
        ttk.Button(top_bar, text="Refresh", command=self._load_facturi).pack(side=tk.LEFT, padx=4)

        act_box = ttk.Frame(top_bar)
        act_box.pack(side=tk.RIGHT)
        ttk.Button(act_box, text="➕ Emite Factură Nouă", style="Action.TButton", command=self._on_issue_invoice).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="💳 Înregistrează Plată (Atomic)", style="Action.TButton", command=self._on_register_payment).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="📜 Istoric Încasări", command=self._on_view_payments).pack(side=tk.LEFT, padx=4)

        cols = ("id", "numar", "dosar", "client", "data_emitere", "total", "platit", "rest", "stare")
        self.tree_facturi = ttk.Treeview(tab, columns=cols, show="headings")
        self.tree_facturi.heading("id", text="ID")
        self.tree_facturi.heading("numar", text="Nr. Factură")
        self.tree_facturi.heading("dosar", text="Dosar")
        self.tree_facturi.heading("client", text="Client")
        self.tree_facturi.heading("data_emitere", text="Data Emiterii")
        self.tree_facturi.heading("total", text="Total (RON)")
        self.tree_facturi.heading("platit", text="Încasat (RON)")
        self.tree_facturi.heading("rest", text="Rest Plată (RON)")
        self.tree_facturi.heading("stare", text="Stare")

        self.tree_facturi.column("id", width=45, anchor=tk.CENTER)
        self.tree_facturi.column("numar", width=110)
        self.tree_facturi.column("dosar", width=130)
        self.tree_facturi.column("client", width=190)
        self.tree_facturi.column("data_emitere", width=105, anchor=tk.CENTER)
        self.tree_facturi.column("total", width=105, anchor=tk.E)
        self.tree_facturi.column("platit", width=105, anchor=tk.E)
        self.tree_facturi.column("rest", width=110, anchor=tk.E)
        self.tree_facturi.column("stare", width=105, anchor=tk.CENTER)

        scroll = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.tree_facturi.yview)
        self.tree_facturi.configure(yscrollcommand=scroll.set)
        self.tree_facturi.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._load_facturi()

    def _load_facturi(self):
        for r in self.tree_facturi.get_children():
            self.tree_facturi.delete(r)
        doar_neachitate = self.chk_neachitate_var.get()
        facturi = AppController.get_facturi(doar_neachitate=doar_neachitate)
        for f in facturi:
            self.tree_facturi.insert("", tk.END, values=(
                f["id_factura"], f["numar_factura"], f["numar_dosar"], f["client"],
                str(f["data_emitere"]), f"{float(f['suma_totala']):,.2f}",
                f"{float(f['total_platit']):,.2f}", f"{float(f['rest_plata']):,.2f}",
                str(f["stare"]).upper()
            ))

    def _on_issue_invoice(self):
        dlg = InvoiceDialog(self.root, on_save=AppController.emite_factura)
        self.root.wait_window(dlg)
        self._load_facturi()

    def _on_register_payment(self):
        sel = self.tree_facturi.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați o factură din tabel pentru înregistrarea plății.")
            return
        fid, nr, _, client, _, total, _, rest, stare = self.tree_facturi.item(sel[0])["values"]
        clean_total = float(str(total).replace(",", ""))
        clean_rest = float(str(rest).replace(",", ""))

        if clean_rest <= 0 or str(stare).lower() == "achitata":
            messagebox.showinfo("Informație", "Această factură este deja achitată integral.")
            return

        f_info = {
            "id_factura": fid,
            "numar_factura": nr,
            "client": client,
            "suma_totala": clean_total,
            "rest_plata": clean_rest
        }

        def save_callback(factura_id, suma, metoda):
            return AppController.inregistreaza_plata(factura_id, self.id_utilizator, suma, metoda)

        dlg = PaymentDialog(self.root, f_info, on_save=save_callback)
        self.root.wait_window(dlg)
        self._load_facturi()

    def _on_view_payments(self):
        sel = self.tree_facturi.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați o factură.")
            return
        fid, nr, _, _, _, _, _, _, _ = self.tree_facturi.item(sel[0])["values"]
        dlg = IstoricPlatiDialog(self.root, factura_id=fid, numar_factura=nr)
        self.root.wait_window(dlg)

    # =========================================================================
    # TAB 6: PREDICTII AI (titular, secretar)
    # =========================================================================
    def _build_ai_tab(self):
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text=" 🤖 Predicții AI Plăți ")

        metric_frame = ttk.LabelFrame(tab, text=" Performanță Model Machine Learning (METRICI_MODEL) ", padding=12)
        metric_frame.pack(fill=tk.X, pady=(0, 10))

        self.lbl_ai_metrics = ttk.Label(metric_frame, text="Se încarcă metricile...", font=("Segoe UI", 10))
        self.lbl_ai_metrics.pack(side=tk.LEFT, padx=10)

        btn_run = ttk.Button(metric_frame, text="⚡ Actualizează / Antrenează Predicții AI", style="Action.TButton", command=self._on_run_ai_pipeline)
        btn_run.pack(side=tk.RIGHT, padx=10)

        # Filtre predictii
        filter_box = ttk.Frame(tab)
        filter_box.pack(fill=tk.X, pady=(5, 5))

        ttk.Label(filter_box, text="Predicții Comportament Plată Facturi (PREDICTIE_PLATA):", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        self.chk_ai_unpaid = tk.BooleanVar(value=False)
        ttk.Checkbutton(filter_box, text="Doar facturi neachitate / parțiale", variable=self.chk_ai_unpaid, command=self._load_ai_data).pack(side=tk.RIGHT, padx=10)

        cols = ("id", "factura", "client", "tip", "suma", "probabilitate", "zile_estimate", "clasa", "data")
        self.tree_ai = ttk.Treeview(tab, columns=cols, show="headings")
        self.tree_ai.heading("id", text="ID")
        self.tree_ai.heading("factura", text="Factură")
        self.tree_ai.heading("client", text="Client")
        self.tree_ai.heading("tip", text="Tip")
        self.tree_ai.heading("suma", text="Total (RON)")
        self.tree_ai.heading("probabilitate", text="Probabilitate La Timp")
        self.tree_ai.heading("zile_estimate", text="Zile Estimate")
        self.tree_ai.heading("clasa", text="Clasă / Recomandare")
        self.tree_ai.heading("data", text="Data Predicției")

        self.tree_ai.column("id", width=45, anchor=tk.CENTER)
        self.tree_ai.column("factura", width=110)
        self.tree_ai.column("client", width=200)
        self.tree_ai.column("tip", width=60, anchor=tk.CENTER)
        self.tree_ai.column("suma", width=110, anchor=tk.E)
        self.tree_ai.column("probabilitate", width=150, anchor=tk.CENTER)
        self.tree_ai.column("zile_estimate", width=110, anchor=tk.CENTER)
        self.tree_ai.column("clasa", width=140, anchor=tk.CENTER)
        self.tree_ai.column("data", width=140, anchor=tk.CENTER)

        scroll = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.tree_ai.yview)
        self.tree_ai.configure(yscrollcommand=scroll.set)
        self.tree_ai.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._load_ai_data()

    def _load_ai_data(self):
        m = AppController.get_metrici_ai()
        if m:
            acc_str = f"{m.acuratete * 100:.2f}%" if m.acuratete is not None else "-"
            f1_str = f"{m.f1_score:.4f}" if m.f1_score is not None else "-"
            r2_str = f"{m.r2_score:.4f}" if m.r2_score is not None else "-"
            mse_str = f"{m.mse:.2f}" if m.mse is not None else "-"
            txt = f"Model Activ: {m.nume_model}\n" \
                  f"Acuratețe (Clasificare): {acc_str} | F1-Score: {f1_str} | R² (Regresie): {r2_str} | MSE: {mse_str}\n" \
                  f"Eșantion: {m.numar_inregistrari} facturi | Antrenat la: {m.data_antrenare}"
            self.lbl_ai_metrics.config(text=txt)
        else:
            self.lbl_ai_metrics.config(text="Nu există modele antrenate. Apăsați butonul pentru a rula antrenarea.")

        for r in self.tree_ai.get_children():
            self.tree_ai.delete(r)

        doar_neachitate = self.chk_ai_unpaid.get()
        preds = AppController.get_predictii_ai(doar_neachitate=doar_neachitate)
        for p in preds:
            prob = f"{float(p['probabilitate_plata_la_timp']) * 100:.1f}%" if p["probabilitate_plata_la_timp"] is not None else "-"
            zile = f"{float(p['valoare_prezisa']):.1f} zile" if p["valoare_prezisa"] is not None else "-"
            self.tree_ai.insert("", tk.END, values=(
                p["id_predictie"], p["numar_factura"], p["client"], p["tip_client"],
                f"{float(p['suma_totala']):,.2f}", prob, zile, p["clasa_prezisa"], str(p["data_predictie"])
            ))

    def _on_run_ai_pipeline(self):
        ok, res = AppController.ruleaza_modul_ai()
        if ok:
            messagebox.showinfo(
                "Succes Pipeline AI",
                f"Modelul a fost antrenat și evaluat cu succes!\n\n"
                f"Acuratețe: {res['acuratete'] * 100:.2f}%\n"
                f"F1-Score: {res['f1_score']:.4f}\n"
                f"R² Score: {res['r2_score']:.4f}\n"
                f"Facturi evaluate: {res['numar_inregistrari']}\n"
                f"Rezultatele au fost persistate în baza de date."
            )
            self._load_ai_data()
        else:
            messagebox.showerror("Eroare AI", str(res))

    # =========================================================================
    # TAB 7: UTILIZATORI (doar titular)
    # =========================================================================
    def _build_utilizatori_tab(self):
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text=" 🔐 Utilizatori & Acces ")

        top_bar = ttk.Frame(tab)
        top_bar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(top_bar, text="Gestiune Conturi de Utilizator (Activare / Dezactivare):", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)

        act_box = ttk.Frame(top_bar)
        act_box.pack(side=tk.RIGHT)
        ttk.Button(act_box, text="➕ Adaugă Utilizator Nou", style="Action.TButton", command=self._on_add_utilizator).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="✔ Activează Cont", command=lambda: self._toggle_user(True)).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="⛔ Dezactivează Cont", command=lambda: self._toggle_user(False)).pack(side=tk.LEFT, padx=4)
        ttk.Button(act_box, text="Refresh", command=self._load_utilizatori).pack(side=tk.LEFT, padx=4)

        cols = ("id", "nume", "prenume", "email", "telefon", "rol", "activ")
        self.tree_users = ttk.Treeview(tab, columns=cols, show="headings")
        self.tree_users.heading("id", text="ID")
        self.tree_users.heading("nume", text="Nume")
        self.tree_users.heading("prenume", text="Prenume")
        self.tree_users.heading("email", text="Email")
        self.tree_users.heading("telefon", text="Telefon")
        self.tree_users.heading("rol", text="Rol")
        self.tree_users.heading("activ", text="Stare Cont")

        self.tree_users.column("id", width=45, anchor=tk.CENTER)
        self.tree_users.column("nume", width=140)
        self.tree_users.column("prenume", width=140)
        self.tree_users.column("email", width=220)
        self.tree_users.column("telefon", width=120)
        self.tree_users.column("rol", width=100, anchor=tk.CENTER)
        self.tree_users.column("activ", width=90, anchor=tk.CENTER)

        scroll = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.tree_users.yview)
        self.tree_users.configure(yscrollcommand=scroll.set)
        self.tree_users.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._load_utilizatori()

    def _load_utilizatori(self):
        for r in self.tree_users.get_children():
            self.tree_users.delete(r)
        users = AppController.get_utilizatori()
        for u in users:
            self.tree_users.insert("", tk.END, values=(
                u.id_utilizator, u.nume, u.prenume, u.email,
                u.telefon or "-", u.rol.upper(), "ACTIV" if u.activ else "INACTIV"
            ))

    def _on_add_utilizator(self):
        dlg = UtilizatorDialog(self.root, on_save=AppController.adauga_utilizator)
        self.root.wait_window(dlg)
        self._load_utilizatori()

    def _toggle_user(self, activeaza: bool):
        sel = self.tree_users.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un utilizator din listă.")
            return
        uid, nume, prenume, _, _, _, _ = self.tree_users.item(sel[0])["values"]

        ok, msg = AppController.toggle_utilizator_activ(uid, activeaza=activeaza, current_user_id=self.id_utilizator)
        if ok:
            messagebox.showinfo("Succes", msg)
            self._load_utilizatori()
        else:
            messagebox.showwarning("Atenție", msg)

    # =========================================================================
    # TAB 8: PORTAL CLIENT (doar rol 'client')
    # =========================================================================
    def _build_portal_client_tab(self):
        portal_nb = ttk.Notebook(self.notebook)
        self.notebook.add(portal_nb, text=" 📂 Portal Client ")

        # 1. Subtab: Dosarele Mele
        sub_dosare = ttk.Frame(portal_nb, padding=15)
        portal_nb.add(sub_dosare, text=" 📁 Dosarele Mele ")

        nume = self.session.get("nume_complet", "")
        ttk.Label(sub_dosare, text=f"Bine ați venit, {nume}!", font=("Segoe UI", 12, "bold"), foreground="#1a365d").pack(anchor=tk.W, pady=(0, 4))
        ttk.Label(sub_dosare, text="Consultați stadiul dosarelor dumneavoastră și următorul termen de judecată:").pack(anchor=tk.W, pady=(0, 10))

        cols = ("id", "numar", "instanta", "obiect", "faza", "stare", "urmatorul_termen")
        self.tree_client_dosare = ttk.Treeview(sub_dosare, columns=cols, show="headings", height=8)
        self.tree_client_dosare.heading("id", text="ID")
        self.tree_client_dosare.heading("numar", text="Număr Dosar")
        self.tree_client_dosare.heading("instanta", text="Instanță")
        self.tree_client_dosare.heading("obiect", text="Obiect Cauză")
        self.tree_client_dosare.heading("faza", text="Fază Procedurală")
        self.tree_client_dosare.heading("stare", text="Stare")
        self.tree_client_dosare.heading("urmatorul_termen", text="Următorul Termen")

        self.tree_client_dosare.column("id", width=45, anchor=tk.CENTER)
        self.tree_client_dosare.column("numar", width=140)
        self.tree_client_dosare.column("instanta", width=180)
        self.tree_client_dosare.column("obiect", width=250)
        self.tree_client_dosare.column("faza", width=100, anchor=tk.CENTER)
        self.tree_client_dosare.column("stare", width=85, anchor=tk.CENTER)
        self.tree_client_dosare.column("urmatorul_termen", width=160, anchor=tk.CENTER)
        self.tree_client_dosare.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 2. Subtab: Documentele Mele & Depunere Acte
        sub_docs = ttk.Frame(portal_nb, padding=15)
        portal_nb.add(sub_docs, text=" 📤 Documentele Mele & Depunere Acte ")

        ttk.Label(sub_docs, text="Transmiteți un document justificativ sau probatoriu către avocat:", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W, pady=(0, 10))

        up_box = ttk.LabelFrame(sub_docs, text=" Formular Încărcare Document Nou ", padding=12)
        up_box.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(up_box, text="Dosar asociat:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.cmb_my_dossiers = ttk.Combobox(up_box, width=40, state="readonly")
        self.cmb_my_dossiers.grid(row=0, column=1, sticky=tk.W, padx=10, pady=5)

        ttk.Label(up_box, text="Denumire document:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.txt_doc_name = ttk.Entry(up_box, width=43)
        self.txt_doc_name.grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)

        ttk.Label(up_box, text="Tip document:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.cmb_doc_tip = ttk.Combobox(up_box, values=["cerere", "intampinare", "probatoriu", "hotarare"], width=40, state="readonly")
        self.cmb_doc_tip.set("probatoriu")
        self.cmb_doc_tip.grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)

        ttk.Label(up_box, text="Fișier:").grid(row=3, column=0, sticky=tk.W, pady=5)
        p_frame = ttk.Frame(up_box)
        p_frame.grid(row=3, column=1, sticky=tk.W, padx=10, pady=5)
        self.txt_doc_path = ttk.Entry(p_frame, width=30)
        self.txt_doc_path.pack(side=tk.LEFT)
        ttk.Button(p_frame, text="Alege Fișier...", command=self._browse_file).pack(side=tk.LEFT, padx=5)

        ttk.Button(up_box, text="Depune Document în Dosar", style="Action.TButton", command=self._on_submit_document).grid(row=4, column=1, sticky=tk.W, padx=10, pady=10)

        # Tabel documente existente ale clientului
        ttk.Label(sub_docs, text="Documente depuse în dosarele dumneavoastră:", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(5, 5))

        d_cols = ("id", "dosar", "denumire", "tip", "cale", "data")
        self.tree_client_docs = ttk.Treeview(sub_docs, columns=d_cols, show="headings", height=6)
        self.tree_client_docs.heading("id", text="ID")
        self.tree_client_docs.heading("dosar", text="Dosar")
        self.tree_client_docs.heading("denumire", text="Denumire")
        self.tree_client_docs.heading("tip", text="Tip")
        self.tree_client_docs.heading("cale", text="Cale Fișier")
        self.tree_client_docs.heading("data", text="Data Încărcării")

        self.tree_client_docs.column("id", width=40, anchor=tk.CENTER)
        self.tree_client_docs.column("dosar", width=130)
        self.tree_client_docs.column("denumire", width=180)
        self.tree_client_docs.column("tip", width=100)
        self.tree_client_docs.column("cale", width=220)
        self.tree_client_docs.column("data", width=120, anchor=tk.CENTER)
        self.tree_client_docs.pack(fill=tk.BOTH, expand=True)

        self._load_client_portal()

    def _browse_file(self):
        f = filedialog.askopenfilename(
            title="Alege documentul",
            filetypes=[("Toate fișierele", "*.*"), ("PDF", "*.pdf"), ("Imagini", "*.jpg;*.png"), ("Word", "*.docx")]
        )
        if f:
            self.txt_doc_path.delete(0, tk.END)
            self.txt_doc_path.insert(0, f)

    def _load_client_portal(self):
        # 1. Dosare
        for r in self.tree_client_dosare.get_children():
            self.tree_client_dosare.delete(r)

        dossiers = AppController.get_dosare_portal_client(self.id_client)
        self.client_dosare_map = {}
        for d in dossiers:
            termen = str(d["urmatorul_termen"]) if d["urmatorul_termen"] else "Niciunul stabilit"
            self.tree_client_dosare.insert("", tk.END, values=(
                d["id_dosar"], d["numar_dosar"], d["instanta"],
                d["obiect_cauza"], str(d["faza_procedurala"]).capitalize(),
                str(d["stare"]).upper(), termen
            ))
            label = f"Dosar #{d['id_dosar']} - {d['numar_dosar']} ({d['obiect_cauza'][:30]})"
            self.client_dosare_map[label] = d["id_dosar"]

        vals = list(self.client_dosare_map.keys())
        self.cmb_my_dossiers["values"] = vals
        if vals:
            self.cmb_my_dossiers.current(0)
        else:
            self.cmb_my_dossiers.set("")

        # 2. Documente
        for r in self.tree_client_docs.get_children():
            self.tree_client_docs.delete(r)
        docs = AppController.get_documente_portal_client(self.id_client)
        for doc in docs:
            self.tree_client_docs.insert("", tk.END, values=(
                doc["id_document"], doc["numar_dosar"], doc["denumire"],
                doc["tip_document"], doc["cale_fisier"], str(doc["data_incarcare"])
            ))

    def _on_submit_document(self):
        d_label = self.cmb_my_dossiers.get()
        did = self.client_dosare_map.get(d_label)
        if not did:
            messagebox.showwarning("Atenție", "Nu aveți niciun dosar asociat în care să puteți depune documente.")
            return

        nume = self.txt_doc_name.get()
        tip = self.cmb_doc_tip.get()
        cale = self.txt_doc_path.get()

        ok, res = AppController.adauga_document(did, self.id_utilizator, nume, tip, cale)
        if ok:
            messagebox.showinfo("Succes", "Documentul a fost depus cu succes în dosar!")
            self.txt_doc_name.delete(0, tk.END)
            self.txt_doc_path.delete(0, tk.END)
            self._load_client_portal()
        else:
            messagebox.showerror("Eroare", res)
