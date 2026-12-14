"""Transforme une photo en art ASCII pour la carte de profil.

Utilisation :  python photo_vers_ascii.py ma_photo.png
Le résultat s'affiche : colle-le dans ASCII_ART, dans update_profile.py.

Les zones claires deviennent des caractères pleins (@, #) et les zones sombres
des espaces : c'est fait pour un texte clair sur fond sombre.
"""

import sys

from PIL import Image, ImageEnhance, ImageOps

COLONNES = 64          # largeur du dessin en caractères
RAPPORT_CARACTERE = 0.46  # largeur / hauteur d'une case de texte du dessin (10 px, interligne 12 px)
NUANCES = " .:-=+*#%@"  # du plus sombre au plus clair

# Zone de la photo à garder, en fractions de la largeur et de la hauteur :
# (gauche, haut, droite, bas). Ici : la tête et le haut du torse.
CADRAGE = (0.22, 0.17, 0.78, 0.60)


def convertir(chemin):
    image = Image.open(chemin).convert("RGB")
    l, h = image.size
    g, hh, d, b = CADRAGE
    image = image.crop((int(g * l), int(hh * h), int(d * l), int(b * h)))

    # Masque du fond : le fond rouge a plus de bleu que de vert, pas la peau ni les cheveux.
    masque = Image.new("L", image.size)
    masque.putdata([
        255 if (b >= v and r > v + 10) or r + v + b < 25 else 0
        for r, v, b in getattr(image, "get_flattened_data", image.getdata)()
    ])

    gris = ImageOps.autocontrast(image.convert("L"), cutoff=1)
    gris = ImageEnhance.Contrast(gris).enhance(1.2)

    lignes = round(COLONNES * gris.height / gris.width * RAPPORT_CARACTERE)
    gris = gris.resize((COLONNES, lignes), Image.LANCZOS)
    masque = masque.resize((COLONNES, lignes), Image.BOX)

    # Le fond devient des espaces ; le reste (même les cheveux sombres) a au moins « : ».
    nuances_sujet = NUANCES[2:]
    resultat = []
    for y in range(lignes):
        ligne = ""
        for x in range(COLONNES):
            if masque.getpixel((x, y)) > 128:
                ligne += " "
            else:
                p = gris.getpixel((x, y))
                ligne += nuances_sujet[min(p * len(nuances_sujet) // 256, len(nuances_sujet) - 1)]
        resultat.append(ligne.rstrip())
    return "\n".join(resultat)


if __name__ == "__main__":
    print(convertir(sys.argv[1]))
