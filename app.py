import os
from flask import Flask, render_template, request, flash, redirect, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "carfolio-presentation-secret-2026")

# Données des villes et garages partenaires agréés (Tétouan - M'diq - Fnideq)
ZONES_DATA = {
    "tetouan": {
        "id": "tetouan",
        "nom": "Tétouan",
        "titre": "Hub Métropolitain & Centre Principal d'Audit",
        "description": "Centre névralgique de nos opérations dans le Nord. Tétouan accueille nos 2 centres d'inspection principaux équipés pour les diagnostics électroniques et mécaniques avancés.",
        "garages_count": 4,
        "controles_realises": 128,
        "garages": [
            {"nom": "Garage Atlas Performance", "quartier": "Zone Industrielle Route de Martil", "tel": "+212 5 39 96 12 34", "specialite": "Diagnostic électronique & Châssis"},
            {"nom": "Centre Auto Tétouan Nord", "quartier": "Avenue des FAR", "tel": "+212 5 39 70 88 90", "specialite": "Mécanique générale & Trains roulants"},
            {"nom": "Atelier Al Andalous", "quartier": "Wilaya", "tel": "+212 5 39 99 44 21", "specialite": "Carrosserie & Peinture au micromètre"}
        ]
    },
    "mdiq": {
        "id": "mdiq",
        "nom": "M'diq",
        "titre": "Antenne Côtière & Prise en Charge Rapide",
        "description": "Idéalement situé sur la rocade côtière, notre atelier partenaire de M'diq dessert les particuliers et résidents de la côte pour des audits rapides sur rendez-vous.",
        "garages_count": 2,
        "controles_realises": 46,
        "garages": [
            {"nom": "Garage Marina Auto", "quartier": "Boulevard Hassan II, M'diq", "tel": "+212 5 39 97 50 11", "specialite": "Contrôle multipoints & Relevé compteur"},
            {"nom": "Auto Rincón Services", "quartier": "Route de Cabo Negro", "tel": "+212 5 39 66 33 22", "specialite": "Freinage & Sécurité active"}
        ]
    },
    "fnideq": {
        "id": "fnideq",
        "nom": "Fnideq",
        "titre": "Pôle Frontalier & Contrôle de Conformité",
        "description": "Station stratégique assurant l'audit des véhicules de la zone frontalière, vérification approfondie des papiers, carte grise et détection de modifications structurelles.",
        "garages_count": 2,
        "controles_realises": 39,
        "garages": [
            {"nom": "Garage Bab Sebta Certif", "quartier": "Avenue Mohammed V, Fnideq", "tel": "+212 5 39 98 10 05", "specialite": "Vérification VIN & Non-gage"},
            {"nom": "Détroit Auto Contrôle", "quartier": "Entrée Sud Fnideq", "tel": "+212 5 39 98 44 12", "specialite": "Moteur & Boîte de vitesses"}
        ]
    }
}

# Les 5 grandes étapes et les 42 points de contrôle
OPERATIONS_DATA = [
    {
        "etape": 1,
        "nom": "Identification & Conformité Administrative",
        "court": "Identification",
        "icon": "fact_check",
        "badge": "Légalité & Traçabilité",
        "description": "Vérification physique et documentaire minutieuse avant toute acceptation du véhicule sur le réseau.",
        "points": [
            "Concordance rigoureuse du numéro de châssis (VIN) gravé sur carrosserie et plaque constructeur",
            "Vérification de la carte grise originale au nom exact du vendeur",
            "Certificat de situation administrative (absence totale de gage ou d'opposition judiciaire)",
            "Conformité du dernier procès-verbal de contrôle technique périodique marocain"
        ]
    },
    {
        "etape": 2,
        "nom": "Relevé Kilométrique Certifié & Détection Fraude",
        "court": "Kilométrage",
        "icon": "speed",
        "badge": "Anti-Trafic Compteur",
        "description": "Chaque relevé est scellé numériquement et comparé à notre registre central historique.",
        "points": [
            "Prise de cliché photographique haute résolution du compteur sous éclairage contrôlé",
            "Extraction des données kilométriques mémorisées dans le calculateur moteur (ECU/BSI)",
            "Comparaison automatique avec l'historique national et passages antérieurs en garage",
            "Génération d'une alerte rouge bloquante immédiate si anomalie ou recul détecté"
        ]
    },
    {
        "etape": 3,
        "nom": "Bilan Mécanique, Moteur & Organes Vitales",
        "court": "Mécanique",
        "icon": "engineering",
        "badge": "Performance & Fiabilité",
        "description": "Inspection approfondie des éléments de propulsion, transmission et électronique.",
        "points": [
            "Comportement moteur : démarrage à froid, ralenti, absence de fumées anormales et bruits parasites",
            "Contrôle des niveaux, étanchéité et absence de fuites (huile moteur, liquide de refroidissement, frein)",
            "Embrayage et boîte de vitesses : passage fluide de tous les rapports, absence de patinage",
            "Circuit de charge, alternateur, état de la batterie et test électronique via valise OBD"
        ]
    },
    {
        "etape": 4,
        "nom": "Audit Sécurité Active, Châssis & Liaison au Sol",
        "court": "Sécurité",
        "icon": "health_and_safety",
        "badge": "Sécurité 100%",
        "description": "Garantir un comportement routier sain et le parfait état des organes de sécurité.",
        "points": [
            "Système de freinage : usure plaquettes, épaisseur des disques, étanchéité des flexibles",
            "Trains roulants, amortisseurs, rotules de direction, silentblocs et roulements",
            "Pneumatiques : profondeur de sculpture (témoins d'usure), régularité d'usure et date DOT",
            "Éclairage complet (phares, feux stop, clignotants) et visibilité (vitrages, essuie-glaces)"
        ]
    },
    {
        "etape": 5,
        "nom": "Examen Carrosserie, Détection Accidents & Passeport",
        "court": "Carrosserie",
        "icon": "verified",
        "badge": "Transparence Totale",
        "description": "Mesure de l'épaisseur de peinture et délivrance du Passeport Numérique infalsifiable.",
        "points": [
            "Test micrométrique de peinture : détection des zones mastiquées ou repeintes suite à un choc",
            "Contrôle des longerons, soubassements et alignements d'ouvrants (absence de passage au marbre)",
            "Génération du Passeport Numérique Automobile CarFolio avec historique consultable",
            "Attribution du QR Code d'authenticité et du label officiel 'Vérifiée par CarFolio'"
        ]
    }
]


