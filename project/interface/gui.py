import tkinter as tk
import tkinter.font as font
from tkinter import ttk, messagebox, simpledialog

from domaine.enums import Resultat
from domaine.visiteur import Visiteur


POLICE = "Roboto"
TAILLE_POLICE = 16
TITRE = "Repair Café Manager - La Clé à Molette"
TAILLE_ECRAN = "1366x768"
NOMS_COLONNES = ("id", "heure", "visiteur", "objet", "statut", "reparateur")
TITRES_COLONNES = ("N°", "Heure", "Visiteur", "Objet", "Statut", "Réparateur")

class Application:
    def __init__(self, registre, types_objet, reparateurs) -> None:
        super().__init__()
        self.registre = registre
        self.types_objet = types_objet
        self.reparateurs = reparateurs
        self.app = tk.Tk()
        default_font = font.nametofont("TkDefaultFont")
        default_font.configure(family=POLICE, size=TAILLE_POLICE)
        self.app.title(TITRE)
        self.app.geometry(TAILLE_ECRAN)

        self.tableau = ttk.Treeview(self.app, columns=NOMS_COLONNES, show="headings")
        for colonne, titre in zip(NOMS_COLONNES, TITRES_COLONNES):
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=130, anchor="center")
        self.tableau.pack(fill="both", expand=True, padx=20, pady=15)

        zone_boutons = ttk.Frame(self.app)
        zone_boutons.pack(pady=(0, 10))
        for texte, action in (("Nouvel objet", self.enregistrer_objet), ("Prendre en charge", self.prendre_en_charge), ("Compléter la fiche", self.completer_fiche), 
                              ("Historique", self.afficher_historique_toutes_les_fiches), ("Rechercher une fiche", self.rechercher_fiche_visiteur), ("Restaurer une sauvegarde", self.restaurer_une_sauvegarde)):
            ttk.Button(zone_boutons, text=texte, command=action).pack(side="left", padx=8)
        self.app.mainloop()
        

    def rafraichir_tab(self):
        pass

    def enregistrer_objet(self) -> None:
        pass

    def prendre_en_charge(self) -> None:
        pass

    def completer_fiche(self) -> None:
        pass

    def afficher_historique_toutes_les_fiches(self) -> None:
        pass

    def rechercher_fiche_visiteur(self) -> None:
        pass

    def restaurer_une_sauvegarde(self) -> None:
        pass

if __name__ == "__main__":
    from domaine.enums import Resultat
    from domaine.registre import RegistreFiches
    from domaine.reparateur import Reparateur
    from domaine.type_objet import TypeObjet
    from domaine.visiteur import Visiteur
    from domaine.fiche import Fiche
    def preparer() -> tuple[RegistreFiches, list[TypeObjet], list[Reparateur]]:
        reparateurs = [
            Reparateur("THIEL", "Valentin", "Grille-pain"),
            Reparateur("DEGAND", "Louis", "Écran d'ordinateur"),
            Reparateur("MARTIN", "Loïc", "Ninja Creamy"),
        ]
        types_objet = [
            TypeObjet("Grille-pain", 1.5),
            TypeObjet("Écran d'ordinateur", 0.5),
            TypeObjet("Ninja Creamy", 4.0),
        ]
        visiteurs = [
            Visiteur(1, "Derick", "Maxime"),
            Visiteur(2, "Dubruille", "Xavier"),
            Visiteur(3, "Kabasele", "Greg"),
        ]

        registre = RegistreFiches()
        registre.ajout_file_attente(Fiche(1, visiteurs[0], types_objet[0], "cassé"))
        registre.ajout_file_attente(Fiche(2, visiteurs[1], types_objet[1], "Écran noir au démarrage"))
        registre.ajout_file_attente(Fiche(3, visiteurs[2], types_objet[2], "Le moteur ne tourne plus", "Ninja"))
        fiches = registre.fiches_par_ordre_arrivee()
        fiches[1].prendre_en_charge(reparateurs[1])
        fiches[2].prendre_en_charge(reparateurs[2])
        fiches[2].modifier_diagnostic("Courroie remplacée")
        fiches[2].modifier_resultat(Resultat.REPARE)
        return registre, types_objet, reparateurs

    registre, types_objet, reparateurs = preparer()
    Application(registre, types_objet, reparateurs)