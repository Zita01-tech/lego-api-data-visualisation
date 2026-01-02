
# -*- coding: utf-8 -*-
"""
Created on Wed Dec

@author: Estimée, Eliot, Nessrine, Ranim
"""

import rebrick
import json
import webbrowser

API_KEY = "9adcb940d2c4a758ed711c35d42b08a8"
rebrick.init(API_KEY)


# ----------------------------------------------------------------------
# 1. Charger la liste des thèmes via l'API et afficher un menu
# ----------------------------------------------------------------------
def charger_themes():
    """
    Appel API pour récupérer les thèmes LEGO.

    Returns
    -------
    themes : Résultats de la requete API dans un fichier json
    """
    response = rebrick.lego.get_themes()
    data = json.loads(response.read())
    themes = data["results"]

    # Sauvegarde dans un fichier JSON
    with open("themes.json", "w") as f:
        json.dump(themes, f, indent=4)

    return themes


def afficher_menu_themes(themes):
    """
    Parameters
    ----------
    themes : Résultat de la requete contenant les thèmes

    Returns
    -------
    Retourne le thème choisi par l'utilisateur
    """
    print("\n--- MENU DES THEMES LEGO ---")

    for i, theme in enumerate(themes, start=1):
        print(f"{i}. {theme['name']}")

    choix = int(input("\nChoisissez un thème (numéro) : "))
    return themes[choix - 1]


# ----------------------------------------------------------------------
# 2. Récupérer les sets 2025 pour un thème donné
# ----------------------------------------------------------------------
def recuperer_sets_pour_theme(theme_id):
    """
    Appel API filtré : uniquement les sets de l'année 2025

    Parameters
    ----------
    theme_id : Correspond à l'id du thème

    Returns
    -------
    Un fichier json contenant les sets du thème choisi
    """
    response = rebrick.lego.get_sets(
        theme_id=theme_id,
        min_year=2025,
        max_year=2025
    )
    data = json.loads(response.read())

    with open("sets.json", "w") as f:
        json.dump(data, f, indent=4)

    return data["results"]


def generer_page_web(theme_name, sets):
    """
    Génère une page HTML pour un thème donné
    
    Parameters
    ----------
    theme_name : Le nom du thème choisi 
    sets : Sets correspondant au thème choisi
    """
    with open("template_lego.html", "r", encoding="utf-8") as f:
        template = f.read()

    sets_html = ""
    if len(sets) == 0:
        sets_html = "<p>Aucun set trouvé pour 2025.</p>"
    else:
        for s in sets:
            image_url = s.get("set_img_url")
            if image_url:
                image_html = (
                    f'<img src="{image_url}" '
                    f'alt="{s["name"]}" class="set-image">'
                )
            else:
                image_html = '<div class="set-image no-image"></div>'

            sets_html += f"""
            <div class="set">
                {image_html}
                <div class="set-content">
                    <div class="set-name">{s["name"]}</div>
                    <div class="set-num">#{s["set_num"]}</div>
                    <div class="set-info">
                        <div class="info-item">
                            <div class="info-label">Année</div>
                            <div class="info-value">{s.get("year", "")}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Pièces</div>
                            <div class="info-value">{s.get("num_parts", "N/A")}</div>
                        </div>
                    </div>
                </div>
            </div>
            """    

        # Calcul des statistiques
        total_pieces = sum(s.get("num_parts", 0) for s in sets)
    
    # Remplacement des placeholders
    html = template.replace("{{THEME_NAME}}", theme_name)
    html = html.replace("{{TOTAL_SETS}}", str(len(sets)))
    html = html.replace("{{TOTAL_PIECES}}", f"{total_pieces:,}" if sets else "0")
    html = html.replace("{{SETS_HTML}}", sets_html)
       
    # Sauvegarde
    filename = f"sets_{theme_name.replace(' ', '_')}_2025.html"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Page générée : {filename}")
    webbrowser.open(filename)
    
    
# ----------------------------------------------------------------------
# PARTIE 2 : menu des 10 sets spécifiques
# ----------------------------------------------------------------------
SETS_SPECIFIQUES = [
    ["Millennium Falcon", "75192-1"],
    ["Tree House", "21318-1"],
    ["NASA Apollo Saturn V", "21309-1"],
    ["Taj Mahal", "10256-1"],
    ["Eiffel Tower", "10307-1"],
    ["Titanic", "10294-1"],
    ["Bugatti Chiron", "42083-1"],
    ["Hogwarts Castle", "71043-1"],
    ["Ninjago City", "70620-1"],
    ["Central Perk", "21319-1"]
]


