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
    return Fiche(1, "grill", visiteur, type_objet, "cassé", None, date_arrivee, reparateur, Etat.EN_ATTENTE, resultat, None)


def creer_fiche_avec_reparateur(resultat, date_arrivee=datetime.datetime(2025, 10, 16, 14, 31)) -> Fiche:
    reparateur = Reparateur("Thiel", "Valentin", "Grilleur")
    return creer_fiche(date_arrivee=date_arrivee, resultat=resultat, reparateur=reparateur)


def creer_registre_de_base() -> tuple[RegistreFiches, Fiche]:
    f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
    f2 = creer_fiche(creer_visiteur("Dubruille", "Xavier"), datetime.datetime(2022, 1, 1))
    f3 = creer_fiche(creer_visiteur("Kabasele", "Greg"), datetime.datetime(2024, 6, 1))
    return RegistreFiches([f1, f2, f3]), f1

class TestFichesASuivre(unittest.TestCase):

    def test_liste_vide(self) -> None:
        self.assertEqual(RegistreFiches().fiches_a_suivre(), [])

    def test_liste_sans_a_suivre(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.REPARE)
        f2 = creer_fiche_avec_reparateur(Resultat.NON_REPARABLE)
        registre = RegistreFiches([f1, f2])
        self.assertEqual(registre.fiches_a_suivre(), [])

    def test_une_fiche_a_suivre(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.REPARE)
        f2 = creer_fiche_avec_reparateur(Resultat.NON_REPARABLE)
        f3 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE)
        registre = RegistreFiches([f1, f2, f3])
        self.assertEqual(registre.fiches_a_suivre(), [f3])

    def test_fiche_a_suivre_plusieurs(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE, datetime.datetime(2026, 11, 14, 14, 30))
        f2 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE, datetime.datetime(2026, 11, 14, 14, 35))
        f3 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE, datetime.datetime(2022, 11, 14, 14, 25))
        registre = RegistreFiches([f1, f2, f3])
        self.assertEqual(registre.fiches_a_suivre(), [f3, f1, f2])

    def test_fiche_a_suivre_unique(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE)
        registre = RegistreFiches([f1])
        self.assertEqual(registre.fiches_a_suivre(), [f1])

    def test_file_attente_inchangee(self) -> None:
        f1 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE)
        f2 = creer_fiche_avec_reparateur(Resultat.A_SUIVRE)
        registre = RegistreFiches([f1, f2])
        avant = registre.fiches_par_ordre_arrivee()
        fiches = registre.fiches_a_suivre()
        apres = registre.fiches_par_ordre_arrivee()
        self.assertEqual(avant, apres)
        self.assertEqual(fiches, [f1, f2])

