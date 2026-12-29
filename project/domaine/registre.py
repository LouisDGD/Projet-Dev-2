from domaine.fiche import Fiche
from datetime import date, datetime, timedelta
from domaine.visiteur import Visiteur
from domaine.enums import Etat, Resultat
from domaine.type_objet import TypeObjet
from domaine.reparateur import Reparateur

class RegistreFiches:

    def __init__(self, fiches_totales: list[Fiche] | None = None):
        self.__historique = list(fiches_totales) if fiches_totales else []
        self.__file_attente = []
        self.__fiche_id_max = 0
        self.__visiteur_id_max = 0

        if self.historique:
            for f in self.historique:
                if f.id > self.fiche_id_max:
                    self.__fiche_id_max = f.id
                if f.visiteur.id > self.visiteur_id_max:
                    self.__visiteur_id_max = f.visiteur.id
                if f.etat != Etat.TERMINE or f.resultat == Resultat.A_SUIVRE:
                    self.__file_attente.append(f)
    
    @property
    def historique(self) -> list[Fiche]:
        return list(self.__historique)

    @property
    def fiche_id_max(self):
        return self.__fiche_id_max

    @property
    def visiteur_id_max(self):
        return self.__visiteur_id_max

    def ajout_file_attente(self, fiche: Fiche) -> None:
        """Ajoute l'élement a la file d'attente et à l'historique si l'id de la fiche n'existe pas encore dans l'historique.
                PRE : aucune.
                POST : L'élément est ajouté a file_attente[] et à historique[].
                exception : ValueError si l'id de la fiche existe déjà dans une fiche.
                            ValueError si le visiteur a déjà 2 objets dans la file d'attente.
        """
        for f in self.__historique:
            if f.id == fiche.id:
                raise ValueError("L'id de la fiche existe déjà.")
        compteur_objet = 0
        for f in self.__file_attente:
            if f.visiteur.id == fiche.visiteur.id:
                compteur_objet += 1
            if compteur_objet == 2:
                raise ValueError("Le visiteur a déjà deux objets dans la file attente, cloturer ou réparer en un.")
    
        self.__file_attente.append(fiche)
        self.__historique.append(fiche)
        if fiche.id > self.fiche_id_max:
            self.__fiche_id_max = fiche.id
        if fiche.visiteur.id > self.visiteur_id_max:
            self.__visiteur_id_max = fiche.visiteur.id

    def retire_file_attente(self, fiche:Fiche) -> None:
        for fiche_file_attente in self.__file_attente:
            if fiche_file_attente.id == fiche.id:
                self.__file_attente.remove(fiche_file_attente)
                return
        raise ValueError("Cette fiche n'existe pas")

    def prochain_id_fiche(self):
        """Retourne l'id le plus élevé de l'historique +1
                PRE : aucune.
                POST : L'id est renvoyé
        """ 
        return self.fiche_id_max + 1
    
    def prochain_id_visiteur(self):
            """Retourne l'id le plus élevé de l'historique +1
                    PRE : aucune.
                    POST : L'id est renvoyé
            """ 
            return self.visiteur_id_max + 1
    
    def fiches_par_ordre_arrivee(self) -> list[Fiche]:
        """Renvoie toutes les fiches de la session, de la plus ancienne à la plus récente.
        PRE : aucune.
        POST : renvoie une nouvelle liste contenant toutes les fiches de file_attente,
        triées par date_arrivee croissante mais si le visiteur a déjà une fiche dans la file d'attente, sa deuxieme fiche est mise à la fin de la liste. S'il y a plusieurs visiteurs avec deux fiches, elles sont classées par ordre d'arrivee.
        Renvoie une liste vide si file_attente est vide.
        Ne modifie rien
        """
        triees = sorted(self.__file_attente, key=lambda fiche: fiche.date_arrivee)
        deja_vus = []
        premieres = []
        deuxiemes = []

        for f in triees:
            if f.visiteur.id not in deja_vus:
                deja_vus.append(f.visiteur.id)
                premieres.append(f)
            else:
                deuxiemes.append(f)
        return premieres + deuxiemes

    def fiches_a_suivre(self) -> list[Fiche]:
        """Renvoie la liste des fiches qui ont le résultat Resultat.A_SUIVRE
        PRE : aucune.
        POST : renvoie une liste de fiches triée par ordre chronologique qui ont l'attribut résultat Resultat.A_SUIVRE
        Renvoie une liste vide si aucune fiche ne correspond.
        Ne modifie rien.
        """
        liste_a_suivre = []
        for fiche in self.__file_attente:
            if fiche.resultat == Resultat.A_SUIVRE:
                liste_a_suivre.append(fiche)
        return sorted(liste_a_suivre, key=lambda fiche: fiche.date_arrivee)
    
    def trouver_visiteur(self, nom, prenom):
        """Retourne la fiche du visiteur dont le nom et le prénom sont données en paramètres
                PRE : aucune.
                POST : La fiche contenant le prénom et le nom donnés en paramètres est renvoyé
        """ 
        nom = nom.title()
        prenom = prenom.title()
        for fiche in self.__file_attente:
            if fiche.visiteur.nom_visiteur == nom and fiche.visiteur.prenom_visiteur == prenom:
                    return fiche.visiteur
        return None

    def trouver_fiches(self, nom_visiteur: str, prenom_visiteur: str) -> list[Fiche]:
        """Renvoie toutes les fiches du visiteur trouvé dans l'historique du registre dont le nom et le prénom sont donnés
        PRE : aucune.
        POST : renvoie une liste de fiches triée par ordre chronologique, dont le visiteur
        a le nom et le prénom donnés, sans tenir compte des majuscules ni des espaces autour. Cette recherche se fait dans l'historique du registre
        Renvoie une liste vide si aucune fiche ne correspond.
        Ne modifie rien.
            Exceptions : TypeError si nom_visiteur ou prenom_visiteur n'est pas un str.
        """
        if not isinstance(nom_visiteur, str) or not isinstance(prenom_visiteur, str):
            raise TypeError("Le nom et le prénom doivent être du texte.")
        nom = nom_visiteur.strip().title()
        prenom = prenom_visiteur.strip().title()
        fiches_trouvees = []
        for fiche in self.__historique:
            if fiche.visiteur.nom_visiteur == nom:
                if fiche.visiteur.prenom_visiteur == prenom:
                    fiches_trouvees.append(fiche)
        return sorted(fiches_trouvees, key=lambda fiche: fiche.date_arrivee)
    
    def trouver_par_id(self, id_fiche: int) -> Fiche | None:
        for fiche in self.__historique:
            if fiche.id == id_fiche:
                return fiche
        return None
    
    def liste_visiteurs(self) -> list[Visiteur]:
        """
        PRE : aucune.
        POST : renvoie une liste de visiteur contenant chaque visiteur référencé dans l'historique du registre sans doublon de visiteur sur base du visiteur.id dans l'ordre de la première apparition dans l'historique. Renvoie [] si l'historique est vide.
        Ne modifie rien
        Exceptions :
             Aucune
        """
        visiteurs = []
        ids_deja_vus = []
        for fiche in self.__historique:
            if fiche.visiteur.id not in ids_deja_vus:
                ids_deja_vus.append(fiche.visiteur.id)
                visiteurs.append(fiche.visiteur)
        return visiteurs

    def fiches_du_visiteur(self, visiteur: Visiteur) -> list[Fiche]:
        """Renvoie toutes les fiches du visiteur donné (comparé par son id), de la plus ancienne à la plus récente."""
        fiches = []
        for fiche in self.__historique:
            if fiche.visiteur.id == visiteur.id:
                fiches.append(fiche)
        return sorted(fiches, key=lambda f: f.date_arrivee)

    def indicateurs_session(self, jour: date) -> dict[str, int]:
        if not isinstance(jour, date) or isinstance(jour, datetime):
            raise TypeError("Le jour doit être une date (sans heure).")
        indicateurs = {"arrives": 0, "repares": 0, "non_reparables": 0}
        for fiche in self.__file_attente:
            if fiche.date_arrivee.date() == jour:
                indicateurs["arrives"] += 1
            if fiche.resultat == Resultat.REPARE:
                    indicateurs["repares"] += 1
            elif fiche.resultat == Resultat.NON_REPARABLE:
                    indicateurs["non_reparables"] += 1
        return indicateurs

    def creer_visiteur(self, nom_visiteur: str, prenom_visiteur: str, num_tel: str | None = None, email: str | None = None, accord: bool = False) -> Visiteur:
        return Visiteur(self.prochain_id_visiteur(), nom_visiteur, prenom_visiteur, num_tel, email, accord, datetime.now())

    def creer_fiche(self, nom_objet: str, visiteur: Visiteur, type_objet: TypeObjet, description_panne: str, marque: str | None = None) -> Fiche:
        fiche = Fiche(self.prochain_id_fiche(), nom_objet, visiteur, type_objet, description_panne, marque, datetime.now())
        self.ajout_file_attente(fiche)
        return fiche
    
    def creer_reparateur(self, nom: str, prenom: str, specialite: str) -> Reparateur:
        return Reparateur(nom, prenom, specialite)

    @staticmethod
    def suppression_infos_personnelles(fiches: list[Fiche], date: datetime | None = None) -> list[Fiche]:
        """Efface les coordonnées des visiteurs dont la dernière visite date d'un an ou plus (RGPD).
        Renvoie la liste des fiches modifiées (à sauvegarder).
        """
        if date is None:
            date = datetime.now()

        derniere_visite = {}
        for f in fiches:
            id_visiteur = f.visiteur.id
            if id_visiteur not in derniere_visite or f.date_arrivee > derniere_visite[id_visiteur]:
                derniere_visite[id_visiteur] = f.date_arrivee

        fiches_modifiees = []
        for f in fiches:
            if f.visiteur.accord and date - derniere_visite[f.visiteur.id] >= timedelta(days=365):
                f.visiteur.effacement()
                fiches_modifiees.append(f)
        return fiches_modifiees