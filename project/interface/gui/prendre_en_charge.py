import tkinter as tk
from tkinter import ttk, messagebox
from domaine.registre import RegistreFiches
from data.sauvegarde import Sauvegarde

class FormulairePriseEnCharge:
    def __init__(self, parent: tk.Tk, registre: RegistreFiches, selection: tuple, sauvegarde: Sauvegarde) -> None:
        if not selection:
            messagebox.showwarning("Prise en charge", "Sélectionnez d'abord une fiche.", parent=parent)
            return
        self.__fiche = registre.trouver_par_id(int(selection[0]))
        self.__sauvegarde = sauvegarde
        self.__registre = registre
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
        infos = [c.get() for c in self.__champs]
        try:
            self.__fiche.prendre_en_charge(self.__registre.creer_reparateur(*infos))
        except Exception as erreur:
            messagebox.showerror("Prise en charge", str(erreur), parent=self.__fenetre)
            return
        self.__sauvegarde.sauver_fiche(self.__fiche)
        self.__fenetre.destroy()