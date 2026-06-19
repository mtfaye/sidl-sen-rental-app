# SIDL SEN – Plateforme de Transparence du Marché Locatif à Dakar

SIDL SEN est un **prototype d’application web** développée en Python (Flask) dont l’objectif est de créer un **référentiel communautaire des loyers à Dakar**.  
Les utilisateurs peuvent saisir les informations de leur logement afin de contribuer à une base de données ouverte permettant :

- d’améliorer la **transparence** du marché locatif ;
- de suivre l’évolution des **prix par quartier** ;
- d’aider les citoyens à mieux **négocier** et comprendre les loyers ;
- de contribuer à une initiative citoyenne de **régulation par la transparence**.

L’application affiche également des **indicateurs agrégés** basés sur les données soumises :  
loyer moyen, type de logement le plus courant, quartiers les plus soumis, etc.

> ⚠️ **Prototype** : les données sont stockées dans un simple fichier CSV.  
> Ce projet n’est pas encore sécurisé ni destiné à un usage en production.

---

## 📸 Aperçu de la page

Ajoute ici une capture d’écran de ton application :

```md
![Aperçu de la page SIDL SEN](webpage-main.jpg)

📂 ## Structure du projet

rental_app/
│── app.py
│── requirements.txt
│── README.md
│── templates/
│     └── form.html
│── data/
      └── rentals.csv   (créé automatiquement après la première soumission)

📦 ## Fichier requirements.txt
blinker==1.7.0
click==8.1.7
Flask==3.0.0
itsdangerous==2.1.2
Jinja2==3.1.3
MarkupSafe==2.1.5
Werkzeug==3.0.1

🚀 ## Installation et exécution

1. Cloner le projet
git clone https://github.com/<ton-utilisateur>/<ton-repo>.git
cd <ton-repo>

2. Créer un environnement virtuel
python -m venv venv
venv\Scripts\activate.bat

3. Installer les dépendances
pip install -r requirements.txt

4. Lancer l’application
python app.py

Puis ouvrir votre navigateur à l’adresse :
http://127.0.0.1:5000
