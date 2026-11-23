import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from app.controllers.app_controller import AppController


# dialog simplu pentru adaugat sau editat clienti
class ClientDialog(tk.Toplevel):
    def __init__(self, parent, title="Client", client_data=None, on_save=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("460x390")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.client_data = client_data
        self.on_save = on_save

        self._build_ui()
        self._center(parent)

    def _center(self, parent):
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 230
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 195
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _build_ui(self):
        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Tip Client:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_tip = ttk.Combobox(f, values=["PF", "PJ"], state="readonly")
        self.cmb_tip.set(self.client_data.get("tip_client", "PF") if self.client_data else "PF")
        self.cmb_tip.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Nume / Denumire:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_nume = ttk.Entry(f)
        if self.client_data:
            self.txt_nume.insert(0, self.client_data.get("nume_denumire", ""))
        self.txt_nume.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="CNP / CUI:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_cnp = ttk.Entry(f)
        if self.client_data:
            self.txt_cnp.insert(0, self.client_data.get("cnp_cui", ""))
            self.txt_cnp.configure(state="disabled")
        self.txt_cnp.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Adresă:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_adresa = ttk.Entry(f)
        if self.client_data:
            self.txt_adresa.insert(0, self.client_data.get("adresa", "") or "")
        self.txt_adresa.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Salvează", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        tip = self.cmb_tip.get()
        nume = self.txt_nume.get()
        cnp = self.txt_cnp.get() if self.txt_cnp["state"] != "disabled" else self.client_data.get("cnp_cui")
        adresa = self.txt_adresa.get()

        if self.on_save:
            ok, msg = self.on_save(tip, nume, cnp, adresa)
            if ok:
                self.destroy()
            else:
                messagebox.showerror("Eroare Validare", msg, parent=self)


# fereastra pentru adaugarea si stergerea metodelor de contact ale unui client
class ContactsDialog(tk.Toplevel):
    def __init__(self, parent, client_id, client_nume):
        super().__init__(parent)
        self.title(f"Contacte Client: {client_nume}")
        self.geometry("560x420")
        self.transient(parent)
        self.grab_set()
        self.client_id = client_id

        self._build_ui()
        self._load_contacts()

    def _build_ui(self):
        f = ttk.Frame(self, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        cols = ("id", "tip", "valoare", "principal")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=7)
        self.tree.heading("id", text="ID")
        self.tree.heading("tip", text="Tip")
        self.tree.heading("valoare", text="Valoare")
        self.tree.heading("principal", text="Principal")
        self.tree.column("id", width=40, anchor=tk.CENTER)
        self.tree.column("tip", width=100)
        self.tree.column("valoare", width=260)
        self.tree.column("principal", width=80, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        add_frame = ttk.LabelFrame(f, text=" Adaugă Contact Nou ", padding=10)
        add_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(add_frame, text="Tip:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.cmb_tip = ttk.Combobox(add_frame, values=["telefon", "email", "fax"], width=10, state="readonly")
        self.cmb_tip.set("telefon")
        self.cmb_tip.grid(row=0, column=1, padx=5)

        ttk.Label(add_frame, text="Valoare:").grid(row=0, column=2, padx=5, sticky=tk.W)
        self.txt_val = ttk.Entry(add_frame, width=20)
        self.txt_val.grid(row=0, column=3, padx=5)

        self.chk_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(add_frame, text="Principal", variable=self.chk_var).grid(row=0, column=4, padx=5)

        ttk.Button(add_frame, text="Adaugă", command=self._add).grid(row=0, column=5, padx=5)

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="🗑 Șterge Contact Selectat", command=self._delete).pack(side=tk.LEFT)
        ttk.Button(btn_box, text="Închide", command=self.destroy).pack(side=tk.RIGHT)

    def _load_contacts(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        contacts = AppController.get_contacte_client(self.client_id)
        for c in contacts:
            self.tree.insert("", tk.END, values=(c.id_contact, c.tip_contact, c.valoare, "DA" if c.principal else "NU"))

    def _add(self):
        tip = self.cmb_tip.get()
        val = self.txt_val.get()
        p = self.chk_var.get()
        ok, res = AppController.adauga_contact(self.client_id, tip, val, p)
        if ok:
            self.txt_val.delete(0, tk.END)
            self._load_contacts()
        else:
            messagebox.showerror("Eroare", res, parent=self)

    def _delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un contact din listă.", parent=self)
            return
        cid = self.tree.item(sel[0])["values"][0]
        ok, res = AppController.sterge_contact(cid)
        if ok:
            self._load_contacts()
        else:
            messagebox.showerror("Eroare", res, parent=self)


# afiseaza rapid sumele facturate, incasate si soldul restant al clientului
class SituatieFinanciaraDialog(tk.Toplevel):
    def __init__(self, parent, client_id):
        super().__init__(parent)
        self.title("Situație Financiară Client")
        self.geometry("450x330")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        info = AppController.get_situatie_financiara(client_id)
        self._build_ui(info)

    def _build_ui(self, info):
        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        if not info:
            ttk.Label(f, text="Nu există informații financiare disponibile pentru acest client.").pack(pady=20)
            ttk.Button(f, text="Închide", command=self.destroy).pack(side=tk.BOTTOM)
            return

        ttk.Label(f, text=f"Client: {info['nume_denumire']}", font=("Segoe UI", 12, "bold"), foreground="#1a365d").pack(anchor=tk.W, pady=(0, 2))
        ttk.Label(f, text=f"Cod identificare: {info['cnp_cui']}", font=("Segoe UI", 9)).pack(anchor=tk.W, pady=(0, 15))

        box = ttk.LabelFrame(f, text=" Rezumat Financiar Facturi & Încasări ", padding=15)
        box.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        total_f = info.get("total_facturi", 0)
        tot_fact = float(info.get("total_facturat", 0))
        tot_inc = float(info.get("total_incasat", 0))
        rest = float(info.get("rest_de_plata", 0))

        ttk.Label(box, text=f"Total facturi emise: {total_f}").pack(anchor=tk.W, pady=3)
        ttk.Label(box, text=f"Valoare totală facturată: {tot_fact:,.2f} RON", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=3)
        ttk.Label(box, text=f"Valoare totală încasată: {tot_inc:,.2f} RON", foreground="#2b6cb0").pack(anchor=tk.W, pady=3)

        color = "#c53030" if rest > 0 else "#2f855a"
        ttk.Label(box, text=f"Rest de plată / Sold restant: {rest:,.2f} RON", font=("Segoe UI", 11, "bold"), foreground=color).pack(anchor=tk.W, pady=(6, 3))

        ttk.Button(f, text="Închide", command=self.destroy).pack(side=tk.RIGHT)


# dialog pentru deschiderea unui dosar nou cu client si instanta
class DosarDialog(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title("Deschidere Dosar Nou")
        self.geometry("520x430")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_save = on_save

        self.clients = AppController.get_clienti_options()
        self.courts = AppController.get_instante_options()

        self._build_ui()

    def _build_ui(self):
        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Client:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.client_map = {c["label"]: c["id"] for c in self.clients}
        self.cmb_client = ttk.Combobox(f, values=list(self.client_map.keys()), state="readonly")
        if self.client_map:
            self.cmb_client.current(0)
        self.cmb_client.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Instanță:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.court_map = {inst["label"]: inst["id"] for inst in self.courts}
        self.cmb_inst = ttk.Combobox(f, values=list(self.court_map.keys()), state="readonly")
        if self.court_map:
            self.cmb_inst.current(0)
        self.cmb_inst.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Număr Dosar (ex. 1234/100/2026):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_nr = ttk.Entry(f)
        self.txt_nr.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Obiectul Cauzei:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_obiect = ttk.Entry(f)
        self.txt_obiect.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Fază Procedurală:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_faza = ttk.Combobox(f, values=["fond", "apel", "recurs"], state="readonly")
        self.cmb_faza.set("fond")
        self.cmb_faza.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Deschide Dosar", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        c_label = self.cmb_client.get()
        i_label = self.cmb_inst.get()
        nr = self.txt_nr.get()
        obiect = self.txt_obiect.get()
        faza = self.cmb_faza.get()

        id_client = self.client_map.get(c_label)
        id_instanta = self.court_map.get(i_label)

        ok, msg = self.on_save(id_client, id_instanta, nr, obiect, faza)
        if ok:
            self.destroy()
        else:
            messagebox.showerror("Eroare", msg, parent=self)


# dialog pentru schimbat starea si faza procedurala a dosarului
class StareDosarDialog(tk.Toplevel):
    def __init__(self, parent, dosar_id, numar_dosar, stare_curenta, faza_curenta, on_save):
        super().__init__(parent)
        self.title(f"Stare & Fază: {numar_dosar}")
        self.geometry("380x240")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.dosar_id = dosar_id
        self.on_save = on_save

        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Stare dosar:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_stare = ttk.Combobox(f, values=["activ", "solutionat", "suspendat", "arhivat"], state="readonly")
        self.cmb_stare.set(str(stare_curenta).lower())
        self.cmb_stare.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Fază procedurală:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_faza = ttk.Combobox(f, values=["fond", "apel", "recurs"], state="readonly")
        self.cmb_faza.set(str(faza_curenta).lower())
        self.cmb_faza.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Salvează", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        ok, msg = self.on_save(self.dosar_id, self.cmb_stare.get(), self.cmb_faza.get())
        if ok:
            self.destroy()
        else:
            messagebox.showerror("Eroare", msg, parent=self)


# dialog pentru asignarea unui avocat pe dosar
class AlocaAvocatDialog(tk.Toplevel):
    def __init__(self, parent, dosar_id, numar_dosar, on_save):
        super().__init__(parent)
        self.title(f"Alocare Avocat - Dosar {numar_dosar}")
        self.geometry("450x260")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.dosar_id = dosar_id
        self.on_save = on_save

        avocati = AppController.get_avocati_options()
        self.av_map = {a["label"]: a["id"] for a in avocati}

        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Alege Avocatul:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_av = ttk.Combobox(f, values=list(self.av_map.keys()), state="readonly")
        if self.av_map:
            self.cmb_av.current(0)
        self.cmb_av.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Rol în dosar:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_rol = ttk.Combobox(f, values=["coordonator", "pleadant", "consultant"], state="readonly")
        self.cmb_rol.set("pleadant")
        self.cmb_rol.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Alocă", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        aid = self.av_map.get(self.cmb_av.get())
        ok, msg = self.on_save(self.dosar_id, aid, self.cmb_rol.get())
        if ok:
            messagebox.showinfo("Succes", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Eroare", msg, parent=self)


# arata toti avocatii din dosar si permite revocarea lor
class EchipaAvocatiDialog(tk.Toplevel):
    def __init__(self, parent, dosar_id, numar_dosar):
        super().__init__(parent)
        self.title(f"Echipa de Avocați - Dosar {numar_dosar}")
        self.geometry("560x360")
        self.transient(parent)
        self.grab_set()
        self.dosar_id = dosar_id

        self._build_ui()
        self._load_lawyers()

    def _build_ui(self):
        f = ttk.Frame(self, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        cols = ("id_avocat", "nume", "specializare", "rol", "data")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=8)
        self.tree.heading("id_avocat", text="ID")
        self.tree.heading("nume", text="Avocat")
        self.tree.heading("specializare", text="Specializare")
        self.tree.heading("rol", text="Rol în dosar")
        self.tree.heading("data", text="Data Asocierii")

        self.tree.column("id_avocat", width=40, anchor=tk.CENTER)
        self.tree.column("nume", width=160)
        self.tree.column("specializare", width=140)
        self.tree.column("rol", width=100, anchor=tk.CENTER)
        self.tree.column("data", width=100, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="🚫 Revocă Avocat Selectat", command=self._revoke).pack(side=tk.LEFT)
        ttk.Button(btn_box, text="Închide", command=self.destroy).pack(side=tk.RIGHT)

    def _load_lawyers(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        lawyers = AppController.get_avocati_dosar(self.dosar_id)
        for l in lawyers:
            self.tree.insert("", tk.END, values=(
                l["id_avocat"], f"{l['nume']} {l['prenume']}",
                l["specializare"] or "-", l["rol_in_dosar"].capitalize(),
                str(l["data_asociere"])
            ))

    def _revoke(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atenție", "Selectați un avocat din listă pentru revocare.", parent=self)
            return
        aid, nume, _, _, _ = self.tree.item(sel[0])["values"]
        if messagebox.askyesno("Confirmare", f"Sigur doriți să revocați avocatul '{nume}' din acest dosar?", parent=self):
            ok, msg = AppController.elimina_avocat_dosar(self.dosar_id, aid)
            if ok:
                messagebox.showinfo("Succes", msg, parent=self)
                self._load_lawyers()
            else:
                messagebox.showerror("Eroare", msg, parent=self)


# lista documentelor din dosar si incarcare de fisiere noi
class DocumenteDosarDialog(tk.Toplevel):
    def __init__(self, parent, dosar_id, numar_dosar, id_utilizator):
        super().__init__(parent)
        self.title(f"Documente Dosar: {numar_dosar}")
        self.geometry("680x460")
        self.transient(parent)
        self.grab_set()
        self.dosar_id = dosar_id
        self.id_utilizator = id_utilizator

        self._build_ui()
        self._load_docs()

    def _build_ui(self):
        f = ttk.Frame(self, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        cols = ("id", "denumire", "tip", "cale", "data")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=8)
        self.tree.heading("id", text="ID")
        self.tree.heading("denumire", text="Denumire")
        self.tree.heading("tip", text="Tip")
        self.tree.heading("cale", text="Cale / Fișier")
        self.tree.heading("data", text="Data Încărcării")
        self.tree.column("id", width=40, anchor=tk.CENTER)
        self.tree.column("denumire", width=180)
        self.tree.column("tip", width=100)
        self.tree.column("cale", width=220)
        self.tree.column("data", width=120, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        add_box = ttk.LabelFrame(f, text=" Adaugă Document la Dosar ", padding=10)
        add_box.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(add_box, text="Denumire:").grid(row=0, column=0, padx=4, sticky=tk.W)
        self.txt_den = ttk.Entry(add_box, width=22)
        self.txt_den.grid(row=0, column=1, padx=4)

        ttk.Label(add_box, text="Tip:").grid(row=0, column=2, padx=4, sticky=tk.W)
        self.cmb_tip = ttk.Combobox(add_box, values=["cerere", "intampinare", "probatoriu", "hotarare"], width=12, state="readonly")
        self.cmb_tip.set("cerere")
        self.cmb_tip.grid(row=0, column=3, padx=4)

        ttk.Label(add_box, text="Fișier:").grid(row=1, column=0, padx=4, pady=5, sticky=tk.W)
        self.txt_cale = ttk.Entry(add_box, width=22)
        self.txt_cale.grid(row=1, column=1, padx=4, pady=5)
        ttk.Button(add_box, text="Alege...", command=self._browse).grid(row=1, column=2, padx=4, pady=5)

        ttk.Button(add_box, text="Încarcă Document", command=self._add).grid(row=1, column=3, padx=4, pady=5)

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Închide", command=self.destroy).pack(side=tk.RIGHT)

    def _browse(self):
        f = filedialog.askopenfilename(title="Alege documentul", parent=self)
        if f:
            self.txt_cale.delete(0, tk.END)
            self.txt_cale.insert(0, f)

    def _load_docs(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        docs = AppController.get_documente_dosar(self.dosar_id)
        for d in docs:
            self.tree.insert("", tk.END, values=(d.id_document, d.denumire, d.tip_document, d.cale_fisier, str(d.data_incarcare)))

    def _add(self):
        den = self.txt_den.get()
        tip = self.cmb_tip.get()
        cale = self.txt_cale.get()
        ok, res = AppController.adauga_document(self.dosar_id, self.id_utilizator, den, tip, cale)
        if ok:
            self.txt_den.delete(0, tk.END)
            self.txt_cale.delete(0, tk.END)
            self._load_docs()
        else:
            messagebox.showerror("Eroare", res, parent=self)


# programare termen nou de judecata
class TermenDialog(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title("Programare Termen Nou")
        self.geometry("500x340")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_save = on_save

        dosare = AppController.get_dosare_options()
        self.d_map = {d["label"]: d["id"] for d in dosare}

        self._build_ui()

    def _build_ui(self):
        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Dosar:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_dosar = ttk.Combobox(f, values=list(self.d_map.keys()), state="readonly")
        if self.d_map:
            self.cmb_dosar.current(0)
        self.cmb_dosar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Data și Ora (format: YYYY-MM-DD HH:MM):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_data = ttk.Entry(f)
        self.txt_data.insert(0, "2026-12-05 09:00")
        self.txt_data.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Tip Termen:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_tip = ttk.Combobox(f, values=["sedinta de judecata", "termen administrativ", "pronuntare"], state="readonly")
        self.cmb_tip.set("sedinta de judecata")
        self.cmb_tip.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Descriere / Observații ședință:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_desc = ttk.Entry(f)
        self.txt_desc.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Programează Termen", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        did = self.d_map.get(self.cmb_dosar.get())
        data_t = self.txt_data.get()
        tip_t = self.cmb_tip.get()
        desc = self.txt_desc.get()

        ok, msg = self.on_save(did, data_t, tip_t, desc)
        if ok:
            self.destroy()
        else:
            messagebox.showerror("Eroare", msg, parent=self)


# actualizare solutie instanta si stare termen (programat / amanat / finalizat)
class ActualizeazaStareTermenDialog(tk.Toplevel):
    def __init__(self, parent, termen_id, numar_dosar, stare_curenta, descriere_curenta, on_save):
        super().__init__(parent)
        self.title(f"Actualizare Stare Termen - Dosar {numar_dosar}")
        self.geometry("450x260")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.termen_id = termen_id
        self.on_save = on_save

        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Stare termen:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_stare = ttk.Combobox(f, values=["programat", "amanat", "finalizat"], state="readonly")
        self.cmb_stare.set(str(stare_curenta).lower())
        self.cmb_stare.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Soluție pe scurt / Dispoziții instanță:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_desc = ttk.Entry(f)
        if descriere_curenta and descriere_curenta != "-":
            self.txt_desc.insert(0, descriere_curenta)
        self.txt_desc.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Salvează", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        stare = self.cmb_stare.get()
        desc = self.txt_desc.get()
        ok, msg = self.on_save(self.termen_id, stare, desc)
        if ok:
            messagebox.showinfo("Succes", msg, parent=self)
            self.destroy()
        else:
            messagebox.showerror("Eroare", msg, parent=self)


# programare consultatie sau sedinta cu clientul si avocatul
class IntalnireDialog(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title("Programare Consultare / Întâlnire")
        self.geometry("520x400")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_save = on_save

        dosare = AppController.get_dosare_options()
        self.d_map = {d["label"]: d["id"] for d in dosare}

        avocati = AppController.get_avocati_options()
        self.av_map = {a["label"]: a["id"] for a in avocati}

        self._build_ui()

    def _build_ui(self):
        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Dosar asociat:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_dosar = ttk.Combobox(f, values=list(self.d_map.keys()), state="readonly")
        if self.d_map:
            self.cmb_dosar.current(0)
        self.cmb_dosar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Avocat participant:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_avocat = ttk.Combobox(f, values=list(self.av_map.keys()), state="readonly")
        if self.av_map:
            self.cmb_avocat.current(0)
        self.cmb_avocat.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Data și Ora (format: YYYY-MM-DD HH:MM):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_data = ttk.Entry(f)
        self.txt_data.insert(0, "2026-12-02 14:00")
        self.txt_data.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Locație:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_locatie = ttk.Entry(f)
        self.txt_locatie.insert(0, "Sediul Cabinetului, Sala de Ședințe")
        self.txt_locatie.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Subiect consultare:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_subiect = ttk.Entry(f)
        self.txt_subiect.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Programează Întâlnire", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        did = self.d_map.get(self.cmb_dosar.get())
        aid = self.av_map.get(self.cmb_avocat.get())
        data_i = self.txt_data.get()
        loc = self.txt_locatie.get()
        sub = self.txt_subiect.get()

        ok, msg = self.on_save(did, data_i, loc, sub, aid)
        if ok:
            self.destroy()
        else:
            messagebox.showerror("Eroare", msg, parent=self)


# emitere factura noua pe dosar
class InvoiceDialog(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title("Emitere Factură Nouă")
        self.geometry("480x300")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_save = on_save

        dosare = AppController.get_dosare_options()
        self.dosar_map = {d["label"]: d["id"] for d in dosare}

        self._build_ui()

    def _build_ui(self):
        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Dosar:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_dosar = ttk.Combobox(f, values=list(self.dosar_map.keys()), state="readonly")
        if self.dosar_map:
            self.cmb_dosar.current(0)
        self.cmb_dosar.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Număr Factură (ex. JD-2026-101):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_nr = ttk.Entry(f)
        self.txt_nr.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Sumă Totală (RON):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_suma = ttk.Entry(f)
        self.txt_suma.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Emite Factură", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        d_label = self.cmb_dosar.get()
        nr = self.txt_nr.get()
        suma = self.txt_suma.get()
        id_dosar = self.dosar_map.get(d_label)

        ok, msg = self.on_save(id_dosar, nr, suma)
        if ok:
            self.destroy()
        else:
            messagebox.showerror("Eroare Emitere", msg, parent=self)


# inregistrare plata cu verificare sa nu depaseasca restul de plata
class PaymentDialog(tk.Toplevel):
    def __init__(self, parent, factura_info, on_save):
        super().__init__(parent)
        self.title(f"Înregistrare Plată: {factura_info['numar_factura']}")
        self.geometry("460x340")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.f_info = factura_info
        self.on_save = on_save

        self._build_ui()

    def _build_ui(self):
        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        info_text = f"Factură: {self.f_info['numar_factura']} | Client: {self.f_info['client']}\n" \
                    f"Total: {self.f_info['suma_totala']:,.2f} RON | Rest de plată: {float(self.f_info['rest_plata']):,.2f} RON"
        ttk.Label(f, text=info_text, font=("Segoe UI", 9, "italic"), foreground="#2b6cb0").pack(anchor=tk.W, pady=(0, 15))

        ttk.Label(f, text="Sumă de plată (RON):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_suma = ttk.Entry(f)
        self.txt_suma.insert(0, f"{float(self.f_info['rest_plata']):.2f}")
        self.txt_suma.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(f, text="Metodă de plată:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_metoda = ttk.Combobox(
            f,
            values=["transfer bancar", "ordin de plata", "card", "numerar"],
            state="readonly"
        )
        self.cmb_metoda.set("transfer bancar")
        self.cmb_metoda.pack(fill=tk.X, pady=(0, 20))

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Confirmă Plata (Tranzacție Atomică)", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _save(self):
        suma = self.txt_suma.get()
        metoda = self.cmb_metoda.get()
        ok, msg = self.on_save(self.f_info["id_factura"], suma, metoda)
        if ok:
            messagebox.showinfo("Succes", "Plata a fost înregistrată cu succes în tranzacție atomică!", parent=self)
            self.destroy()
        else:
            messagebox.showerror("Eroare Plată", msg, parent=self)


# afiseaza platile inregistrate pe o factura
class IstoricPlatiDialog(tk.Toplevel):
    def __init__(self, parent, factura_id, numar_factura):
        super().__init__(parent)
        self.title(f"Istoric Încasări - Factura {numar_factura}")
        self.geometry("520x320")
        self.transient(parent)

        f = ttk.Frame(self, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        cols = ("id", "data", "suma", "metoda")
        tree = ttk.Treeview(f, columns=cols, show="headings", height=8)
        tree.heading("id", text="ID Plată")
        tree.heading("data", text="Data Plății")
        tree.heading("suma", text="Sumă (RON)")
        tree.heading("metoda", text="Metodă")
        tree.column("id", width=50, anchor=tk.CENTER)
        tree.column("data", width=150, anchor=tk.CENTER)
        tree.column("suma", width=120, anchor=tk.E)
        tree.column("metoda", width=140)
        tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        plati = AppController.get_plati_factura(factura_id)
        for p in plati:
            tree.insert("", tk.END, values=(p.id_plata, str(p.data_plata), f"{p.suma_platita:,.2f}", p.metoda_plata.title()))

        ttk.Button(f, text="Închide", command=self.destroy).pack(side=tk.RIGHT)


# formular creare utilizator nou cu rol si parola bcrypt
class UtilizatorDialog(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title("Adăugare Utilizator Nou")
        self.geometry("480x480")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_save = on_save

        self._clienti_fara_cont = AppController.get_clienti_fara_cont()
        self._client_map = {c["label"]: c["id"] for c in self._clienti_fara_cont}

        self._build_ui()

    def _build_ui(self):
        f = ttk.Frame(self, padding=20)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Nume:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_nume = ttk.Entry(f)
        self.txt_nume.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(f, text="Prenume:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_prenume = ttk.Entry(f)
        self.txt_prenume.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(f, text="Email (Login):", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_email = ttk.Entry(f)
        self.txt_email.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(f, text="Telefon:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_tel = ttk.Entry(f)
        self.txt_tel.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(f, text="Rol:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.cmb_rol = ttk.Combobox(f, values=["colaborator", "secretar", "client", "titular"], state="readonly")
        self.cmb_rol.set("colaborator")
        self.cmb_rol.pack(fill=tk.X, pady=(0, 8))
        self.cmb_rol.bind("<<ComboboxSelected>>", self._on_rol_change)

        ttk.Label(f, text="Parolă inițială:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, pady=(0, 2))
        self.txt_parola = ttk.Entry(f, show="•")
        self.txt_parola.insert(0, "parola_hash_123")
        self.txt_parola.pack(fill=tk.X, pady=(0, 8))

        # Cadru conditional pentru avocat sau client
        self.extra_frame = ttk.Frame(f)
        self.extra_frame.pack(fill=tk.X, pady=(0, 15))

        self.lbl_extra = ttk.Label(self.extra_frame, text="Specializare avocat:", font=("Segoe UI", 9, "bold"))
        self.lbl_extra.pack(anchor=tk.W, pady=(0, 2))
        self.txt_extra = ttk.Entry(self.extra_frame)
        self.txt_extra.insert(0, "Drept civil și comercial")
        self.txt_extra.pack(fill=tk.X)

        self.cmb_client_link = ttk.Combobox(self.extra_frame, values=list(self._client_map.keys()), state="readonly")

        btn_box = ttk.Frame(f)
        btn_box.pack(fill=tk.X)
        ttk.Button(btn_box, text="Creează Utilizator", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_box, text="Anulează", command=self.destroy).pack(side=tk.RIGHT)

    def _on_rol_change(self, event=None):
        rol = self.cmb_rol.get()
        if rol in ("colaborator", "titular"):
            self.cmb_client_link.pack_forget()
            self.lbl_extra.config(text="Specializare avocat:")
            self.lbl_extra.pack(anchor=tk.W, pady=(0, 2))
            self.txt_extra.pack(fill=tk.X)
        elif rol == "client":
            self.txt_extra.pack_forget()
            if self._client_map:
                self.lbl_extra.config(text="Asociază cu client existent fără cont (opțional):")
                self.lbl_extra.pack(anchor=tk.W, pady=(0, 2))
                self.cmb_client_link.pack(fill=tk.X)
            else:
                self.lbl_extra.config(text="Notă: Toți clienții existenți au deja cont asociat.")
                self.lbl_extra.pack(anchor=tk.W, pady=(0, 2))
        else:
            self.lbl_extra.pack_forget()
            self.txt_extra.pack_forget()
            self.cmb_client_link.pack_forget()

    def _save(self):
        n = self.txt_nume.get()
        p = self.txt_prenume.get()
        e = self.txt_email.get()
        tel = self.txt_tel.get()
        rol = self.cmb_rol.get()
        pwd = self.txt_parola.get()

        spec = self.txt_extra.get() if rol in ("colaborator", "titular") else "Drept general"
        cid = self._client_map.get(self.cmb_client_link.get()) if rol == "client" else None

        ok, msg = self.on_save(n, p, e, tel, rol, pwd, id_client=cid, specializare=spec)
        if ok:
            messagebox.showinfo("Succes", f"Contul utilizatorului '{n} {p}' a fost creat cu succes!", parent=self)
            self.destroy()
        else:
            messagebox.showerror("Eroare", msg, parent=self)
