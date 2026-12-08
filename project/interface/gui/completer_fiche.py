import tkinter as tk
from tkinter import ttk, messagebox
from domaine.registre import RegistreFiches
from domaine.enums import Etat, Resultat
from domaine.fiche import Fiche
from data.sauvegarde import Sauvegarde

NOM = "Compléter une fiche"
NOMS_COLONNES = ("id", "heure", "visiteur", "objet", "panne", "diagnostic", "etat", "reparateur")
TITRES_COLONNES = ("N°", "Heure", "Visiteur", "Objet", "Panne", "Diagnostic", "État", "Réparateur")
TEXTE_RESULTAT_VIDE = "Ne rien changer"
CHOIX_RESULTATS = [TEXTE_RESULTAT_VIDE, *(resultat.value for resultat in Resultat)]

class FormulaireCompleterFiche:
    def __init__(self, parent: tk.Tk, registre: RegistreFiches, sauvegarde: Sauvegarde) -> None:
        self.__registre = registre
        self.__sauvegarde = sauvegarde
        self.__fiche_selectionnee = None
        self.__fenetre = tk.Toplevel(parent)
        self.__fenetre.title(NOM)
        self.__tableau = self.__creer_tableau()
        self.__remplir_tab()
        self.__creer_formulaire_bas()
        self.__fenetre.grab_set()
        self.__fenetre.wait_window()

    def __creer_tableau(self) -> ttk.Treeview:
        cadre_tableau = ttk.Frame(self.__fenetre)
        cadre_tableau.pack(fill="both", expand=True, padx=20, pady=10)
        tableau = ttk.Treeview(cadre_tableau, columns=NOMS_COLONNES, show="headings", selectmode="browse")
        for colonne, titre in zip(NOMS_COLONNES, TITRES_COLONNES):
            tableau.heading(colonne, text=titre, anchor="center")
            tableau.column(colonne, anchor="center")
        self.barre = ttk.Scrollbar(cadre_tableau, orient="vertical", command=tableau.yview)
        tableau.configure(yscrollcommand=self.barre.set)
        tableau.pack(side="left", fill="both", expand=True)
        self.barre.pack(side="right", fill="y")
        tableau.bind("<<TreeviewSelect>>", self.__selection_ligne)
        return tableau

    def __creer_formulaire_bas(self) -> None:
        cadre_bas = ttk.Frame(self.__fenetre)
        cadre_bas.pack(fill="x", padx=20, pady=5)
        ttk.Label(cadre_bas, text="Diagnostic :").pack(side="left", padx=5)
        self.__champ_diagnostic = ttk.Entry(cadre_bas, width=30)
        self.__champ_diagnostic.pack(side="left", padx=5)
        ttk.Label(cadre_bas, text="État / Résultat :").pack(side="left", padx=5)
        self.__combo_etat = ttk.Combobox(cadre_bas, values=CHOIX_RESULTATS, state="readonly", width=18)
        self.__combo_etat.pack(side="left", padx=14)
        self.__combo_etat.set(TEXTE_RESULTAT_VIDE)
        ttk.Button(cadre_bas, text="Changer", command=self.__changer).pack(side="left")

    def __selection_ligne(self, _event: tk.Event) -> None:
        selection = self.__tableau.selection()
        if not selection:
            self.__fiche_selectionnee = None
            return
        fiche = self.__trouver_fiche(selection[0])
        self.__fiche_selectionnee = fiche
        if fiche is None:
            return
        self.__champ_diagnostic.delete(0, tk.END)
        if fiche.diagnostic:
            self.__champ_diagnostic.insert(0, fiche.diagnostic)
        if fiche.resultat and fiche.resultat.value in CHOIX_RESULTATS:
            self.__combo_etat.set(fiche.resultat.value)
        else:
            self.__combo_etat.set(TEXTE_RESULTAT_VIDE)

    def __changer(self) -> None:
        if self.__fiche_selectionnee is None:
            messagebox.showwarning(NOM, "Clique d'abord sur une fiche dans le tableau.", parent=self.__fenetre)
            return
        diagnostic = self.__champ_diagnostic.get()
        resultat_choisi = self.__combo_etat.get()
        try:
            if diagnostic:
                self.__fiche_selectionnee.modifier_diagnostic(diagnostic)
            if resultat_choisi != TEXTE_RESULTAT_VIDE:
                nouveau_resultat = Resultat(resultat_choisi)
                if self.__fiche_selectionnee.resultat != nouveau_resultat:
                    self.__fiche_selectionnee.modifier_resultat(nouveau_resultat)
        except (ValueError, TypeError) as erreur:
            messagebox.showerror(NOM, str(erreur), parent=self.__fenetre)
            return
        #ajout a la sauvegarde    
        self.__sauvegarde.sauver_fiche(self.__fiche_selectionnee)
        fiche_id = str(self.__fiche_selectionnee.id)
        self.__remplir_tab()
        #remets la ligne du tableau en surbrillance si elle existe encore sinon vide les champs
        if self.__tableau.exists(fiche_id):
            self.__tableau.selection_set(fiche_id)
        else:
            self.__fiche_selectionnee = None
            self.__champ_diagnostic.delete(0, tk.END)
            self.__combo_etat.set(TEXTE_RESULTAT_VIDE)

    def __trouver_fiche(self, fiche_id_str: str) -> Fiche | None:
        for fiche in self.__registre.fiches_par_ordre_arrivee():
            if str(fiche.id) == fiche_id_str:
                return fiche

    def __remplir_tab(self) -> None:
        self.__tableau.delete(*self.__tableau.get_children())
        fiches = self.__registre.fiches_par_ordre_arrivee()
        for f in fiches:
            if f.etat != Etat.TERMINE:
                self.__tableau.insert("", "end", str(f.id), values=(f.id, f"{f.date_arrivee:%d/%m/%y à %H:%M}", f.visiteur.identite,
                        f.type_objet.categorie, f.description_panne, f.diagnostic if f.diagnostic else "-", f.etat.value,
                        f.reparateur.identite if f.reparateur else "-"))