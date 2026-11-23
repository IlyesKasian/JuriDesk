# exportul centralizat al tuturor celor 16 modele JuriDesk
from app.models.utilizator import Utilizator, hash_parola, verifica_parola
from app.models.avocat import Avocat
from app.models.client import Client
from app.models.contact_client import ContactClient
from app.models.instanta import Instanta
from app.models.dosar import Dosar
from app.models.dosar_avocat import DosarAvocat
from app.models.termen import Termen
from app.models.termen_avocat import TermenAvocat
from app.models.intalnire import Intalnire
from app.models.intalnire_avocat import IntalnireAvocat
from app.models.document import Document
from app.models.factura import Factura
from app.models.plata import Plata
from app.models.metrici_model import MetriciModel
from app.models.predictie_plata import PredictiePlata