# Équipe CarFolio & Données Statut Juridique SARL (Simulation académique)
TEAM_DATA = [
    {"num": "01", "nom": "Tamou Hmamid", "part": "20 %", "apport": "10 000 DH", "role": "Co-fondatrice · Stratégie & Opérations", "color": "#0a1e38", "phone": "0617937534"},
    {"num": "02", "nom": "Nada Jabri", "part": "20 %", "apport": "10 000 DH", "role": "Co-fondatrice · Partenariats Garages", "color": "#2563eb", "phone": "0645069542"},
    {"num": "03", "nom": "Nour Mamoune", "part": "20 %", "apport": "10 000 DH", "role": "Co-fondatrice · Expérience & Qualité", "color": "#ff9f1c", "phone": ""},
    {"num": "04", "nom": "Abderrahmane Ouriach", "part": "20 %", "apport": "10 000 DH", "role": "Co-fondateur · Plateforme IA & 3D", "color": "#1e40af"},
    {"num": "05", "nom": "Ilyas Lamkadmi", "part": "20 %", "apport": "10 000 DH", "role": "Co-fondateur · Passeport & Data", "color": "#38bdf8"},
]

SARL_DATA = {
    "denomination": "CarFolio SARL",
    "forme": "SARL",
    "associes": 5,
    "capital": "50 000 DH",
    "apport_unitaire": "10 000 DH",
    "part_unitaire": "20 %",
    "gerance": "Gérance unique",
    "cadre": "Simulation académique · Entrepreneuriat & Digitalisation",
}


@app.route("/")
def index():
    """Page d'accueil complète de présentation."""
    return render_template(
        "index.html",
        zones=ZONES_DATA,
        operations=OPERATIONS_DATA,
        team=TEAM_DATA,
        sarl=SARL_DATA,
    )


@app.route("/a-propos")
def a_propos():
    """Page dédiée À Propos."""
    total_controles = sum(z["controles_realises"] for z in ZONES_DATA.values())
    total_garages = sum(z["garages_count"] for z in ZONES_DATA.values())
    return render_template(
        "a_propos.html",
        zones=ZONES_DATA,
        total_controles=total_controles,
        total_garages=total_garages,
        team=TEAM_DATA,
        sarl=SARL_DATA,
    )


@app.route("/operations")
def operations():
    """Page dédiée au protocole d'inspection complet."""
    return render_template("operations.html", operations=OPERATIONS_DATA)


@app.route("/zones")
def zones():
    """Page dédiée à la couverture régionale : Tétouan - M'diq - Fnideq."""
    return render_template("zones.html", zones=ZONES_DATA)


@app.route("/contact", methods=("GET", "POST"))
def contact():
    """Page dédiée Contact & Réseaux Sociaux."""
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        email = request.form.get("email", "").strip()
        sujet = request.form.get("sujet", "").strip()
        message = request.form.get("message", "").strip()
        if not nom or not email or not message:
            flash("Veuillez remplir tous les champs obligatoires.", "danger")
        else:
            flash(f"Merci {nom} ! Votre message a été transmis à l'équipe CarFolio. Nous vous répondrons sous 24h.", "success")
            return redirect(url_for("contact"))
    return render_template("contact.html", team=TEAM_DATA[:3])


if __name__ == "__main__":
    # Site vitrine indépendant : port dédié (le marketplace carfolio-proto reste sur 5000)
    app.run(port=int(os.environ.get("PORT", "5001")), debug=True)
