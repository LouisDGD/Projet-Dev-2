import datetime
import unittest
from domaine.fiche import Fiche
from domaine.visiteur import Visiteur
from domaine.type_objet import TypeObjet
from domaine.reparateur import Reparateur
from domaine.enums import Enum, Etat
#TODO : Gigi a corriger
class TestModifierDiagnostic(unittest.TestCase):

    def creer_fiche(self, diagnostique=None) -> Fiche:
        visiteur = Visiteur(1, "Derick", "Maxime", None, None, False, datetime.datetime(2025, 10, 16, 14, 30))
        type_objet = TypeObjet("Grilleur", 1.5)
        reparateur = Reparateur("Thiel", "Valentin", "Grilleur")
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
        f_test.modifier_diagnostic(" nouveau diag")
        self.assertEqual(f_test.diagnostic, "nouveau diag")

    def test_modifier_fiche_sans_texte_strip(self) -> None:
        f_test = self.creer_fiche("diag existant")
        with self.assertRaises(ValueError):
            f_test.modifier_diagnostic(" ")

    def test_type_invalide(self) -> None:
        f_test = self.creer_fiche("diag existant")
        with self.assertRaises(TypeError):
            f_test.modifier_diagnostic(54)

    def test_chaine_vide(self) -> None:
        f_test = self.creer_fiche(None)
        with self.assertRaises(ValueError):
            f_test.modifier_diagnostic("")

    def test_non_modification_attributs(self) -> None:
        f_test = self.creer_fiche(None)
        fiche_final = self.creer_fiche("autres attributs?")
        f_test.modifier_diagnostic("autres attributs?")
        self.assertEqual(str(f_test), str(fiche_final))
