"""Génère dark_mode.svg et light_mode.svg : une carte de profil façon neofetch.

Les statistiques GitHub sont récupérées via l'API si un jeton est fourni
dans la variable d'environnement GITHUB_TOKEN (c'est le cas dans l'action GitHub).
Sans jeton, le script affiche « ? » à la place des statistiques.
"""

import datetime
import json
import os
import urllib.request
from xml.sax.saxutils import escape

# ─────────────────────────── À PERSONNALISER ───────────────────────────

PSEUDO = "Soldier-002"  # ton nom d'utilisateur GitHub

INFOS = [
    ("OS", "Windows 11, Kali Linux, Linux"),
    ("Uptime", "{uptime}"),  # calculé automatiquement depuis la création du compte
    ("Rôle", "Étudiant en cybersécurité"),
    ("École", "Guardia Cybersecurity School"),
    ("Aussi", "Développeur web & jeux"),
    None,
    ("Langages.Web", "HTML, CSS, JavaScript"),
    ("Langages.Autres", "Python, Luau"),
    ("Langages.Parlés", "Français, Anglais, Russe, Espagnol"),
    None,
    ("Projets.Web", "Site d'un cabinet d'orthoptie"),
    ("Projets.Jeu", "Tireur d'élite (Roblox)"),
    None,
    ("Sports", "Lutte, MMA, Muay thaï, Judo, Boxe"),
    ("Palmarès", "Finale France de lutte libre (U17)"),
    ("Loisirs", "Musique, jeux vidéo"),
]

CONTACT = [
    ("Site", "soldier-002.github.io"),
    ("LinkedIn", "Cody Sanchez"),
    ("Instagram", "@cody.shz"),
    ("GitHub", PSEUDO),
]

# Ton portrait en ASCII, fait avec : python photo_vers_ascii.py ta_photo.png
ASCII_ART = r"""

                            :::::::::::
                        ::::::::::::::::::
                      ::::::::::::::::::::::
                     :::::::-=-------:-::::::
                    :::::-=+*+=++=+#*+++=-::::
                    ::::=*++++*%#%%###*##*:::::
                    :::=**#*++*#%@%*+*#*+#-::::
                    :::*%##*+++*#%#+=+*#%#=::::
                    +=-#%%%%%###%%%%%%@@%%+:--
                   *%%+*%%%%#%#*%%#%%%@@%%+*%#+
                    %#*=#%%%#***#####%@%%++#%*
                     **-=*%#++* *##*+*%#+-*#+
                       :--*%%######%%%#=-:
                        ::=*#%%%##%%%*-:::
                        +-::-=======-::-*
                        ##=-:::::::::-+#@==@@@@
                    **%%+#%#*+==-==+*%%%#*@@@@@ #%@
                 #%%@%%@%**#%%####%%%%%##@@@@@@@@@@@
                 %@@%%%@@%#%#%%%%%%#%@%@@@@@@@%@@%%%
                #%@%@@%@@@#%@%##%@@@@%@@@@@%@%%@@%%@@%#
            *%%#%@@##%@@@@%@@@@@@@@%#%@@@@@@@@@@@%@@@@@@@%%*
        *%@@%@@##@@@%%@@@%#@@@@@@@%#@@@@@@@@@@@@%%@@@@@%@@@@@@*
     %@@%@@@@@@%%@@@@%%@@@#@@@@@@@%%@@@@@@@@@@@@#@@@%@@@@@@@@@@@
   %@@@@@@#%@@@%%@@@@@%@@@#@@@@@@@@%@@@@@@@@@@@@%%@@#@@%@@@@@@@@
  @@@@@@@@@#@@@@%@@@@@@@@%%@@+=%@@@@@%%%%@@@@@@@@%@#%@%@@@@@@@@@
 %@@@@@@@@%%@@@@@@@@@@%+@%%@@%#%%@%%@@*+*@@@@@@@@@@%@%@@@@@@@@@@
 @@@@@@@@@%%@@@%@@@##@%%@%**+++++=*@%*#%@#=+%@@@@@@@@@@@@@@@@@@@
@@@@@@@@@%@#@@%%@@@%###%@%==+***#+%@++++##*@@%%@@@@@#@@@@@@@@@@@
@@@@@@@@@@@%%@#%@*+*%@+=@@*%@@@%%@@@#*+*=#@+#*#@@#@##@@@@@@@@@@@
@@@@@@@@@@@@*@##@@%*%=+*@%%%%@@%%@@@%#*+#-#%@@%%@##%@@@@@@@@@@@@
@@@@@@@@@@@@@%#*##*@=++=@@%-+@=-*@@@+=@++*=@***#@*#%%@@@@@@@@@@@
@@@@@@@@@@@@@@*+@@%@-*+*@%@-#*=-*@#@++@++*-@@@@%#****##%@@@@@@@@
@@@@@@@@@@@@@@#=%=#@=++*%=+=@++=*@*+=#%=*=+@*=*=*##**##%@@@@@@@@
"""

