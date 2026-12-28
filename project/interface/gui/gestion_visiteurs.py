import tkinter as tk
from tkinter import ttk, messagebox, simpledialog


class GestionVisiteurs:

    def __init__(self, parent, registre, sauvegarde) -> None:
        self.__registre = registre
        self.__fiches = self.__registre.historique
        self.__sauvegarde = sauvegarde
        self.__visiteurs = self.__registre.liste_visiteurs()
        self.__fenetre = tk.Toplevel(parent)
        self.__fenetre.title("Gestion des visiteurs")

        self.__liste = tk.Listbox(self.__fenetre, width=40)
        self.__liste.pack(padx=10, pady=10)
        self.__remplir_liste()

        ttk.Button(self.__fenetre, text="Voir ses fiches", command=self.__voir_fiches).pack(fill="x", padx=10, pady=2)
        ttk.Button(self.__fenetre, text="Corriger nom et prénom", command=self.__corriger_identite).pack(fill="x", padx=10, pady=2)
        ttk.Button(self.__fenetre, text="Corriger téléphone et e-mail", command=self.__corriger_coordonnees).pack(fill="x", padx=10, pady=2)
        ttk.Button(self.__fenetre, text="Retirer son accord", command=self.__retirer_accord).pack(fill="x", padx=10, pady=2)
        self.__fenetre.grab_set()
        self.__fenetre.wait_window() 


    def __remplir_liste(self) -> None:
        self.__liste.delete(0, tk.END)
        for visit in self.__visiteurs:
            self.__liste.insert(tk.END, f"{visit.id} - {visit.nom_visiteur} {visit.prenom_visiteur}")

    def __visiteur_selectionne(self):
        selection = self.__liste.curselection()
        if not selection:
            messagebox.showwarning("Gestion des visiteurs", "Sélectionnez d'abord un visiteur.", parent=self.__fenetre)
            return None
        return self.__visiteurs[selection[0]]

    def __sauver(self, visiteur) -> None:
        for f in self.__fiches:
            if f.visiteur.id == visiteur.id:
                f.visiteur = visiteur
                self.__sauvegarde.sauver_fiche(f)
        self.__fiches = self.__registre.historique
        self.__visiteurs = self.__registre.liste_visiteurs()
        self.__remplir_liste()

    def __voir_fiches(self) -> None:
        visiteur = self.__visiteur_selectionne()
        if visiteur is None:
            return

        fenetre = tk.Toplevel(self.__fenetre)
        fenetre.title("Fiches du visiteur")

        if visiteur.accord:
            texte = f"Téléphone : {visiteur.num_tel}    E-mail : {visiteur.email}"
        else:
            texte = "Pas d'accord pour garder ses coordonnées."
        ttk.Label(fenetre, text=texte).pack(padx=10, pady=5)

        tableau = ttk.Treeview(fenetre, columns=("id", "nom", "categorie", "statut"), show="headings")
        tableau.heading("id", text="N°")
        tableau.heading("nom", text="Nom de l'objet")
        tableau.heading("categorie", text="Catégorie")
        tableau.heading("statut", text="Statut")
        tableau.pack(padx=10, pady=10)

        for f in self.__fiches:
            if f.visiteur.id == visiteur.id:
                tableau.insert("", "end", values=(f.id, f.nom_objet, f.type_objet.categorie, f.etat.value))

        fenetre.grab_set()

    def __corriger_identite(self) -> None:
        visiteur = self.__visiteur_selectionne()
        if visiteur is None:
            return

        nom = simpledialog.askstring("Correction", "Nom :", initialvalue=visiteur.nom_visiteur, parent=self.__fenetre)
        if nom is None:
            return
        prenom = simpledialog.askstring("Correction", "Prénom :", initialvalue=visiteur.prenom_visiteur, parent=self.__fenetre)
        if prenom is None:
            return

        try:
            visiteur.modifier_identite(nom, prenom)
        except ValueError as erreur:
            messagebox.showerror("Erreur", str(erreur), parent=self.__fenetre)
            return
        self.__sauver(visiteur)

    def __corriger_coordonnees(self) -> None:
        visiteur = self.__visiteur_selectionne()
        if visiteur is None:
            return

        num_tel = simpledialog.askstring("Correction", "Téléphone :", parent=self.__fenetre)
        if num_tel is None:
            return
        email = simpledialog.askstring("Correction", "E-mail :", parent=self.__fenetre)
        if email is None:
            return

        try:
            visiteur.modifier_coordonnees(num_tel, email)
        except ValueError as erreur:
            messagebox.showerror("Erreur", str(erreur), parent=self.__fenetre)
            return
        self.__sauver(visiteur)

    def __retirer_accord(self) -> None:
        visiteur = self.__visiteur_selectionne()
        if visiteur is None:
            return

        reponse = messagebox.askyesno("Confirmation", "Voulez-vous vraiment effacer ses coordonnées ?", parent=self.__fenetre)
        if reponse:
            visiteur.effacement()
            self.__sauver(visiteur)