import tkinter as tk
from tkinter import ttk
from domaine.enums import Resultat
from domaine.visiteur import Visiteur
from domaine.fiche import Fiche
from datetime import datetime
from domaine.type_objet import TypeObjet
from domaine.registre import RegistreFiches
from domaine.reparateur import Reparateur


class FormulaireObjet():
    def __init__(self, parent: tk.Tk, registre: RegistreFiches, types_objet: list[TypeObjet], id: int) -> None:
        self.__padx = 20
        self.__registre = registre
        self.__types_objet = types_objet
        self.__id = id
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
        self.__nom = self.creer_champ("Nom")
        self.__prenom = self.creer_champ("Prénom")
        self.__est_accord = tk.BooleanVar(value=False)
        self.__accord = ttk.Checkbutton(
            self.__zone_form,
            text="Est-ce que le client veut partager ses informations personnelles ?",
            variable=self.__est_accord)
        self.__accord.pack(padx=self.__padx)
        self.__tel = self.creer_champ("Numéro de téléphone")
        self.__email = self.creer_champ("Email")
        self.__type = self.creer_liste("Type de l'objet", [t.categorie for t in self.__types_objet])
        self.__panne = self.creer_champ("Panne")
        self.__marque = self.creer_champ("Marque (facultatif)")
        self.__erreur = tk.Label(self.__zone_form, foreground="#b00020", justify="left")
        self.__erreur.pack(padx=self.__padx)
        ttk.Button(self.__form, text="Enregistrer", command=self.enregistrer).pack(padx=self.__padx)

    def activer_clavier(self) -> None:
        self.__form.bind("<Escape>", lambda e: self.__form.destroy())
        self.__form.bind("<Return>", lambda event: self.enregistrer())

    def enregistrer(self) -> Fiche | None:
        try:
            #TODO besoin d'un fonction dans le domaine qui ramene un id de visiteur + gerer visiteur
            categorie_choisie = self.__type.get()
            type_objet = None
            for type_disponible in self.__types_objet:
                if type_disponible.categorie == categorie_choisie:
                    type_objet = type_disponible
                    break

            if type_objet is None:
                self.__erreur.config(text="Choisissez un type d'objet.")
                return
            visiteur = Visiteur(1, self.__nom.get(), self.__prenom.get(), self.__tel.get(), self.__email.get(), self.__est_accord.get(), datetime.now())
            fiche = Fiche(self.__id, visiteur, type_objet, self.__panne.get(), self.__marque.get() if self.__marque.get() else None, datetime.now())
            self.__registre.ajout_file_attente(fiche)
        except ValueError as e:
            self.__erreur.config(text=str(e))
            return
        except TypeError as e:
            self.__erreur.config(text=str(e))
            return
        self.__form.destroy()
        self.__fiche = fiche
            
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

    def __creer_champ(self, nom_champ: str) -> None:
        ttk.Label(self.__fenetre, text=nom_champ).grid(row=self.__ligne, column=0, padx=10, pady=5)
        champ = ttk.Entry(self.__fenetre)
        champ.grid(row=self.__ligne, column=1, padx=10, pady=5)
        self.__champs.append(champ)
        self.__ligne += 1