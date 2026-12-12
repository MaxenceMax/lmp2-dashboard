# Importer le dashboard dans SimHub

À faire sur le PC Windows, SimHub installé.

## 1. Récupérer le fichier

Dans le dépôt à jour (`git pull` sur `develop`), deux fichiers sont à la racine :

- `dash-max-lmp2.simhubdash` : pour l'**iPhone 17** ;
- `dash-max-lmp2-a55.simhubdash` : pour le **Galaxy A55**, en pleine largeur.

Importer les deux : ils apparaissent comme deux dashboards distincts dans SimHub.

## 2. Importer

1. Ouvrir SimHub, puis **Dash Studio**.
2. Cliquer sur **Import dashboard** et choisir `dash-max-lmp2.simhubdash`.
   Un double-clic sur le fichier dans l'explorateur fait la même chose.
3. Si SimHub signale que le dashboard existe déjà, accepter de le remplacer.

La police Oxanium est incluse dans l'archive : rien à installer à part.

## 3. Afficher sur l'iPhone

1. PC et iPhone sur le même réseau Wi-Fi.
2. Sur l'iPhone, ouvrir Safari à l'adresse `http://<IP du PC>:8888`
   (l'adresse exacte est indiquée par SimHub, rubrique accès web / appareils distants).
3. Choisir le dashboard de l'appareil : `dash-max-lmp2` sur l'iPhone, `dash-max-lmp2-a55` sur le
   Galaxy A55. Passer le téléphone en paysage.
4. Sur le A55, si la barre d'adresse de Chrome reste visible, la variante n'occupe plus toute la
   hauteur : passer Chrome en plein écran (par exemple « Ajouter à l'écran d'accueil », puis lancer
   depuis l'icône).

## 4. Vérifier en piste (page TYRES)

Ces points n'ont pas pu être testés sans SimHub :

- [ ] **Usure** : des pneus neufs affichent environ **100 %**. S'ils affichent 0 %, la valeur
      est inversée (formule `mWear` à corriger).
- [ ] **Jauge** : elle se remplit **par le bas** et baisse avec l'usure. Si elle part du haut,
      inverser son alignement.
- [ ] **Couleurs** : vert au-dessus de 60 %, jaune puis rouge en dessous de 30 %.
- [ ] **Pression** : la valeur s'affiche en petit à côté de PRESS, dans l'unité choisie dans SimHub.
- [ ] **Croix** : bien centrée entre les quatre roues, rien ne touche les lignes.

## 5. Vérifier l'écran d'accueil et le démarrage

- [ ] **Contact coupé** : LMP2, le circuit, la séance et les températures, PRESS IGNITION qui clignote.
- [ ] **Contact mis** : LED et rampe s'allument un court instant (auto-test), puis PRESS START.
- [ ] **Démarrage** : la rampe et les LED montent, flashent deux fois, puis l'écran s'ouvre en deux
      sur le dashboard. Si rien ne bouge, l'animation en JavaScript n'est pas prise en compte.
- [ ] **Fluidité** : l'animation ne saccade pas sur l'iPhone (sinon, réduire le nombre de lamelles
      dans `scripts/ecran_accueil.py`).
- [ ] **Régime moteur** : l'écran PRESS START disparaît bien moteur lancé (seuil de 300 tr/min).

## 6. Vérifier en hypercar

- [ ] **En LMP2 ou GT3** : la page principale de droite ne change pas (FUEL MARGIN, OIL, WATER).
- [ ] **En hypercar hybride** : BATTERY remplace FUEL MARGIN, avec la charge en % et la jauge, et
      MARGIN remplace OIL / WATER.
- [ ] **Badge** : DEPLOY (vert) à l'accélération, REGEN (bleu) au freinage, IDLE sinon.
- [ ] **Charge** : le pourcentage suit celui affiché par le jeu.
- [ ] Si rien ne bascule en hypercar, noter le nom de la catégorie affiché par SimHub (propriété
      `CarClass`) : la détection cherche « hyper » dans ce nom.

Noter ce qui ne va pas (une photo de l'iPhone aide) pour corriger depuis le Mac.
