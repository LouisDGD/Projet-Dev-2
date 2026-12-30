# Repair Café Manager – La Clé à Molette
 
Application de suivi des réparations pour le Repair Café « La Clé à Molette » (Forest), réalisée dans le cadre du cours de développement informatique II à l'EPHEC.
 
Elle remplace les fiches papier : l'accueil enregistre les objets, les réparateurs les prennent en charge et notent leur diagnostic, et chacun voit qui travaille sur quoi.
 
**Équipe (2TL1-3)** : Louis Degand, Loïc Martin, Valentin Thiel
 
**Documentation complète** : [wiki du projet](https://github.com/LouisDGD/Projet-Dev-2/wiki), dont le cahier des charges, le guide d'installation et le guide d'utilisation.
 
## Contraintes
 
- Fonctionne entièrement hors ligne
- Tourne sur un portable Windows d'environ 2015
- Utilisable par des bénévoles peu à l'aise avec l'informatique
 
## Lancer le projet
 
Prérequis : Python 3.12, avec tkinter (inclus dans l'installateur Windows). Aucune autre dépendance.
 
```bash
git clone https://github.com/LouisDGD/Projet-Dev-2.git
cd Projet-Dev-2
python project/main.py
```
 
Tapez ensuite `GUI` pour l'interface graphique ou `TUI` pour le mode texte.
 
Pour créer un `.exe` et l'installer sur l'ordinateur de l'accueil, suivez le guide d'installation du wiki.
 
## Lancer les tests
 
Depuis le dossier `project` :
 
```bash
python -m unittest tests.testsFiche tests.testsRegistre tests.testsUnit
```
 
## Structure du code
 
| Dossier ou fichier | Contenu |
|---|---|
| `project/main.py` | Point d'entrée, choix de l'interface et boucle du TUI |
| `project/domaine/` | Règles métier : fiches, registre, visiteurs, réparateurs, types d'objets |
| `project/data/sauvegarde.py` | Lecture, écriture et restauration des sauvegardes |
| `project/interface/gui/` | Interface graphique (tkinter) |
| `project/interface/tui_simple.py` | Interface en mode texte |
| `project/tests/` | Tests unitaires |
 
Le domaine ne dépend ni des interfaces ni de la sauvegarde.
 
## Données
 
Les fiches sont stockées en JSON, sans base de données, dans un dossier par jour d'utilisation :
 
```text
project/data/sauvegardes/AAAA-MM-JJ/fiches.json
```
 
- Au premier lancement de la journée, la dernière sauvegarde lisible est recopiée dans le dossier du jour.
- Chaque fiche est enregistrée dès qu'elle est validée.
- Avec le `.exe`, le dossier `data/sauvegardes` est créé à côté du programme.
- Les fichiers sont en UTF-8, avec les accents lisibles (`ensure_ascii=False`).
 
Exemple de fiche :
 
```json
{
  "id": 1,
  "nom_objet": "Grille-pain",
  "visiteur": {
    "id": 1,
    "nom_visiteur": "Dubois",
    "prenom_visiteur": "Anne",
    "num_tel": null,
    "email": null,
    "accord": false,
    "derniere_visite": "2026-12-12T14:05:00"
  },
  "type_objet": {
    "categorie": "petit électroménager",
    "poids_moyen": 4.3
  },
  "description_panne": "Ne chauffe plus d'un côté",
  "marque": null,
  "reparateur": null,
  "etat": "EN_ATTENTE",
  "resultat": null,
  "diagnostic": null,
  "date_arrivee": "2026-12-12T14:05:00"
}
```
 
- `etat` : `EN_ATTENTE`, `EN_COURS` ou `TERMINE`
- `resultat` : `REPARE`, `NON_REPARABLE`, `A_SUIVRE` ou `null`
- `num_tel` et `email` : enregistrés uniquement avec l'accord du visiteur, et effacés 365 jours après sa dernière visite
 
## Avancement
 
| ID | Fonctionnalité | Priorité | Statut |
|---|---|---|---|
| F-01 | Enregistrer un objet à l'accueil | Indispensable | Fait |
| F-02 | Prise en charge par les réparateurs | Indispensable | Fait |
| F-03 | Compléter une fiche (diagnostic et résultat) | Indispensable | Fait |
| F-04 | Rechercher une fiche | Souhaitable | Fait |
| F-05 | Indicateurs de la session | Souhaitable | Fait |
| F-06 | Rapport imprimable pour la commune | Souhaitable | À faire |
| F-07 | Gérer les coordonnées des visiteurs | Souhaitable | En cours : vérifier le format lors d'une correction |
| F-08 | Sauvegarde automatique | Souhaitable | En cours : activer la suppression des anciennes sauvegardes |
| F-09 | Rappel pour les objets « à suivre » | Optionnelle | À faire |
 
## Utilisation de l'IA
 
Ce README a été rédigé avec l'aide de Claude Opus 5.6 à partir du code et du wiki. Les autres usages sont décrits dans la page « Expérimentation et usages de l'IA » du wiki.
