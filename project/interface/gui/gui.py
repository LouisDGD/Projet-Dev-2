import tkinter as tk
import tkinter.font as font
from tkinter import ttk, messagebox, simpledialog
from domaine.enums import Resultat
from domaine.visiteur import Visiteur
from interface.gui.formulaire_objet import FormulaireObjet
from interface.gui.completer_fiche import FormulaireCompleterFiche
from domaine.registre import RegistreFiches
from domaine.type_objet import TypeObjet
from domaine.reparateur import Reparateur
from interface.gui.prendre_en_charge import FormulairePriseEnCharge
from interface.gui.restauration_sauvegarde import RestaurationSauvegarde
from data.sauvegarde import Sauvegarde
from interface.gui.rechercher_fiche import RechercherFiche
from interface.gui.gestion_visiteurs import GestionVisiteurs
from datetime import datetime


POLICE = "Segoe UI"
TAILLE_POLICE = 14
TITRE = "Repair Café Manager - La Clé à Molette"
TAILLE_ECRAN = "1366x768"
NOMS_COLONNES = ("id", "nom_objet", "heure", "visiteur", "categorie", "statut", "reparateur")
TITRES_COLONNES = ("N°","Nom", "Heure", "Visiteur", "Catégorie", "Statut", "Réparateur")

