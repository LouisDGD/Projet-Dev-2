import unittest
from datetime import datetime, timedelta

from domaine.fiche import Fiche
from domaine.registre import RegistreFiches
from domaine.visiteur import Visiteur
from domaine.type_objet import TypeObjet
from domaine.enums import Etat, Resultat
from domaine.reparateur import Reparateur

#date fixe : le test ne depend jamais de l'heure reelle
AUJOURDHUI = datetime(2026, 12, 3, 12, 0)

def nouvelleFiche(resultat: Resultat | None = None) -> Fiche:
    return Fiche(1, "objet", Visiteur(1, "Derick", "Maxime"), TypeObjet("Grille-pain", 1.5),
                 "Ne chauffe plus", resultat=resultat, reparateur=Reparateur("Degand", "Louis", "Expert en rien"), diagnostic="Texte de diagnostic sans interet")

def ficheVenueIlYa(jours: int, idVisiteur: int = 1, accord: bool = True) -> Fiche:
    visiteur = Visiteur(idVisiteur, "Derick", "Maxime", "0470000000", "m@d.be", accord)
    return Fiche(idVisiteur, "objet", visiteur, TypeObjet("Lampe", 0.8), "Ne s'allume plus",
                 date_arrivee=AUJOURDHUI - timedelta(days=jours))


class TestModifierResultat(unittest.TestCase):

    def testPremierResultat(self):
        fiche = nouvelleFiche()
        fiche.modifier_resultat(Resultat.REPARE)
        self.assertEqual(fiche.resultat, Resultat.REPARE)

    def testEtatPasseATermine(self):
        fiche = nouvelleFiche()
        fiche.modifier_resultat(Resultat.NON_REPARABLE)
        self.assertEqual(fiche.etat, Etat.TERMINE)

    def testASuivreVersRepare(self):
        fiche = nouvelleFiche(Resultat.A_SUIVRE)
        fiche.modifier_resultat(Resultat.REPARE)
        self.assertEqual(fiche.resultat, Resultat.REPARE)

    def testDejaRepareRefuse(self):
        fiche = nouvelleFiche(Resultat.REPARE)
        with self.assertRaises(ValueError):
            fiche.modifier_resultat(Resultat.NON_REPARABLE)

    def testMemeResultatRefuse(self):
        fiche = nouvelleFiche(Resultat.A_SUIVRE)
        with self.assertRaises(ValueError):
            fiche.modifier_resultat(Resultat.A_SUIVRE)

    def testTexteRefuse(self):
        fiche = nouvelleFiche()
        with self.assertRaises(TypeError):
            fiche.modifier_resultat("réparé")

    def testNoneRefuse(self):
        fiche = nouvelleFiche()
        with self.assertRaises(TypeError):
            fiche.modifier_resultat(None)


class TestSuppressionInfosPersonnelles(unittest.TestCase):

    def testListeVide(self):
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([], AUJOURDHUI), [])

    def testVisiteRecenteGardee(self):
        fiche = ficheVenueIlYa(30)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], AUJOURDHUI), [])

    def testVisiteAncienneEffacee(self):
        fiche = ficheVenueIlYa(400)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], AUJOURDHUI), [fiche])

    def testEmailEfface(self):
        fiche = ficheVenueIlYa(400)
        RegistreFiches.suppression_infos_personnelles([fiche], AUJOURDHUI)
        self.assertIsNone(fiche.visiteur.email)

    def testJusteSousUnAn(self):
        fiche = ficheVenueIlYa(364)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], AUJOURDHUI), [])

    def testPileUnAn(self):
        fiche = ficheVenueIlYa(365)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], AUJOURDHUI), [fiche])

    def testSansAccordIgnore(self):
        fiche = ficheVenueIlYa(400, accord=False)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([fiche], AUJOURDHUI), [])

    def testVisiteRecenteProtegeAncienne(self):
        #meme visiteur : sa derniere visite compte, pas la plus vieille
        ancienne = ficheVenueIlYa(500)
        recente = ficheVenueIlYa(10)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([ancienne, recente], AUJOURDHUI), [])

    def testDeuxVisiteursSepares(self):
        aEffacer = ficheVenueIlYa(400, idVisiteur=1)
        aGarder = ficheVenueIlYa(10, idVisiteur=2)
        self.assertEqual(RegistreFiches.suppression_infos_personnelles([aEffacer, aGarder], AUJOURDHUI), [aEffacer])

class TestPrendreEnCharge(unittest.TestCase):

    def testReparateurEnregistre(self):
        reparateur = Reparateur("degand", "Louis", "IA")
        fiche = nouvelleFiche()
        fiche.prendre_en_charge(reparateur)
        self.assertEqual(fiche.reparateur, reparateur)

    def testEtatEnCours(self):
        reparateur = Reparateur("degand", "Louis", "IA")
        fiche = nouvelleFiche()
        fiche.prendre_en_charge(reparateur)
        self.assertEqual(fiche.etat, Etat.EN_COURS)
    
    def testDejaPrisEnChargeRefuse(self):
        premier = Reparateur("degand", "Louis", "IA")
        deuxieme = Reparateur("martin", "Loic", "velo")
        fiche = nouvelleFiche()
        fiche.prendre_en_charge(premier)
        with self.assertRaises(ValueError):
            fiche.prendre_en_charge(deuxieme)

if __name__ == "__main__":
    unittest.main()