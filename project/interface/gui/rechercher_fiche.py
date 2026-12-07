import tkinter as tk
from tkinter import ttk
from domaine.registre import RegistreFiches
from domaine.fiche import Fiche

COLONNES = ("id", "date", "objet", "statut", "resultat")
TITRES = ("N°", "Date", "Objet", "Statut", "Résultat")


class RechercherFiche:
    def __init__(self, parent: tk.Tk, liste_fiches: list[Fiche]) -> None:
        self.__liste_fiches = liste_fiches

        self.__fenetre = tk.Toplevel(parent)
        self.__fenetre.title("Recherche d'une fiche")
        self.__champs: list[ttk.Entry] = []
        for ligne, texte in enumerate(("Nom", "Prénom")):
            ttk.Label(self.__fenetre, text=texte).grid(row=ligne, column=0, padx=10, pady=5)
            champ = ttk.Entry(self.__fenetre)
            champ.grid(row=ligne, column=1, padx=10, pady=5)
            self.__champs.append(champ)

        self.__a_suivre = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.__fenetre, text="Uniquement les fiches à suivre",
                        variable=self.__a_suivre).grid(row=2, column=0, columnspan=2, padx=10, pady=5)

        ttk.Button(self.__fenetre, text="Rechercher", command=self.__rechercher).grid(
            row=3, column=0, columnspan=2, pady=10)

        self.__tableau = ttk.Treeview(self.__fenetre, columns=COLONNES, show="headings", height=8)
        for colonne, titre in zip(COLONNES, TITRES):
            self.__tableau.heading(colonne, text=titre, anchor="center")
            self.__tableau.column(colonne, width=130, anchor="center")
        self.__tableau.grid(row=4, column=0, columnspan=2, padx=10, pady=5)

        self.__message = ttk.Label(self.__fenetre, text="")
        self.__message.grid(row=5, column=0, columnspan=2, padx=10, pady=(0, 10))

        self.__fenetre.grab_set()
        self.__fenetre.wait_window()

    def __rechercher(self) -> None:
        nom, prenom = [c.get().strip() for c in self.__champs]
        if not nom or not prenom:
            self.__message.config(text="Remplissez le nom et le prénom.")
            return

        trouvees = RegistreFiches(list(self.__liste_fiches)).trouver_fiche(nom, prenom)
        if self.__a_suivre.get():
            trouvees = RegistreFiches(trouvees).rappel_a_suivre()

        self.__tableau.delete(*self.__tableau.get_children())
        for f in trouvees:
            self.__tableau.insert("", "end", values=(
                f.id, f"{f.date_arrivee:%d/%m/%y}", f.type_objet.categorie,
                f.etat.value, f.resultat.value if f.resultat else "-"))

        if trouvees:
            self.__message.config(text=f"{len(trouvees)} fiche(s) trouvée(s).")
        else:
            self.__message.config(text="Aucune fiche pour ce visiteur.")