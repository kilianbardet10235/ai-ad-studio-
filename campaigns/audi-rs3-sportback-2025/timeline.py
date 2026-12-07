"""Timeline partagée (secondes) — publicité Audi RS3 Sportback 2025, 9:16, 27 s."""

FPS = 30
DURATION = 27.0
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
    # SCÈNE 4 — carton final
    dict(text="AUDI RS3 2025", style="title_xl", y=0.115, t_in=22.0, t_out=None, rule=True),
    dict(text="DISPONIBLE À LA LOCATION", style="tag", y=0.165, t_in=23.0, t_out=None),
    dict(text="RÉSERVEZ VOTRE EXPÉRIENCE", style="cta", y=0.855, t_in=24.0, t_out=None),
    dict(text="DÈS MAINTENANT.", style="cta", y=0.880, t_in=24.25, t_out=None),
]

FADE_TO_BLACK = (26.3, DURATION)
