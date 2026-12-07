"""Timeline partagée (secondes) — publicité Audi RS3 Sportback 2025, 9:16, 30 s."""

FPS = 30
DURATION = 30.0
W, H = 2160, 3840  # 4K vertical (9:16)

# Scènes : (id, début, fin, fichier de rush attendu)
SCENES = [
    ("scene1_reveil",     0.0,  6.0),
    ("scene2_design",     6.0, 13.0),
    ("scene3_conduite",  13.0, 20.0),
    ("scene4_revelation", 20.0, DURATION),
]

# Textes à l'écran. Orthographe française vérifiée (accents sur les capitales,
# apostrophe typographique, espaces conformes).
# style : "hero" (grand), "title" (titre modèle), "tag" (sous-titre espacé), "cta" (appel à l'action)
# y : position verticale en fraction de la hauteur
TEXTS = [
    # SCÈNE 1
    dict(text="L’ÉLÉGANCE A UN", style="hero", y=0.735, t_in=2.6, t_out=5.6),
    dict(text="NOUVEAU VISAGE.", style="hero", y=0.775, t_in=2.9, t_out=5.6),
    # SCÈNE 2
    dict(text="AUDI RS3 SPORTBACK 2025", style="title", y=0.16, t_in=6.6, t_out=9.6, rule=True),
    dict(text="PUISSANCE.", style="tag", y=0.80, t_in=9.9, t_out=12.7),
    dict(text="ÉLÉGANCE.",  style="tag", y=0.83, t_in=10.4, t_out=12.7),
    dict(text="CARACTÈRE.", style="tag", y=0.86, t_in=10.9, t_out=12.7),
    # SCÈNE 3
    dict(text="BIEN PLUS QU’UNE VOITURE.", style="hero_s", y=0.17, t_in=13.8, t_out=19.6),
    dict(text="UNE EXPÉRIENCE.", style="hero", y=0.205, t_in=15.6, t_out=19.6),
    # SCÈNE 4a — cartons noirs : caractéristiques (sobres, fondu simple)
    dict(text="400 CH", style="spec", y=0.475, t_in=20.15, t_out=21.25, fin=0.45),
    dict(text="5 CYLINDRES 2.5 TFSI", style="tag", y=0.535, t_in=20.35, t_out=21.25, fin=0.45),
    dict(text="3,8 S", style="spec", y=0.475, t_in=21.55, t_out=22.65, fin=0.45),
    dict(text="DE 0 À 100 KM/H", style="tag", y=0.535, t_in=21.75, t_out=22.65, fin=0.45),
    dict(text="QUATTRO", style="spec", y=0.475, t_in=22.95, t_out=23.95, fin=0.45),
    dict(text="TRANSMISSION INTÉGRALE", style="tag", y=0.535, t_in=23.15, t_out=23.95, fin=0.45),
    # SCÈNE 4b — la voiture réapparaît, carton final
    dict(text="AUDI RS3 2025", style="title_xl", y=0.115, t_in=25.2, t_out=None, rule=True),
    dict(text="DISPONIBLE À LA LOCATION", style="tag", y=0.165, t_in=26.1, t_out=None),
    dict(text="RÉSERVEZ VOTRE EXPÉRIENCE", style="cta", y=0.855, t_in=27.0, t_out=None),
    dict(text="DÈS MAINTENANT.", style="cta", y=0.880, t_in=27.25, t_out=None),
]

FADE_TO_BLACK = (29.2, DURATION)
