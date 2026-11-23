import tkinter as tk
from tkinter import ttk, messagebox
from app.controllers.auth_controller import AuthController


# fereastra simpla de login - vorbeste doar cu AuthController, nu are cod SQL aici
class LoginView:
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.root.title("JuriDesk - Autentificare")
        self.root.geometry("520x500")
        self.root.resizable(False, False)

        # setam tema clam pentru un aspect curat
        self.style = ttk.Style(self.root)
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")

        self._configure_styles()
        self._center_window()
        self._build_ui()

    def _center_window(self):
        self.root.update_idletasks()
        w = 520
        h = 500
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _configure_styles(self):
        self.style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground="#1a365d")
        self.style.configure("SubHeader.TLabel", font=("Segoe UI", 10), foreground="#4a5568")
        self.style.configure("Bold.TLabel", font=("Segoe UI", 10, "bold"))
        self.style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=6)
        self.style.configure("Demo.TButton", font=("Segoe UI", 9), padding=3)

    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=25)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header branding
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        lbl_title = ttk.Label(header_frame, text="⚖ JuriDesk", style="Header.TLabel")
        lbl_title.pack(anchor=tk.CENTER)

        lbl_sub = ttk.Label(header_frame, text="Cabinet de Avocatură — Arhitectură MVC", style="SubHeader.TLabel")
        lbl_sub.pack(anchor=tk.CENTER, pady=(2, 0))

        # Form fields
        form_frame = ttk.LabelFrame(main_frame, text=" Conectare Securizată ", padding=15)
        form_frame.pack(fill=tk.X, pady=(0, 15))

        lbl_email = ttk.Label(form_frame, text="Adresă Email:", style="Bold.TLabel")
        lbl_email.pack(anchor=tk.W, pady=(0, 2))
        self.entry_email = ttk.Entry(form_frame, font=("Segoe UI", 10))
        self.entry_email.pack(fill=tk.X, pady=(0, 10))

        lbl_pass = ttk.Label(form_frame, text="Parolă:", style="Bold.TLabel")
        lbl_pass.pack(anchor=tk.W, pady=(0, 2))
        self.entry_pass = ttk.Entry(form_frame, show="•", font=("Segoe UI", 10))
        self.entry_pass.pack(fill=tk.X, pady=(0, 15))

        self.entry_email.bind("<Return>", lambda e: self.do_login())
        self.entry_pass.bind("<Return>", lambda e: self.do_login())

        btn_login = ttk.Button(form_frame, text="Autentificare", style="Action.TButton", command=self.do_login)
        btn_login.pack(fill=tk.X)

        # butoane rapide ca sa nu mai tastezi de fiecare data la testare / prezentare
        demo_frame = ttk.LabelFrame(main_frame, text=" Conturi Demo Rapide (pe roluri) ", padding=10)
        demo_frame.pack(fill=tk.X, pady=(5, 0))

        demo_grid = ttk.Frame(demo_frame)
        demo_grid.pack(fill=tk.X)
        demo_grid.columnconfigure(0, weight=1)
        demo_grid.columnconfigure(1, weight=1)

        ttk.Button(
            demo_grid,
            text="👤 Titular (Ioan Pop)",
            style="Demo.TButton",
            command=lambda: self._set_demo("avocat.pop@juridesk.ro", "parola_hash_123")
        ).grid(row=0, column=0, padx=4, pady=3, sticky="ew")

        ttk.Button(
            demo_grid,
            text="👤 Colaborator (Elena Mureșan)",
            style="Demo.TButton",
            command=lambda: self._set_demo("elena.muresan@juridesk.ro", "parola_hash_123")
        ).grid(row=0, column=1, padx=4, pady=3, sticky="ew")

        ttk.Button(
            demo_grid,
            text="👤 Secretar (Andreea Radu)",
            style="Demo.TButton",
            command=lambda: self._set_demo("secretariat@juridesk.ro", "parola_hash_123")
        ).grid(row=1, column=0, padx=4, pady=3, sticky="ew")

        ttk.Button(
            demo_grid,
            text="👤 Client (Vasile Popescu)",
            style="Demo.TButton",
            command=lambda: self._set_demo("vasile.popescu@gmail.com", "parola_hash_123")
        ).grid(row=1, column=1, padx=4, pady=3, sticky="ew")

        self.entry_email.focus_set()

    def _set_demo(self, email, parola):
        self.entry_email.delete(0, tk.END)
        self.entry_email.insert(0, email)
        self.entry_pass.delete(0, tk.END)
        self.entry_pass.insert(0, parola)
        self.do_login()

    def do_login(self):
        email = self.entry_email.get()
        parola = self.entry_pass.get()

        # lasam controllerul sa se ocupe de verificare
        success, result = AuthController.autentifica(email, parola)
        if not success:
            messagebox.showerror("Eroare Autentificare", result)
            return

        # daca autentificarea a reusit, mergem in fereastra principala
        session = AuthController.get_session()
        self.on_login_success(session)
