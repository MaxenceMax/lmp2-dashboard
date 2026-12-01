# Importer le dashboard dans SimHub

À faire sur le PC Windows, SimHub installé.

## 1. Récupérer le fichier

Dans le dépôt à jour (`git pull` sur `develop`), le fichier à importer est
`dash-max-lmp2.simhubdash`, à la racine.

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
3. Choisir `dash-max-lmp2` et passer l'iPhone en paysage.

## 4. Vérifier en piste (page TYRES)

Ces points n'ont pas pu être testés sans SimHub :

- [ ] **Usure** : des pneus neufs affichent environ **100 %**. S'ils affichent 0 %, la valeur
      est inversée (formule `mWear` à corriger).
- [ ] **Jauge** : elle se remplit **par le bas** et baisse avec l'usure. Si elle part du haut,
      inverser son alignement.
- [ ] **Couleurs** : vert au-dessus de 60 %, jaune puis rouge en dessous de 30 %.
- [ ] **Pression** : la valeur s'affiche en petit à côté de PRESS, dans l'unité choisie dans SimHub.
- [ ] **Croix** : bien centrée entre les quatre roues, rien ne touche les lignes.

Noter ce qui ne va pas (une photo de l'iPhone aide) pour corriger depuis le Mac.
