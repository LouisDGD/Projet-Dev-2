import tkinter as tk
from tkinter import ttk, messagebox
from domaine.enums import Resultat
from domaine.visiteur import Visiteur
from domaine.fiche import Fiche
from datetime import datetime
from domaine.type_objet import TypeObjet
from domaine.registre import RegistreFiches
from domaine.reparateur import Reparateur
from data.sauvegarde import Sauvegarde


class RestaurationSauvegarde:
    def __init__(self, parent: tk.Tk, sauvegarde: Sauvegarde) -> None:
        self.__etat = None
        self.__sauvegarde = sauvegarde

        self.__fenetre = tk.Toplevel(parent)
        self.__fenetre.title("Restauration d'une sauvegarde")
        ttk.Label(self.__fenetre, text="Sauvegarde").grid(row=0, column=0, padx=10, pady=5)
        self.__choix = ttk.Combobox(self.__fenetre, values = sauvegarde.lister_sauvegardes(), state="readonly")
        self.__choix.grid(row=0, column=1, padx=10, pady=5)

        ttk.Button(self.__fenetre, text="Valider", command=self.__valider).grid(
            row=3, column=0, columnspan=2, pady=10)
        self.__fenetre.grab_set()
        self.__fenetre.wait_window()

    @property
    def etat(self) -> tuple | None:
        return self.__etat      

    def __valider(self) -> None:
        date = self.__choix.get()
        if not date:
            return
        if not messagebox.askyesno("Confirmer ?", "Les données d'aujourd'hui seront supprimées et remplacées par celles de la sauvergarde séléctionée.", parent = self.__fenetre):
            return
        try:
            self.__etat = self.__sauvegarde.restauration(date)
        except ValueError as erreur:
            messagebox.showerror("Erreur :", str(erreur), parent=self.__fenetre)
        self.__fenetre.destroy()