from app.core.database import execute_query, execute_update

try:
    import bcrypt
except ImportError:
    bcrypt = None


# facem hash la parola cu bcrypt ca sa fie securizata
def hash_parola(parola_clara: str) -> str:
    if not parola_clara:
        return ""
    if bcrypt is not None:
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(parola_clara.encode("utf-8"), salt).decode("utf-8")
    return parola_clara


# verificam daca parola data la login se potriveste cu hash-ul din baza de date
def verifica_parola(parola_clara: str, parola_hash: str) -> bool:
    if not parola_clara or not parola_hash:
        return False
    if bcrypt is not None and (parola_hash.startswith("$2a$") or parola_hash.startswith("$2b$")):
        try:
            return bcrypt.checkpw(parola_clara.encode("utf-8"), parola_hash.encode("utf-8"))
        except Exception:
            return False
    # fallback daca avem inca parole text simplu din scriptul initial de seed
    return parola_clara == parola_hash


# clasa pentru utilizatori
class Utilizator:
    def __init__(self, id_utilizator=None, nume="", prenume="", email="", telefon=None, rol="client", parola_hash="", activ=True):
        self.id_utilizator = id_utilizator
        self.nume = nume
        self.prenume = prenume
        self.email = email
        self.telefon = telefon
        self.rol = rol  # titular, colaborator, secretar, client
        self.parola_hash = parola_hash
        self.activ = bool(activ)

    # ia toti utilizatorii
    @staticmethod
    def get_all():
        sql = "SELECT * FROM UTILIZATOR ORDER BY nume, prenume"
        randuri = execute_query(sql)
        return [Utilizator(**r) for r in randuri]

    # cauta utilizator dupa id
    @staticmethod
    def get_by_id(user_id):
        sql = "SELECT * FROM UTILIZATOR WHERE id_utilizator = %s"
        randuri = execute_query(sql, (user_id,))
        return Utilizator(**randuri[0]) if randuri else None

    # cauta utilizator activ dupa email pentru login
    @staticmethod
    def get_by_email(email):
        sql = "SELECT * FROM UTILIZATOR WHERE email = %s AND activ = TRUE"
        randuri = execute_query(sql, (email,))
        return Utilizator(**randuri[0]) if randuri else None

    # verificam contul: daca exista, daca e activ si daca se potriveste parola
    @staticmethod
    def autentifica(email, parola_clara):
        user = Utilizator.get_by_email(email)
        if not user:
            return None
        if not user.activ:
            return None
        if verifica_parola(parola_clara, user.parola_hash):
            return user
        return None

    # adauga un utilizator nou cu parola hash-uita automat
    @staticmethod
    def adauga(nume, prenume, email, telefon=None, rol="client", parola=""):
        # Daca parola nu este deja un hash bcrypt, o hashuim
        if parola and not (parola.startswith("$2a$") or parola.startswith("$2b$")):
            parola_stocata = hash_parola(parola)
        else:
            parola_stocata = parola

        sql = """
            INSERT INTO UTILIZATOR (nume, prenume, email, telefon, rol, parola_hash, activ)
            VALUES (%s, %s, %s, %s, %s, %s, TRUE)
        """
        id_nou = execute_update(sql, (nume, prenume, email, telefon, rol, parola_stocata))
        return Utilizator.get_by_id(id_nou)

    # activeaza un cont de utilizator
    @staticmethod
    def activeaza(user_id):
        sql = "UPDATE UTILIZATOR SET activ = TRUE WHERE id_utilizator = %s"
        execute_update(sql, (user_id,))
        return Utilizator.get_by_id(user_id)

    # dezactiveaza un cont de utilizator
    @staticmethod
    def dezactiveaza(user_id):
        sql = "UPDATE UTILIZATOR SET activ = FALSE WHERE id_utilizator = %s"
        execute_update(sql, (user_id,))
        return Utilizator.get_by_id(user_id)

    def __repr__(self):
        return f"<Utilizator {self.nume} {self.prenume} ({self.rol})>"