class TestTrouverFiches(unittest.TestCase):

    def test_file_vide(self) -> None:
        self.assertEqual(RegistreFiches().trouver_fiches("Derick", "Maxime"), [])

    def test_visiteur_trouve(self) -> None:
        registre, f1 = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiches("Derick", "Maxime"), [f1])

    def test_insensible_casse(self) -> None:
        registre, f1 = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiches("derick", "MAXIME"), [f1])

    def test_insensible_espace(self) -> None:
        registre, f1 = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiches("   Derick", "Maxime   "), [f1])

    def test_meme_nom_prenom_different(self) -> None:
        registre, _ = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiches("Derick", "Xavier"), [])

    def test_visiteur_inconnu(self) -> None:
        registre, _ = creer_registre_de_base()
        self.assertEqual(registre.trouver_fiches("Thiel", "Valentin"), [])

    def test_meme_prenom_nom_different(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
        f2 = creer_fiche(creer_visiteur("Dubruille", "Maxime"), datetime.datetime(2022, 1, 1))
        registre = RegistreFiches([f1, f2])
        self.assertEqual(registre.trouver_fiches("Derick", "Maxime"), [f1])

    def test_nom_prenom_inverse(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
        registre = RegistreFiches([f1])
        self.assertEqual(registre.trouver_fiches("Maxime", "Derick"), [])

    def test_nom_vide(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
        registre = RegistreFiches([f1])
        self.assertEqual(registre.trouver_fiches("", "Maxime"), [])

    def test_prenom_vide(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"), datetime.datetime(2026, 11, 14))
        registre = RegistreFiches([f1])
        self.assertEqual(registre.trouver_fiches("Derick", ""), [])

    def test_plusieurs_fiches_triees(self) -> None:
        visiteur = creer_visiteur("Derick", "Maxime")
        f1 = creer_fiche(visiteur, datetime.datetime(2026, 11, 14))
        f2 = creer_fiche(visiteur, datetime.datetime(2022, 1, 1))
        f3 = creer_fiche(visiteur, datetime.datetime(2024, 6, 1))
        registre = RegistreFiches([f1, f2, f3])
        self.assertEqual(registre.trouver_fiches("Derick", "Maxime"), [f2, f3, f1])

    def test_type_invalide(self) -> None:
        registre, f1 = creer_registre_de_base()
        avant = registre.historique
        with self.assertRaises(TypeError):
            registre.trouver_fiches(123, "Maxime")
        self.assertEqual(registre.historique, avant)

class TestTrouverParId(unittest.TestCase):

    def creer_registre(self) -> tuple[RegistreFiches, Fiche, Fiche, Fiche]:
        visiteur = creer_visiteur()
        type_objet = TypeObjet("Grilleur", 1.5)
        date = datetime.datetime(2026, 11, 14, 14, 30)
        f20 = Fiche(20, "Grille-pain", visiteur, type_objet, "cassé", None, date)
        f30 = Fiche(30, "Grille-pain", visiteur, type_objet, "cassé", None, date)
        f40 = Fiche(40, "Grille-pain", visiteur, type_objet, "cassé", None, date)
        return RegistreFiches([f20, f30, f40]), f20, f30, f40

    def testRegistreVide(self) -> None:
        self.assertIsNone(RegistreFiches().trouver_par_id(20))

    def testIdTrouve(self) -> None:
        registre, _, f30, _ = self.creer_registre()
        self.assertEqual(registre.trouver_par_id(30), f30)

    def testPremiereFiche(self) -> None:
        registre, f20, _, _ = self.creer_registre()
        self.assertEqual(registre.trouver_par_id(20), f20)

    def testIdInexistant(self) -> None:
        registre, _, _, _ = self.creer_registre()
        self.assertIsNone(registre.trouver_par_id(99))

    def testIdTexte(self) -> None:
        registre, _, _, _ = self.creer_registre()
        self.assertIsNone(registre.trouver_par_id("30"))

    def testRegistreNonModifie(self) -> None:
        registre, f20, f30, f40 = self.creer_registre()
        registre.trouver_par_id(30)
        self.assertEqual(registre.fiches_par_ordre_arrivee(), [f20, f30, f40])


class TestTrouverVisiteur(unittest.TestCase):

    def creer_registre(self) -> tuple[RegistreFiches, Visiteur, Visiteur]:
        derick = creer_visiteur("Derick", "Maxime")
        dubruille = creer_visiteur("Dubruille", "Xavier")
        f1 = creer_fiche(derick)
        f2 = creer_fiche(dubruille)
        return RegistreFiches([f1, f2]), derick, dubruille

    def testRegistreVide(self) -> None:
        self.assertIsNone(RegistreFiches().trouver_visiteur("Derick", "Maxime"))

    def testVisiteurTrouve(self) -> None:
        registre, derick, _ = self.creer_registre()
        self.assertEqual(registre.trouver_visiteur("Derick", "Maxime"), derick)

    def testMinuscules(self) -> None:
        registre, derick, _ = self.creer_registre()
        self.assertEqual(registre.trouver_visiteur("derick", "MAXIME"), derick)

    def testDeuxiemeVisiteur(self) -> None:
        registre, _, dubruille = self.creer_registre()
        self.assertEqual(registre.trouver_visiteur("Dubruille", "Xavier"), dubruille)

    def testPrenomDifferent(self) -> None:
        registre, _, _ = self.creer_registre()
        self.assertIsNone(registre.trouver_visiteur("Derick", "Xavier"))

    def testVisiteurInconnu(self) -> None:
        registre, _, _ = self.creer_registre()
        self.assertIsNone(registre.trouver_visiteur("Thiel", "Valentin"))

    def testEspacesNonIgnores(self) -> None:
        registre, _, _ = self.creer_registre()
        self.assertIsNone(registre.trouver_visiteur(" Derick", "Maxime"))
    
    def testDeuxFichesMemeVisiteur(self) -> None:
        derick = creer_visiteur("Derick", "Maxime")
        f1 = creer_fiche(derick)
        f2 = creer_fiche(derick)
        registre = RegistreFiches([f1, f2])
        self.assertEqual(registre.trouver_visiteur("Derick", "Maxime"), derick)

    def testFileNonModifiee(self) -> None:
        f1 = creer_fiche(creer_visiteur("Derick", "Maxime"))
        f2 = creer_fiche(creer_visiteur("Dubruille", "Xavier"))
        registre = RegistreFiches([f1, f2])
        registre.trouver_visiteur("Derick", "Maxime")
        self.assertEqual(registre.fiches_par_ordre_arrivee(), [f1, f2])


class TestRetireFileAttente(unittest.TestCase):

    def creer_registre(self) -> tuple[RegistreFiches, Fiche, Fiche, Fiche]:
        visiteur = creer_visiteur()
        type_objet = TypeObjet("Grilleur", 1.5)
        date = datetime.datetime(2026, 11, 14, 14, 30)
        f20 = Fiche(20, "Grille-pain", visiteur, type_objet, "cassé", None, date)
        f30 = Fiche(30, "Grille-pain", visiteur, type_objet, "cassé", None, date)
        f40 = Fiche(40, "Grille-pain", visiteur, type_objet, "cassé", None, date)
        return RegistreFiches([f20, f30, f40]), f20, f30, f40

    def testFicheRetiree(self) -> None:
        registre, f20, f30, f40 = self.creer_registre()
        registre.retire_file_attente(f30)
        self.assertEqual(registre.fiches_par_ordre_arrivee(), [f20, f40])

    def testRetirePremiere(self) -> None:
        registre, f20, f30, f40 = self.creer_registre()
        registre.retire_file_attente(f20)
        self.assertEqual(registre.fiches_par_ordre_arrivee(), [f30, f40])

    def testDerniereFicheRetiree(self) -> None:
        registre, f20, _, _ = self.creer_registre()
        registre = RegistreFiches([f20])
        registre.retire_file_attente(f20)
        self.assertEqual(registre.fiches_par_ordre_arrivee(), [])

    def testFicheAbsente(self) -> None:
        registre, f20, f30, f40 = self.creer_registre()
        absente = Fiche(99, "Grille-pain", creer_visiteur(), TypeObjet("Grilleur", 1.5), "cassé")
        with self.assertRaises(ValueError):
            registre.retire_file_attente(absente)
        self.assertEqual(registre.fiches_par_ordre_arrivee(), [f20, f30, f40])

    def testRegistreVide(self) -> None:
        registre, f20, _, _ = self.creer_registre()
        with self.assertRaises(ValueError):
            RegistreFiches().retire_file_attente(f20)

    def testMemeIdAutreObjet(self) -> None:
        registre, f20, _, f40 = self.creer_registre()
        copie = Fiche(30, "Grille-pain", creer_visiteur(), TypeObjet("Grilleur", 1.5), "autre panne")
        registre.retire_file_attente(copie)
        self.assertEqual(registre.fiches_par_ordre_arrivee(), [f20, f40])

class TestSuppressionInfosPersonnelles(unittest.TestCase):

    AUJOURDHUI = datetime.datetime(2026, 12, 3, 12, 0)

    def ficheVenueIlYa(self, jours: int, idVisiteur: int = 1, accord: bool = True) -> Fiche:
        visiteur = Visiteur(idVisiteur, "Derick", "Maxime", "0470000000", "m@d.be", accord)
        return Fiche(idVisiteur, "objet", visiteur, TypeObjet("Lampe", 0.8), "Ne s'allume plus", date_arrivee=self.AUJOURDHUI - datetime.timedelta(days=jours))

    def testListeVide(self):
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([], self.AUJOURDHUI), [])

    def testVisiteRecenteGardee(self):
        fiche = self.ficheVenueIlYa(30)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], self.AUJOURDHUI), [])

    def testVisiteAncienneEffacee(self):
        fiche = self.ficheVenueIlYa(400)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], self.AUJOURDHUI), [fiche])

    def testEmailEfface(self):
        fiche = self.ficheVenueIlYa(400)
        RegistreFiches.suppression_infos_personnelles([fiche], self.AUJOURDHUI)
        self.assertIsNone(fiche.visiteur.email)

    def testJusteSousUnAn(self):
        fiche = self.ficheVenueIlYa(364)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], self.AUJOURDHUI), [])

    def testPileUnAn(self):
        fiche = self.ficheVenueIlYa(365)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], self.AUJOURDHUI), [fiche])

    def testSansAccordIgnore(self):
        fiche = self.ficheVenueIlYa(400, accord=False)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], self.AUJOURDHUI), [])

    def testVisiteRecenteProtegeAncienne(self):
        #meme visiteur : sa derniere visite compte, pas la plus vieille
        ancienne = self.ficheVenueIlYa(500)
        recente = self.ficheVenueIlYa(10)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([ancienne, recente], self.AUJOURDHUI), [])

    def testDeuxVisiteursSepares(self):
        aEffacer = self.ficheVenueIlYa(400, idVisiteur=1)
        aGarder = self.ficheVenueIlYa(10, idVisiteur=2)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([aEffacer, aGarder], self.AUJOURDHUI), [aEffacer])
