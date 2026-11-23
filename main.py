import sys
import os

# punem directorul radacina in sys.path ca sa mearga importurile din app fara batai de cap
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import tkinter as tk
from app.views.login_view import LoginView
from app.views.main_view import MainView


# clasa de baza care porneste interfata si schimba ecranele intre login si main
class JuriDeskApp:
    def __init__(self):
        self.root = tk.Tk()
        self.current_view = None
        self.show_login()

    def _clear_root(self):
        # curatam ecranul vechi cand facem trecerea
        for widget in self.root.winfo_children():
            widget.destroy()

    # afisam ecranul de login
    def show_login(self):
        self._clear_root()
        self.current_view = LoginView(self.root, on_login_success=self.show_main)

    # afisam fereastra principala cu datele utilizatorului conectat
    def show_main(self, session):
        self._clear_root()
        self.current_view = MainView(self.root, on_logout=self.show_login)

    def run(self):
        self.root.mainloop()


def main():
    # daca scriptul e rulat din greseala cu python global fara pachete,
    # il repornim automat folosind mediul virtual .venv
    venv_python = os.path.abspath(os.path.join(os.path.dirname(__file__), ".venv", "Scripts", "python.exe"))
    if os.path.exists(venv_python) and sys.executable.lower() != venv_python.lower():
        try:
            import pandas
            import sklearn
            import bcrypt
            import pymysql
        except ImportError:
            import subprocess
            exit_code = subprocess.call([venv_python, os.path.abspath(__file__)] + sys.argv[1:])
            sys.exit(exit_code)

    app = JuriDeskApp()
    app.run()


if __name__ == "__main__":
    main()