def afficher_menu_sets_specifiques():
    """
    Affiche le menu des 10 sets spécifiques
    
    Returns
    -------
    tuple : (numéro du set, nom du set)
    """
    print("\n--- MENU DES 10 SETS LEGO ---")
    for i, set_info in enumerate(SETS_SPECIFIQUES, start=1):
        nom = set_info[0]      
        num = set_info[1]      
        print(f"{i}. {nom} ({num})")
        
    choix = int(input("\nChoisissez un set (numéro) : "))
    set_info = SETS_SPECIFIQUES[choix - 1]

    # Retourne : numéro du set, nom du set
    return set_info[1], set_info[0]


def recuperer_details_set(set_num):
    """
    Récupère les infos détaillées pour un set précis
    
    Parameters
    ----------
    set_num : Numéro du set LEGO
    
    Returns
    -------
    dict : Détails du set
    """
    response = rebrick.lego.get_set(set_num)
    data = json.loads(response.read())
    return data


def generer_page_web_set(set_name, set_data):
    """
    Génère une page HTML pour un set spécifique
    
    Parameters
    ----------
    set_name : Nom du set
    set_data : Données du set (dict ou list)
    """
    with open("template_lego.html", "r", encoding="utf-8") as f:
        template = f.read()
    
    # Si set_data est un dict (un seul set), on le met dans une liste
    if isinstance(set_data, dict):
        sets = [set_data]
    else:
        sets = set_data
    
    # Génère le HTML pour chaque set
    sets_html = ""
    if len(sets) == 0:
        sets_html = "<p>Aucun set trouvé.</p>"
    else:
        for s in sets:
            image_url = s.get("set_img_url") or s.get("image_url") or s.get("img_url") or ""
            if image_url:
                image_html = f'<img src="{image_url}" alt="{s["name"]}" class="set-image">'
            else:
                image_html = '<div class="set-image no-image"></div>'
            
            sets_html += f"""
            <div class="set">
                {image_html}
                <div class="set-content">
                    <div class="set-name">{s["name"]}</div>
                    <div class="set-num">#{s["set_num"]}</div>
                    <div class="set-info">
                        <div class="info-item">
                            <div class="info-label">Année</div>
                            <div class="info-value">{s.get("year", "N/A")}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Pièces</div>
                            <div class="info-value">{s.get("num_parts", "N/A")}</div>
                        </div>
                    </div>
                </div>
            </div>
            """
    
    # Statistiques
    total_pieces = sum(s.get("num_parts", 0) for s in sets)
    
    # Remplacement du template
    html = template.replace("{{THEME_NAME}}", set_name)
    html = html.replace("{{TOTAL_SETS}}", str(len(sets)))
    html = html.replace("{{TOTAL_PIECES}}", f"{total_pieces:,}")
    html = html.replace("{{SETS_HTML}}", sets_html)
    
    # Sauvegarde
    filename = f"set_{set_name.replace(' ', '_')}.html"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Page générée : {filename}")
    webbrowser.open(filename)


# ----------------------------------------------------------------------
# Programme principal
# ----------------------------------------------------------------------
def main():
    """
    Programme principal avec menu de choix
    """
    print("=" * 50)
    print("PROGRAMME LEGO REBRICKABLE")
    print("=" * 50)
    print("\n1. Explorer les sets par thème (2025)")
    print("2. Consulter un set spécifique")
    
    choix_mode = input("\nVotre choix (1 ou 2) : ")
    
    if choix_mode == "1":
        # Mode thème
        themes = charger_themes()
        theme_choisi = afficher_menu_themes(themes)
        print(f"\nThème sélectionné : {theme_choisi['name']}")
        
        sets = recuperer_sets_pour_theme(theme_choisi['id'])
        print(f"Nombre de sets trouvés : {len(sets)}")
        
        generer_page_web(theme_choisi['name'], sets)
        
    elif choix_mode == "2":
        # Mode set spécifique
        set_num, set_name = afficher_menu_sets_specifiques()
        print(f"\nRécupération des détails pour : {set_name}")
        
        details = recuperer_details_set(set_num)
        generer_page_web_set(set_name, details)
    
    else:
        print("Choix invalide.")


if __name__ == "__main__":
    main()