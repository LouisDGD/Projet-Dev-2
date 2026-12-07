import tkinter as tk
from tkinter import ttk, messagebox
from domaine.registre import RegistreFiches
from domaine.reparateur import Reparateur


class FormulairePriseEnCharge:
    def __init__(self, parent: tk.Tk, registre: RegistreFiches, selection: tuple) -> None:
        if not selection:
            messagebox.showwarning("Prise en charge", "Sélectionnez d'abord une fiche.", parent=parent)
            return
        self.fiche = registre.trouver_par_id(int(selection[0]))

        self.fenetre = tk.Toplevel(parent)
        self.fenetre.title("Prise en charge")
        self.champs = []
        for ligne, texte in enumerate(("Nom", "Prénom", "Spécialité")):
            ttk.Label(self.fenetre, text=texte).grid(row=ligne, column=0, padx=10, pady=5)
            champ = ttk.Entry(self.fenetre)
            champ.grid(row=ligne, column=1, padx=10, pady=5)
            self.champs.append(champ)

        ttk.Button(self.fenetre, text="Valider", command=self.valider).grid(
            row=3, column=0, columnspan=2, pady=10)
        self.fenetre.grab_set()
        self.fenetre.wait_window()

    def valider(self) -> None:
        infos = [c.get().strip() for c in self.champs]
        if not all(infos):
            return
        try:
            self.fiche.prendre_en_charge(Reparateur(*infos))
        except ValueError as erreur:
            messagebox.showerror("Prise en charge", str(erreur), parent=self.fenetre)
        self.fenetre.destroy()