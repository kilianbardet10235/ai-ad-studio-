# Audi RS3 Sportback 2025 blanche : publicité location

**Format :** vertical 9:16 · 2160 × 3840 (4K) · 30 i/s · **27 s**
**Ton :** luxe, sportif, nocturne, cinématographique
**Usage :** campagne de location (Reels, TikTok, Shorts, Stories)

> Ce kit fournit tout ce qu'il faut autour des images du véhicule : montage minuté, typographie animée en français, musique originale calée sur les coupes, étalonnage et export 4K.
> Les **plans de la voiture** doivent venir de **vos propres prises de vue** (recommandé pour une offre de location : c'est *votre* voiture) ou d'un générateur vidéo IA (Veo, Kling, Runway, Sora…) à partir des prompts ci-dessous.
> Déposez-les dans `rushes/`, puis lancez `python3 render.py final --rushes rushes`.

---

## 1. Découpage minuté

| Temps | Scène | Image | Texte à l'écran | Son |
|---|---|---|---|---|
| 0,0 – 6,0 s | **1 · Le réveil** | Noir. Les feux LED avant s'allument progressivement, du centre vers l'extérieur. Travelling avant très lent ; la RS3 blanche se révèle dans un parking souterrain architectural, la nuit. | 2,6 s : « L'ÉLÉGANCE A UN NOUVEAU VISAGE. » | Nappe grave, impact à 0,8 s (allumage), tintement cristallin à 2 s |
| 6,0 – 13,0 s | **2 · Le design** | Gros plans : calandre nid d'abeille, anneaux, phares Matrix LED, jante 19", étrier, diffuseur, badge RS3. Orbite lente de 90° autour de la voiture. | 6,6 s : « AUDI RS3 SPORTBACK 2025 » (filet rouge)<br>9,9 s : « PUISSANCE. / ÉLÉGANCE. / CARACTÈRE. » | Impact, arpège pulsé 120 BPM |
| 13,0 – 20,0 s | **3 · La conduite** | Ville moderne illuminée, chaussée mouillée. Travelling à ras du sol, plan latéral en voiture travelling, passage sous des néons, traînées lumineuses. | 13,8 s : « BIEN PLUS QU'UNE VOITURE. »<br>15,6 s : « UNE EXPÉRIENCE. » | Rythmique pleine, montée en régime, montée de tension |
| 20,0 – 27,0 s | **4 · La révélation** | La RS3 ralentit et s'arrête devant un bâtiment contemporain luxueux (façade à lames lumineuses). Dernier arc de caméra, fin sur un **trois quarts avant** spectaculaire. | 22,0 s : « AUDI RS3 2025 »<br>23,0 s : « DISPONIBLE À LA LOCATION »<br>24,0 s : « RÉSERVEZ VOTRE EXPÉRIENCE DÈS MAINTENANT. » | Gros impact à 20 s, accord ample, impact final à 22 s, fondu |

Fondus enchaînés de 0,3 s entre les scènes, fondu au noir de 26,3 à 27 s.
Zones de sécurité 9:16 respectées : textes entre 11 % et 88 % de la hauteur, hors des interfaces TikTok et Reels.

---

## 2. Fiche de référence véhicule (à coller au début de CHAQUE prompt)

Le risque majeur avec l'IA, c'est que la voiture change d'un plan à l'autre. Pour l'éviter :

1. **Fournissez une image de référence** (une photo de *votre* RS3 de location, de trois quarts avant) à chaque génération, en mode *image-to-video* ou *reference / ingredients*.
2. Collez **exactement** ce bloc en tête de chaque prompt :

```
VEHICLE (identical in every shot, do not alter): 2025 Audi RS3 Sportback (8Y facelift), 5-door compact hatchback,
solid Glacier White paint, gloss-black RS honeycomb single-frame grille, gloss-black Audi rings,
Matrix LED headlights with sharp angular DRL signature, large lower air intakes with vertical blades,
19-inch 10-spoke Y-design wheels in matte bronze/gloss black, red brake calipers, wide flared wheel arches,
black side mirrors, black roof rails, RS rear diffuser with two large oval tailpipes, RS3 badge.
Exact factory proportions, correct number of doors (5), no modifications, no body kit, no other cars in focus.
```

3. **Prompt négatif** commun :

```
deformed car, warped body panels, extra wheels, wrong logo, melted text, distorted rings, changing car color,
different car model, sedan, 3-door, cartoon, CGI look, plastic reflections, oversaturated, low resolution,
flicker, morphing, watermark, people, license plate text
```

---

## 3. Prompts par plan (anglais, langue la mieux comprise par les générateurs)

Générer en **9:16, 1080p minimum (4K si disponible), 24 ou 30 i/s, 5 à 8 s par plan**. Nommez les fichiers comme indiqué.

### `scene1_reveil.mp4` (6,3 s)
```
[VEHICLE block] Cinematic luxury car commercial. Total darkness in a minimalist concrete underground garage at night.
The car's LED daytime running lights switch on sequentially from the center outward, then the Matrix LED headlights
fade up, casting cool white light and a mirror reflection on polished dark concrete. Extremely slow dolly-in toward the
front of the car, low angle, shallow depth of field. Soft blue rim light gradually reveals the glossy white bodywork,
realistic reflections, subtle haze in the air. Anamorphic lens, film grain, moody high-contrast grade, ARRI Alexa look.
Vertical 9:16 framing, car centered in the lower half.
```

### `scene2_design.mp4` (7,3 s), à monter à partir de 3 à 4 micro-plans si besoin
```
[VEHICLE block] Cinematic detail shots in a dark studio with large overhead softbox and moving light strips.
Macro close-ups: gloss-black RS honeycomb grille and Audi rings, the angular LED headlight signature, the 19-inch wheel
spinning slowly with red brake caliper, the RS3 badge, the rear diffuser and oval tailpipes.
Smooth motion-control camera orbit around the car, light reflections gliding across the white paint,
razor-sharp focus pulls, premium automotive advertising, photorealistic, vertical 9:16.
```

### `scene3_conduite.mp4` (7,3 s)
```
[VEHICLE block] The car drives fast through a modern city at night after rain, glowing glass towers, neon reflections
on wet asphalt. Shot list: ultra-low tracking shot at ground level following the front wheel; side tracking shot from
a camera car at matching speed with background motion blur and light streaks; car passes under a tunnel of LED lights.
Dynamic but stable gimbal movement, motion blur on wheels, realistic physics, photorealistic, cinematic grade
teal and amber, vertical 9:16.
```

### `scene4_revelation.mp4` (7,2 s)
```
[VEHICLE block] The car slows down and stops in front of a luxurious modern building with a facade of warm vertical
light slats and large glass panes, wet reflective forecourt at night. The camera performs a slow final arc around
the car and ends on a spectacular low front three-quarter view, headlights on, perfectly still, hero shot.
Elegant warm and cool lighting, realistic reflections on the white paint, anamorphic flare, photorealistic, vertical 9:16.
Leave clean dark space in the top 20% and bottom 18% of the frame for titles.
```

**Conseils qualité :**
- Générez 3 à 5 variantes par plan et gardez celle où la voiture reste **strictement identique** (calandre, jantes, nombre de portes).
- Vérifiez les anneaux et le badge image par image ; écartez tout plan où ils se déforment.
- Pour la scène 2, découpez plutôt 4 plans de 1,8 s : c'est plus nerveux, et la voiture a moins le temps de dériver.
- Ne demandez **jamais** de texte au générateur : toute la typographie est ajoutée par `render.py`, avec une orthographe garantie.

---

## 4. Direction artistique

- **Typographie :** Inter Display (licence SIL OFL, fournie dans `fonts/`). Capitales, grand interlettrage, légère ombre portée pour rester lisible sur la carrosserie blanche. Apparition en fondu avec une légère montée, filet rouge sous les titres du modèle.
- **Étalonnage appliqué aux rushes :** contraste +4 %, saturation −4 %, vignettage léger.
- **Musique :** composition originale libre de droits (synthèse procédurale, `music.py`), 120 BPM en la mineur, −14 LUFS (norme des réseaux sociaux), crête à −1 dBFS. Les impacts tombent exactement sur les coupes.

---

## 5. Production

```bash
pip install numpy pillow scipy        # + ffmpeg installé
python3 music.py output/musique_rs3.wav      # (automatique sinon)
python3 render.py animatic                   # animatique 4K de référence
python3 render.py final --rushes rushes      # PUBLICITÉ FINALE 4K
python3 render.py final --rushes rushes --scale 0.5   # aperçu rapide 1080p
python3 render.py photos                     # PUB À PARTIR DE VOS PHOTOS (dossier photos/)
python3 render.py overlay --scale 0.5        # habillage typo transparent (.mov) pour Premiere / DaVinci / CapCut
```

Les textes et le minutage se modifient dans `timeline.py`.

## 6. Mode photos (`photos.py`)

Anime 6 photos du véhicule placées dans `photos/` (non versionnées, car le dépôt est public) :
`face_avant.jpg`, `trois_quarts_proche.jpg`, `trois_quarts_large.jpg`, `poste_conduite.jpg`,
`interieur_porte_ouverte.jpg`, `interieur_ambiance.jpg`.
Effets : allumage des feux par seuil de luminance (scène 1), travellings et zooms lents, reflets studio,
éclats anamorphiques sur les phares, traînées de vitesse et tremblé caméra (scène 3), flashs calés sur la musique.
Le découpage plan par plan (recadrage, zoom, effets) se règle dans la liste `SHOTS`.

## 7. Mentions légales

Audi, RS3 et les anneaux sont des marques d'AUDI AG. Leur emploi ici se limite à désigner le véhicule proposé à la location.
N'utilisez pas le logo officiel en signature, ni de formulation qui laisserait croire à une campagne officielle Audi.
Ajoutez de préférence le nom et le logo de **votre agence de location** sur le carton final (ligne à ajouter dans `timeline.py`).
