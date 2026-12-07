import tkinter as tk
from tkinter import ttk, messagebox
from domaine.registre import RegistreFiches
from domaine.reparateur import Reparateur

class FormulairePriseEnCharge:
    def __init__(self, parent: tk.Tk, registre: RegistreFiches, selection: tuple) -> None:
        if not selection:
            messagebox.showwarning("Prise en charge", "Sélectionnez d'abord une fiche.", parent=parent)
            return
        self.__fiche = registre.trouver_par_id(int(selection[0]))

        self.__fenetre = tk.Toplevel(parent)
        self.__fenetre.title("Prise en charge")
        self.__champs: list[ttk.Entry] = []
        for ligne, texte in enumerate(("Nom", "Prénom", "Spécialité")):
            ttk.Label(self.__fenetre, text=texte).grid(row=ligne, column=0, padx=10, pady=5)
            champ = ttk.Entry(self.__fenetre)
            champ.grid(row=ligne, column=1, padx=10, pady=5)
            self.__champs.append(champ)

        ttk.Button(self.__fenetre, text="Valider", command=self.__valider).grid(
            row=3, column=0, columnspan=2, pady=10)
        self.__fenetre.grab_set()
        self.__fenetre.wait_window()

    def __valider(self) -> None:
        infos = [c.get().strip() for c in self.__champs]
        if not all(infos):
            messagebox.showwarning("Prise en charge", "Tous les champs sont obligatoires.", parent=self.__fenetre)
            return
        try:
            self.__fiche.prendre_en_charge(Reparateur(*infos))
        except ValueError as erreur:
            messagebox.showerror("Prise en charge", str(erreur), parent=self.__fenetre)
            return
        self.__fenetre.destroy()