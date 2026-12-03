import datetime
import unittest
from domaine.registre import RegistreFiches
from domaine.visiteur import Visiteur
from domaine.type_objet import TypeObjet
from domaine.enums import Etat, Resultat
from domaine.reparateur import Reparateur
from domaine.fiche import Fiche


def creer_visiteur(nom="Derick", prenom="Maxime") -> Visiteur:
    return Visiteur(1, nom, prenom, None, None, False, datetime.datetime(2025, 10, 16, 14, 30))


def creer_fiche(visiteur=None, date_arrivee=datetime.datetime(2025, 10, 16, 14, 31), resultat=Resultat.A_SUIVRE, reparateur=None) -> Fiche:
    if visiteur is None:
        visiteur = creer_visiteur()
    type_objet = TypeObjet("Grilleur", 1.5)
    return Fiche(1, visiteur, type_objet, "cassé", None, date_arrivee, reparateur, Etat.EN_ATTENTE, resultat, None)


def creer_fiche_avec_reparateur(resultat, date_arrivee=datetime.datetime(2025, 10, 16, 14, 31)) -> Fiche:
    reparateur = Reparateur("Thiel", "Valentin", "Grilleur")
    return creer_fiche(date_arrivee=date_arrivee, resultat=resultat, reparateur=reparateur)


def creer_registre_de_base() -> tuple[RegistreFiches, Fiche]:
    f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
    f2 = creer_fiche(creer_visiteur("Dubruille", "Xavier"), datetime.datetime(2022, 1, 1))
    f3 = creer_fiche(creer_visiteur("Kabasele", "Greg"), datetime.datetime(2024, 6, 1))
    return RegistreFiches([f1, f2, f3]), f1


class TestRappelASuivre(unittest.TestCase):

    def test_liste_vide(self) -> None:
        self.assertEqual(RegistreFiches().rappel_a_suivre(), [])

    def test_liste_sans_a_suivre(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.REPARE)
        f2 = creer_fiche_avec_reparateur(Resultat.NON_REPARABLE)
        registre = RegistreFiches([f1, f2])
        self.assertEqual(registre.rappel_a_suivre(), [])

    def test_une_fiche_a_suivre(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.REPARE)
        f2 = creer_fiche_avec_reparateur(Resultat.NON_REPARABLE)
        f3 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE)
        registre = RegistreFiches([f1, f2, f3])
        self.assertEqual(registre.rappel_a_suivre(), [f3])

    def test_fiche_a_suivre_plusieurs(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE, datetime.datetime(2026, 11, 14, 14, 30))
        f2 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE, datetime.datetime(2026, 11, 14, 14, 35))
        f3 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE, datetime.datetime(2026, 11, 14, 14, 25))
        registre = RegistreFiches([f1, f2, f3])
        self.assertEqual(registre.rappel_a_suivre(), [f3, f1, f2])

    def test_fiche_a_suivre_unique(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE)
        registre = RegistreFiches([f1])
        self.assertEqual(registre.rappel_a_suivre(), [f1])


class TestTrouverFiche(unittest.TestCase):

    def test_file_vide(self) -> None:
        self.assertEqual(RegistreFiches().trouver_fiche("Derick", "Maxime"), [])

    def test_visiteur_trouve(self) -> None:
        registre, f1 = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiche("Derick", "Maxime"), [f1])

    def test_insensible_casse(self) -> None:
        registre, f1 = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiche("Derick", "MAXIME"), [f1])

    def test_insensible_espace(self) -> None:
        registre, f1 = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiche(" Derick", "Maxime"), [f1])

    def test_meme_nom_prenom_different(self) -> None:
        registre, _ = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiche("Derick", "Xavier"), [])

    def test_visiteur_inconnu(self) -> None:
        registre, _ = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiche("Thiel", "Valentin"), [])

    def test_meme_prenom_nom_different(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
        f2 = creer_fiche(creer_visiteur("Dubruille", "Maxime"), datetime.datetime(2022, 1, 1))
        registre = RegistreFiches([f1, f2])
        self.assertEqual(registre.trouver_fiche("Derick", "Maxime"), [f1])

    def test_nom_prenom_inverse(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
        registre = RegistreFiches([f1])
        self.assertEqual(registre.trouver_fiche("Maxime", "Derick"), [])

    def test_nom_vide(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
        registre = RegistreFiches([f1])
        self.assertEqual(registre.trouver_fiche("", "Maxime"), [])

    def test_prenom_vide(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
        registre = RegistreFiches([f1])
        self.assertEqual(registre.trouver_fiche("Derick", ""), [])

    def test_plusieurs_fiches_triees(self) -> None:
        visiteur = creer_visiteur("Derick", "Maxime")
        f1 = creer_fiche(visiteur, datetime.datetime(2026, 11, 14))
        f2 = creer_fiche(visiteur, datetime.datetime(2022, 1, 1))
        f3 = creer_fiche(visiteur, datetime.datetime(2024, 6, 1))
        registre = RegistreFiches([f1, f2, f3])
        self.assertEqual(registre.trouver_fiche("Derick", "Maxime"), [f2, f3, f1])