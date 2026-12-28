import tkinter as tk
from tkinter import ttk
from domaine.visiteur import Visiteur
from domaine.fiche import Fiche
from datetime import datetime
from domaine.type_objet import TypeObjet
from domaine.registre import RegistreFiches


class FormulaireObjet():
    def __init__(self, parent: tk.Tk, registre: RegistreFiches, types_objet: list[TypeObjet]) -> None:
        self.__padx = 20
        self.__registre = registre
        self.__types_objet = types_objet
        self.__fiche = None
        self.creer_fenetre(parent)
        self.creer_formulaire()
        self.activer_clavier()
        self.__form.grab_set()
        self.__form.wait_window()   # toujours en dernier : le code attend ici la fermeture : ne pas enlever !

    def creer_fenetre(self, parent: tk.Tk) -> None:
        self.__form = tk.Toplevel(parent)
        self.__form.title("Enregistrer un objet")
        self.__form.configure(padx=16, pady=16)
        self.__form.transient(parent)
        self.__zone_form = ttk.Frame(self.__form)
        self.__zone_form.pack()

    def creer_formulaire(self) -> None:
        self.__nom_objet = self.creer_champ("Nom de l'objet")
        self.__visiteurs = self.__registre.liste_visiteurs()
        options_visiteurs = ["Nouveau visiteur"]
        for v in self.__visiteurs:
            options_visiteurs.append(f"{v.id} - {v.nom_visiteur} {v.prenom_visiteur}")
        self.__combo_visiteur = self.creer_liste("Visiteur", options_visiteurs)
        self.__combo_visiteur.current(0)
        self.__combo_visiteur.bind("<<ComboboxSelected>>", lambda e : self.changement_visiteur())
        self.__nom = self.creer_champ("Nom")
        self.__prenom = self.creer_champ("Prénom")
        self.__est_accord = tk.BooleanVar(value=False)
        self.__accord = tk.Checkbutton(
            self.__zone_form,
            text="Est-ce que le client veut partager ses informations personnelles ?",
            variable=self.__est_accord,
            command=self.changement_accord,
            font=("Segoe UI", 14, "bold"),
            wraplength=350,
            justify="left",
            anchor="w"
            )
        self.__accord.pack(padx=self.__padx, pady=5)
        self.__tel = self.creer_champ("Numéro de téléphone")
        self.__email = self.creer_champ("Email")
        self.__type = self.creer_liste("Type de l'objet", [t.categorie for t in self.__types_objet])
        self.__panne = self.creer_champ("Panne")
        self.__marque = self.creer_champ("Marque (facultatif)")
        self.__erreur = tk.Label(self.__zone_form, foreground="#b00020", justify="left")
        self.__erreur.pack(padx=self.__padx)
        self.__tel.config(state="disabled")
        self.__email.config(state="disabled")
        ttk.Button(self.__form, text="Enregistrer", command=self.enregistrer).pack(padx=self.__padx)

    def changement_accord(self) -> None:
        if self.__est_accord.get() == True:
            etat = "normal"
        else:
            etat = "disabled"
            self.__tel.delete(0, tk.END)
            self.__email.delete(0, tk.END)
        self.__tel.config(state=etat)
        self.__email.config(state=etat)

    def changement_visiteur(self) -> None:
        if self.__combo_visiteur.current() == 0:
            etat = "normal"
            self.__nom.config(state=etat)
            self.__prenom.config(state=etat)
            self.__accord.config(state=etat)
            self.changement_accord()
        else:
            etat = "disabled"
            self.__tel.delete(0, tk.END)
            self.__email.delete(0, tk.END)
            self.__nom.delete(0, tk.END)
            self.__prenom.delete(0, tk.END)
            self.__est_accord.set(False)
            self.__nom.config(state=etat)
            self.__prenom.config(state=etat)
            self.__tel.config(state=etat)
            self.__email.config(state=etat)
            self.__accord.config(state=etat)

    def activer_clavier(self) -> None:
        self.__form.bind("<Escape>", lambda e: self.__form.destroy())
        self.__form.bind("<Return>", lambda event: self.enregistrer())

    def enregistrer(self) -> None:
        try:
            categorie_choisie = self.__type.get()
            type_objet = None
            for type_disponible in self.__types_objet:
                if type_disponible.categorie == categorie_choisie:
                    type_objet = type_disponible
                    break

            if type_objet is None:
                self.__erreur.config(text="Choisissez un type d'objet.")
                return
            if self.__combo_visiteur.current() == 0:
                visiteur = Visiteur(self.__registre.prochain_id_visiteur(), self.__nom.get(), self.__prenom.get(), self.__tel.get(), self.__email.get(), self.__est_accord.get(), datetime.now())
            else:
                visiteur = self.__visiteurs[self.__combo_visiteur.current() - 1]
            fiche = Fiche(self.__registre.prochain_id_fiche(),self.__nom_objet.get(), visiteur, type_objet, self.__panne.get(), self.__marque.get() if self.__marque.get() else None, datetime.now())
        except (ValueError, TypeError) as e:
            self.__erreur.config(text=str(e))
            return
        self.__fiche = fiche
        self.__registre.ajout_file_attente(fiche)
        self.__form.destroy()
            
    def creer_liste(self, libelle: str, valeurs: list[str]) -> ttk.Combobox:
        ttk.Label(self.__zone_form, text=libelle).pack(anchor="w", padx=self.__padx)
        liste = ttk.Combobox(self.__zone_form, width=35, state="readonly", values=valeurs)
        liste.pack(padx=self.__padx)
        return liste

    def creer_champ(self, libelle: str) -> ttk.Entry:
        ttk.Label(self.__zone_form, text=libelle).pack(anchor="w", padx=self.__padx, pady=(10, 0))
        champ = ttk.Entry(self.__zone_form, width=40)
        champ.pack(padx=self.__padx)
        return champ
    
    @property
    def fiche(self) -> Fiche | None:
        return self.__fiche