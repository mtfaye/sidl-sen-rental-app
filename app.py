from flask import Flask, render_template, request, redirect, url_for, flash
import csv, os
from collections import Counter

# ---------------------------------------------------------
# INITIALISATION FLASK (doit être en haut)
# ---------------------------------------------------------
app = Flask(__name__)
app.secret_key = "sidl_sen_secret"

DATA_FILE = "data/rentals.csv"


# ---------------------------------------------------------
# FONCTION POUR CHARGER LES DONNÉES
# ---------------------------------------------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------
# PAGE PRINCIPALE
# ---------------------------------------------------------
@app.route("/", methods=["GET"])
def home():
    data = load_data()

    if data:
        loyers = [int(d["loyer"]) for d in data]
        chambres = [int(d["chambres"]) for d in data]
        types = [d["type_logement"] for d in data]
        quartiers = [d["quartier"] for d in data]

        avg_rent = round(sum(loyers) / len(loyers))
        avg_rooms = round(sum(chambres) / len(chambres), 1)
        common_type = Counter(types).most_common(1)[0][0]
        top_neighborhoods = Counter(quartiers).most_common(5)

        # Graphique : répartition des types
        chart_types = dict(Counter(types))

        # Graphique : loyer moyen par quartier
        quartier_loyers = {}
        for d in data:
            q = d["quartier"]
            l = int(d["loyer"])
            quartier_loyers.setdefault(q, []).append(l)

        chart_quartiers = {q: sum(vals)//len(vals) for q, vals in quartier_loyers.items()}
        chart_loyers = list(chart_quartiers.values())

        # Dernières annonces
        last_entries = data[-10:]

    else:
        avg_rent = avg_rooms = common_type = "N/A"
        top_neighborhoods = []
        chart_types = {}
        chart_quartiers = {}
        chart_loyers = []
        last_entries = []

    return render_template(
        "form.html",
        total_listings=len(data),
        avg_rent=avg_rent,
        avg_rooms=avg_rooms,
        common_type=common_type,
        top_neighborhoods=top_neighborhoods,
        last_entries=last_entries,
        chart_types=chart_types,
        chart_quartiers=chart_quartiers,
        chart_loyers=chart_loyers
    )


# ---------------------------------------------------------
# TRAITEMENT DU FORMULAIRE
# ---------------------------------------------------------
@app.route("/submit", methods=["POST"])
def submit():
    fieldnames = [
        "prenom", "deuxieme_prenom", "nom", "bailleur",
        "quartier", "adresse", "type_logement",
        "chambres", "loyer", "duree_bail",
        "meuble", "electricite", "eau", "internet",
        "date_entree", "commentaires"
    ]

    os.makedirs("data", exist_ok=True)
    file_exists = os.path.exists(DATA_FILE)

    with open(DATA_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow({k: request.form.get(k, "") for k in fieldnames})

    flash("Merci ! Votre information locative a été enregistrée avec succès.")
    return redirect(url_for("home"))


# ---------------------------------------------------------
# LANCEMENT DE L'APPLICATION
# ---------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