# ───────────────────────────────────────────────────────────────────────

LARGEUR = 60  # nombre de caractères d'une ligne d'info, points compris

THEMES = {
    "dark_mode.svg": {
        "fond": "#161b22", "texte": "#c9d1d9", "cle": "#ffa657",
        "valeur": "#a5d6ff", "points": "#616e7f", "bordure": "#30363d",
    },
    "light_mode.svg": {
        "fond": "#f6f8fa", "texte": "#24292f", "cle": "#953800",
        "valeur": "#0a3069", "points": "#c2cfde", "bordure": "#d0d7de",
    },
}


def appel_api(requete, variables, jeton):
    corps = json.dumps({"query": requete, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=corps,
        headers={"Authorization": f"bearer {jeton}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as rep:
        donnees = json.load(rep)
    if "errors" in donnees:
        raise RuntimeError(donnees["errors"])
    return donnees["data"]


def recuperer_stats(jeton):
    infos = appel_api(
        """query($login: String!) {
          user(login: $login) {
            createdAt
            followers { totalCount }
            repositories(ownerAffiliations: OWNER, first: 100, isFork: false) {
              totalCount
              nodes { stargazerCount }
            }
            repositoriesContributedTo { totalCount }
          }
        }""",
        {"login": PSEUDO},
        jeton,
    )["user"]

    cree_le = datetime.datetime.fromisoformat(infos["createdAt"].replace("Z", "+00:00"))
    maintenant = datetime.datetime.now(datetime.timezone.utc)

    # L'API ne donne les commits que par périodes d'un an : on additionne chaque année.
    commits = 0
    for annee in range(cree_le.year, maintenant.year + 1):
        debut = max(cree_le, datetime.datetime(annee, 1, 1, tzinfo=datetime.timezone.utc))
        fin = min(maintenant, datetime.datetime(annee, 12, 31, 23, 59, 59, tzinfo=datetime.timezone.utc))
        commits += appel_api(
            """query($login: String!, $debut: DateTime!, $fin: DateTime!) {
              user(login: $login) {
                contributionsCollection(from: $debut, to: $fin) { totalCommitContributions }
              }
            }""",
            {"login": PSEUDO, "debut": debut.isoformat(), "fin": fin.isoformat()},
            jeton,
        )["user"]["contributionsCollection"]["totalCommitContributions"]

    return {
        "cree_le": cree_le.date(),
        "depots": infos["repositories"]["totalCount"],
        "contribue": infos["repositoriesContributedTo"]["totalCount"],
        "etoiles": sum(d["stargazerCount"] for d in infos["repositories"]["nodes"]),
        "commits": commits,
        "abonnes": infos["followers"]["totalCount"],
    }


def calculer_uptime(depuis):
    aujourd_hui = datetime.date.today()
    ans = aujourd_hui.year - depuis.year
    mois = aujourd_hui.month - depuis.month
    jours = aujourd_hui.day - depuis.day
    if jours < 0:
        mois -= 1
        mois_precedent = aujourd_hui.replace(day=1) - datetime.timedelta(days=1)
        jours += mois_precedent.day
    if mois < 0:
        ans -= 1
        mois += 12

    def accorder(n, mot, pluriel=None):
        return f"{n} {mot if n <= 1 else (pluriel or mot + 's')}"

    morceaux = [accorder(mois, "mois", "mois"), accorder(jours, "jour")]
    if ans:
        morceaux.insert(0, accorder(ans, "an"))
    return ", ".join(morceaux)


def ligne_info(cle, valeur):
    """Une ligne « . Clé: ........ valeur » sous forme de morceaux colorés."""
    nb_points = max(LARGEUR - len(cle) - len(valeur) - 5, 1)
    return [
        ("texte", ". "), ("cle", cle), ("texte", ":"),
        ("points", " " + "." * nb_points + " "), ("valeur", valeur),
    ]


def ligne_titre(titre):
    return [("texte", f"- {titre} " + "—" * (LARGEUR - len(titre) - 3))]


def construire_lignes(stats):
    uptime = calculer_uptime(stats["cree_le"]) if stats else "?"
    s = {k: str(v) for k, v in stats.items()} if stats else {}

    entete = f"{PSEUDO}@github"
    lignes = [[("cle", entete), ("texte", " " + "—" * (LARGEUR - len(entete) - 1))]]
    for info in INFOS:
        lignes.append([] if info is None else ligne_info(info[0], info[1].format(uptime=uptime)))
    lignes += [[], ligne_titre("Contact")]
    lignes += [ligne_info(cle, valeur) for cle, valeur in CONTACT]
    lignes += [[], ligne_titre("Statistiques GitHub")]
    lignes += [
        ligne_info("Dépôts", f"{s.get('depots', '?')}  (contribué à {s.get('contribue', '?')})"),
        ligne_info("Étoiles", s.get("etoiles", "?")),
        ligne_info("Commits", s.get("commits", "?")),
        ligne_info("Abonnés", s.get("abonnes", "?")),
    ]
    return lignes


def generer_svg(lignes, couleurs):
    art = ASCII_ART.strip("\n").split("\n")
    hauteur_ligne = 20
    hauteur_ligne_art = 12  # le portrait est écrit plus petit pour garder les détails
    hauteur = max(len(art) * hauteur_ligne_art, len(lignes) * hauteur_ligne) + 40
    decalage_art = 30 + max(len(lignes) * hauteur_ligne - len(art) * hauteur_ligne_art, 0) // 2

    morceaux = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="985" height="{hauteur}" '
        f'font-family="Consolas,\'Courier New\', monospace" font-size="16px">',
        f'<rect width="985" height="{hauteur}" rx="15" fill="{couleurs["fond"]}" '
        f'stroke="{couleurs["bordure"]}"/>',
        f'<text x="15" y="30" fill="{couleurs["texte"]}" font-size="10px" xml:space="preserve">',
    ]
    for i, ligne in enumerate(art):
        morceaux.append(f'<tspan x="15" y="{decalage_art + i * hauteur_ligne_art}">{escape(ligne)}</tspan>')
    morceaux.append("</text>")

    morceaux.append(f'<text x="390" y="35" fill="{couleurs["texte"]}" xml:space="preserve">')
    for i, ligne in enumerate(lignes):
        y = 35 + i * hauteur_ligne
        if not ligne:
            continue
        spans = "".join(
            f'<tspan fill="{couleurs[role]}">{escape(texte)}</tspan>' for role, texte in ligne
        )
        morceaux.append(f'<tspan x="390" y="{y}">{spans}</tspan>')
    morceaux.append("</text></svg>")
    return "\n".join(morceaux)


def main():
    jeton = os.environ.get("GITHUB_TOKEN")
    stats = recuperer_stats(jeton) if jeton else None
    lignes = construire_lignes(stats)
    dossier = os.path.dirname(os.path.abspath(__file__))
    for fichier, couleurs in THEMES.items():
        with open(os.path.join(dossier, fichier), "w", encoding="utf-8") as f:
            f.write(generer_svg(lignes, couleurs))
    print("Cartes générées." if stats else "Cartes générées sans statistiques (pas de jeton).")


if __name__ == "__main__":
    main()
