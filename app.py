from flask import Flask, render_template, request, redirect, url_for, flash, session
import csv, os
from collections import Counter

app = Flask(__name__)
app.secret_key = "sidl_sen_secret"

DATA_FILE = "data/rentals.csv"


# ---------------------------------------------------------
# CRÉATION AUTOMATIQUE DU CSV
# ---------------------------------------------------------
def ensure_csv():
    if not os.path.exists(DATA_FILE):
        os.makedirs("data", exist_ok=True)
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "prenom", "nom", "quartier", "zone",
                "type_logement", "chambres", "surface", "etage",
                "balcon", "parking",
                "loyer", "caution", "charges", "frais_agence",
                "type_bail", "date_entree",
                "lien_annonce", "disponible"
            ])

ensure_csv()


# ---------------------------------------------------------
# LOGIN
# ---------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("username") == "admin" and request.form.get("password") == "1234":
            session["logged_in"] = True
            return redirect(url_for("home"))
        flash("Identifiants incorrects.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------------------------------------------------
# CHARGER LES DONNÉES
# ---------------------------------------------------------
def load_data():
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------
# PAGE PRINCIPALE AVEC RECHERCHE + FILTRES + STATISTIQUES
# ---------------------------------------------------------
@app.route("/", methods=["GET"])
def home():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    data = load_data()

    # -----------------------------
    # BARRE DE RECHERCHE
    # -----------------------------
    search = request.args.get("search", "").lower()

    # -----------------------------
    # FILTRES DYNAMIQUES
    # -----------------------------
    f_quartier = request.args.get("f_quartier", "")
    f_type = request.args.get("f_type", "")
    f_zone = request.args.get("f_zone", "")
    f_loyer = request.args.get("f_loyer", "")

    filtered = []
    for d in data:

        # Recherche
        if search:
            if not (
                search in d["quartier"].lower()
                or search in d["type_logement"].lower()
                or search in d["zone"].lower()
                or search in d["nom"].lower()
                or search in d["prenom"].lower()
            ):
                continue

        # Filtres
        if f_quartier and d["quartier"] != f_quartier:
            continue
        if f_type and d["type_logement"] != f_type:
            continue
        if f_zone and d["zone"] != f_zone:
            continue
        if f_loyer and d["loyer"].isdigit() and int(d["loyer"]) > int(f_loyer):
            continue

        filtered.append(d)

    used_data = filtered if filtered else data

    # -----------------------------
    # STATISTIQUES
    # -----------------------------
    if used_data:
        loyers = [int(d["loyer"]) for d in used_data if d["loyer"].isdigit()]
        chambres = [int(d["chambres"]) for d in used_data if d["chambres"].isdigit()]
        surfaces = [d["surface"] for d in used_data if d["surface"]]

        # Surface moyenne
        avg_surface = "N/A"
        if surfaces:
            numeric_surfaces = []
            for s in surfaces:
                if "+" in s:
                    numeric_surfaces.append(80)
                else:
                    a, b = s.split("-")
                    numeric_surfaces.append((int(a) + int(b)) // 2)
            avg_surface = round(sum(numeric_surfaces) / len(numeric_surfaces))

        avg_rent = round(sum(loyers) / len(loyers)) if loyers else "N/A"
        avg_rooms = round(sum(chambres) / len(chambres), 1) if chambres else "N/A"

        types = [d["type_logement"] for d in used_data]
        common_type = Counter(types).most_common(1)[0][0]

        quartiers = [d["quartier"] for d in used_data]
        top_neighborhoods = Counter(quartiers).most_common(5)

        # Loyer moyen par type
        type_rent = {}
        for d in used_data:
            if d["loyer"].isdigit():
                t = d["type_logement"]
                l = int(d["loyer"])
                type_rent.setdefault(t, []).append(l)
        chart_type_rent = {t: sum(vals)//len(vals) for t, vals in type_rent.items()}

        # Loyer moyen par zone
        zone_rent = {}
        for d in used_data:
            if d["loyer"].isdigit():
                zone = d["zone"]
                zone_rent.setdefault(zone, []).append(int(d["loyer"]))
        avg_rent_by_zone = {z: sum(vals)//len(vals) for z, vals in zone_rent.items()}

        # Loyer moyen par quartier
        quartier_rent = {}
        for d in used_data:
            if d["loyer"].isdigit():
                q = d["quartier"]
                quartier_rent.setdefault(q, []).append(int(d["loyer"]))
        avg_rent_by_quartier = {q: sum(vals)//len(vals) for q, vals in quartier_rent.items()}

        last_entries = used_data[-10:]

    else:
        avg_rent = avg_rooms = avg_surface = common_type = "N/A"
        top_neighborhoods = []
        chart_type_rent = {}
        avg_rent_by_zone = {}
        avg_rent_by_quartier = {}
        last_entries = []

    # Options pour les filtres
    all_quartiers = sorted(set(d["quartier"] for d in data))
    all_types = sorted(set(d["type_logement"] for d in data))

    return render_template(
        "form.html",
        total_listings=len(used_data),
        avg_rent=avg_rent,
        avg_rooms=avg_rooms,
        avg_surface=avg_surface,
        common_type=common_type,
        top_neighborhoods=top_neighborhoods,
        last_entries=last_entries,
        chart_type_rent=chart_type_rent,
        avg_rent_by_zone=avg_rent_by_zone,
        avg_rent_by_quartier=avg_rent_by_quartier,
        all_quartiers=all_quartiers,
        all_types=all_types
    )


# ---------------------------------------------------------
# SOUMISSION DU FORMULAIRE
# ---------------------------------------------------------
@app.route("/submit", methods=["POST"])
def submit():
    fieldnames = [
        "prenom", "nom", "quartier", "zone",
        "type_logement", "chambres", "surface", "etage",
        "balcon", "parking",
        "loyer", "caution", "charges", "frais_agence",
        "type_bail", "date_entree",
        "lien_annonce", "disponible"
    ]

    with open(DATA_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerow({k: request.form.get(k, "") for k in fieldnames})

    flash("Merci ! Votre information locative a été enregistrée avec succès.")
    return redirect(url_for("home"))


# ---------------------------------------------------------
# LANCEMENT
# ---------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)

