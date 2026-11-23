from app.models.utilizator import Utilizator
from app.models.avocat import Avocat
from app.models.client import Client


# controllerul care tine minte cine e logat si se ocupa de login / logout
class AuthController:
    _current_user = None
    _session_info = {}

    @classmethod
    def autentifica(cls, email: str, parola: str):
        # validam rapid campurile inainte sa intrebam baza de date
        if not email or not email.strip():
            return False, "Vă rugăm să introduceți adresa de email."
        if not parola:
            return False, "Vă rugăm să introduceți parola."

        try:
            user = Utilizator.autentifica(email.strip(), parola)
            if not user:
                return False, "Email sau parolă incorectă, ori contul este inactiv."

            cls._current_user = user
            cls._session_info = {
                "user": user,
                "id_utilizator": user.id_utilizator,
                "nume_complet": f"{user.nume} {user.prenume}",
                "email": user.email,
                "rol": user.rol,
                "id_avocat": None,
                "id_client": None
            }

            # daca utilizatorul e avocat, ii luam si id-ul din tabela AVOCAT
            if user.rol in ("titular", "colaborator"):
                avocat = Avocat.get_by_utilizator(user.id_utilizator)
                if avocat:
                    cls._session_info["id_avocat"] = avocat.id_avocat

            # daca e client, legam id-ul corespunzator din tabela CLIENT
            if user.rol == "client":
                client = Client.get_by_utilizator(user.id_utilizator)
                if client:
                    cls._session_info["id_client"] = client.id_client

            return True, user
        except Exception as e:
            return False, f"Eroare de conexiune la baza de date: {e}"

    # stergem sesiunea cand se da logout
    @classmethod
    def logout(cls):
        cls._current_user = None
        cls._session_info = {}

    # returneaza utilizatorul curent
    @classmethod
    def get_current_user(cls):
        return cls._current_user

    # returneaza dictionarul de sesiune
    @classmethod
    def get_session(cls):
        return cls._session_info