class Application:
    def __init__(self, registre: RegistreFiches, types_objet: list[TypeObjet], reparateurs: list[Reparateur], sauvegarde: Sauvegarde) -> None:
        self.registre = registre
        self.types_objet = types_objet
        self.reparateurs = reparateurs
        self.sauvegarde = sauvegarde
        self.id = self.registre.prochain_id_fiche()
        self.app = tk.Tk()
        self.app.title(TITRE)
        self.app.geometry(TAILLE_ECRAN)
        self.police()
        self.page_initale()
        self.app.mainloop()
    
    def police(self) -> None:
        font.nametofont("TkDefaultFont").configure(family=POLICE, size=TAILLE_POLICE)
        font.nametofont("TkTextFont").configure(family=POLICE, size=TAILLE_POLICE)
        style = ttk.Style(self.app)
        style.configure("Treeview", rowheight=30)
        style.configure("Treeview.Heading", font=(POLICE, TAILLE_POLICE, "bold"))

    def page_initale(self) -> None:
        cadre_tableau = ttk.Frame(self.app)
        cadre_tableau.pack(fill="both", expand=True, padx=20, pady=5)
        self.tableau = ttk.Treeview(cadre_tableau, columns=NOMS_COLONNES, show="headings")
        for colonne, titre in zip(NOMS_COLONNES, TITRES_COLONNES): #permet de construire les colonnes à partir des tuples (NOMS_COLONNES_1, TITRES_COLONNES_1)
            self.tableau.heading(colonne, text=titre, anchor="center")
            self.tableau.column(colonne, width=130, anchor="center")
        self.barre = ttk.Scrollbar(cadre_tableau, orient="vertical", command=self.tableau.yview)
        self.tableau.configure(yscrollcommand=self.barre.set)
        self.tableau.pack(side="left", fill="both", expand=True)
        self.barre.pack(side="right", fill="y")
        self.indicateurs = ttk.Label(self.app, anchor="w", text="")
        self.indicateurs.pack(fill="x", padx=20)
        self.zone_erreur = ttk.Frame(self.app)
        self.zone_erreur.pack(fill="x", padx=20, pady=5)
        self.zone_boutons = ttk.Frame(self.app)
        self.zone_boutons.pack(pady=(0, 10))
        self.creer_boutons_init()
        self.message = ttk.Label(self.zone_erreur, anchor="w", text="")
        self.message.pack(fill="x")
        self.rafraichir_tab()
    
    def creer_boutons_init(self) -> None:
        boutons = {
                "Nouvel objet": self.enregistrer_objet,
                "Prendre en charge": self.prendre_en_charge,
                "Compléter une fiche": self.completer_fiche,
                "Gérer le visiteur": self.gerer_visiteurs,
                "Historique" : self.afficher_historique_toutes_les_fiches,
                "Rechercher une fiche" : self.rechercher_fiche_visiteur,
                "Restaurer une sauvegarde" : self.restaurer_une_sauvegarde
                }
        for texte, methode in boutons.items():
            ttk.Button(self.zone_boutons, text=texte, command=methode).pack(side="left", padx=10)
        
    def rafraichir_tab(self) -> None:
        self.tableau.delete(*self.tableau.get_children())
        fiches = self.registre.fiches_par_ordre_arrivee()
        for f in fiches:
            self.tableau.insert("", "end", str(f.id), values=(
                f.id, f.nom_objet, f"{f.date_arrivee:%d/%m/%y à %H:%M}", f.visiteur.identite,
                f.type_objet.categorie, f.resultat.value if f.resultat == Resultat.A_SUIVRE else f.etat.value, f.reparateur.identite if f.reparateur else "Pas attribué"))
        chiffres = self.registre.indicateurs_session(datetime.now().date())
        self.indicateurs.config(text=f"Session du jour : {chiffres['arrives']} objet(s) arrivé(s), {chiffres['repares']} réparé(s), {chiffres['non_reparables']} reparti(s) sans solution")
        
    def enregistrer_objet(self) -> None:
        form = FormulaireObjet(self.app, self.registre, self.types_objet)
        if form.fiche:
            self.sauvegarde.sauver_fiche(form.fiche)
            self.rafraichir_tab()
            self.message.config(text=f"La fiche numéro {form.fiche.id} a été créée.")
            self.tableau.see(str(form.fiche.id))
            self.tableau.selection_set(str(form.fiche.id))
            self.id = self.registre.prochain_id_fiche()
            
    def prendre_en_charge(self) -> None:
        FormulairePriseEnCharge(self.app, self.registre, self.tableau.selection(), self.sauvegarde)
        self.rafraichir_tab()

    def completer_fiche(self) -> None:
        FormulaireCompleterFiche(self.app, self.registre, self.sauvegarde)
        self.rafraichir_tab()

    def afficher_historique_toutes_les_fiches(self) -> None:
            fiches = self.registre.historique
            if not fiches:
                messagebox.showinfo("Historique", "Aucune fiche dans l'historique.", parent=self.app)
                return
            fenetre = tk.Toplevel(self.app)
            fenetre.title("Historique complet des fiches")
            cadre = ttk.Frame(fenetre)
            cadre.pack(fill="both", expand=True, padx=15, pady=15)
            tableau = ttk.Treeview(cadre, columns=NOMS_COLONNES, show="headings")
            for colonne, titre in zip(NOMS_COLONNES, TITRES_COLONNES):
                tableau.heading(colonne, text=titre, anchor="center")
                tableau.column(colonne, width=140, anchor="center")
            barre = ttk.Scrollbar(cadre, orient="vertical", command=tableau.yview)
            tableau.configure(yscrollcommand=barre.set)
            tableau.pack(side="left", fill="both", expand=True)
            barre.pack(side="right", fill="y")
            for f in fiches:
                tableau.insert("", "end", values=(f.id, f.nom_objet, f"{f.date_arrivee:%d/%m/%y à %H:%M}", f.visiteur.identite,
                        f.type_objet.categorie, f.etat.value, f.reparateur.identite if f.reparateur else "Pas attribué")
                )
            ttk.Button(fenetre, text="Fermer", command=fenetre.destroy).pack(pady=(0, 12))
            fenetre.grab_set()
            fenetre.wait_window()

    def rechercher_fiche_visiteur(self) -> None:
        RechercherFiche(self.app, self.registre)
        
    def restaurer_une_sauvegarde(self) -> None:
        etat = RestaurationSauvegarde(self.app, self.sauvegarde).etat
        if etat is None:
            return
        id_max_fiche, _, fiches = etat
        self.registre = RegistreFiches(fiches)
        self.id = self.registre.prochain_id_fiche()
        self.rafraichir_tab()
        self.message.config(text="La sauvegarde a été restaurée.")

    def gerer_visiteurs(self) -> None:
        GestionVisiteurs(self.app, self.registre, self.sauvegarde)
        self.rafraichir_tab()

    
if __name__ == "__main__":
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
        registre.ajout_file_attente(Fiche(1, "objet truc", visiteurs[0], types_objet[0], "cassé"))
        registre.ajout_file_attente(Fiche(2, "objet machin", visiteurs[1], types_objet[1], "Écran noir au démarrage"))
        registre.ajout_file_attente(Fiche(3, "objet track", visiteurs[2], types_objet[2], "Le moteur ne tourne plus", "Ninja"))
        fiches = registre.fiches_par_ordre_arrivee()
        fiches[1].prendre_en_charge(reparateurs[1])
        fiches[2].prendre_en_charge(reparateurs[2])
        fiches[2].modifier_diagnostic("Courroie remplacée")
        fiches[2].modifier_resultat(Resultat.REPARE)
        return registre, types_objet, reparateurs

    sauvegarde = Sauvegarde()
    sauvegarde.chargement()
    registre, types_objet, reparateurs = preparer()
    Application(registre, types_objet, reparateurs, sauvegarde)