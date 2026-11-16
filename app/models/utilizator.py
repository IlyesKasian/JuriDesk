from app.core.database import execute_query, execute_update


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

    # adauga un utilizator nou
    @staticmethod
    def adauga(nume, prenume, email, telefon=None, rol="client", parola_hash=""):
        sql = """
            INSERT INTO UTILIZATOR (nume, prenume, email, telefon, rol, parola_hash, activ)
            VALUES (%s, %s, %s, %s, %s, %s, TRUE)
        """
        id_nou = execute_update(sql, (nume, prenume, email, telefon, rol, parola_hash))
        return Utilizator.get_by_id(id_nou)

    # dezactiveaza un cont de utilizator
    @staticmethod
    def dezactiveaza(user_id):
        sql = "UPDATE UTILIZATOR SET activ = FALSE WHERE id_utilizator = %s"
        execute_update(sql, (user_id,))
        return Utilizator.get_by_id(user_id)

    def __repr__(self):
        return f"<Utilizator {self.nume} {self.prenume} ({self.rol})>"
