import datetime
import unittest
from domaine.fiche import Fiche
from domaine.visiteur import Visiteur
from domaine.type_objet import TypeObjet
from domaine.reparateur import Reparateur
from domaine.enums import Etat

class TestModifierDiagnostic(unittest.TestCase):

    def creer_fiche(self, diagnostique, presence_reparateur = True) -> Fiche:
        visiteur = Visiteur(1, "Derick", "Maxime", None, None, False, datetime.datetime(2025, 10, 16, 14, 30))
        type_objet = TypeObjet("Grilleur", 1.5)
        reparateur = Reparateur("Thiel", "Valentin", "Grilleur") if presence_reparateur else None
        return Fiche(1, "grill", visiteur, type_objet, "cassé", None, datetime.datetime(2025, 10, 16, 14, 31), reparateur, Etat.EN_ATTENTE, None, diagnostique)

    def test_modifier_fiche_vide(self) -> None:
        f_test = self.creer_fiche(None)
        f_test.modifier_diagnostic("nouveau diag")
        self.assertEqual(f_test.diagnostic, "nouveau diag")

    def test_modifier_fiche_remplie(self) -> None:
        f_test = self.creer_fiche("diag existant")
        f_test.modifier_diagnostic("nouveau diag")
        self.assertEqual(f_test.diagnostic, "nouveau diag")
        
    def test_modifier_fiche_avec_texte_strip(self) -> None:
        f_test = self.creer_fiche("diag existant")
        f_test.modifier_diagnostic("   nouveau diag")
        self.assertEqual(f_test.diagnostic, "nouveau diag")

    def test_modifier_fiche_sans_texte_strip(self) -> None:
        f_test = self.creer_fiche("diag existant")
        with self.assertRaises(ValueError):
            f_test.modifier_diagnostic("   ")
        self.assertEqual(f_test.diagnostic, "diag existant")

    def test_type_invalide(self) -> None:
        f_test = self.creer_fiche("diag existant")
        with self.assertRaises(TypeError):
            f_test.modifier_diagnostic(54)
        self.assertEqual(f_test.diagnostic, "diag existant")

    def test_chaine_vide(self) -> None:
        f_test = self.creer_fiche(None)
        with self.assertRaises(ValueError):
            f_test.modifier_diagnostic("")
        self.assertIsNone(f_test.diagnostic)

    def test_non_modification_attributs(self) -> None:
        f_test = self.creer_fiche(None)
        avant = (f_test.id, f_test.nom_objet, f_test.visiteur, f_test.type_objet, f_test.description_panne, f_test.date_arrivee, f_test.reparateur, f_test.etat, f_test.resultat)
        f_test.modifier_diagnostic("autres attributs?")
        apres = (f_test.id, f_test.nom_objet, f_test.visiteur, f_test.type_objet, f_test.description_panne, f_test.date_arrivee, f_test.reparateur, f_test.etat, f_test.resultat)
        self.assertEqual(avant, apres)
        self.assertEqual(f_test.diagnostic, "autres attributs?")

    def test_pas_reparateur(self) -> None:
        f_test = self.creer_fiche(None, False)
        with self.assertRaises(ValueError):
            f_test.modifier_diagnostic("nouveau diag")
        self.assertIsNone(f_test.diagnostic)
