# yonelbi-data

Data file for the Yonelbi app.

## Règle B — compatibilité avec les anciennes versions de l'app

Des personnes gardent d'anciennes versions de Yonelbi. Dans tous les fichiers de ce dépôt :

- ne jamais **renommer** ni **supprimer** un champ existant, ne jamais changer son **type** (texte, nombre, liste…) ;
- seulement **ajouter** des champs (ou un nouveau fichier) ;
- si un changement incompatible est vraiment nécessaire : créer une nouvelle version (ex. `schemaVersion: 2` ou `prix-v2.json`) **et** garder l'ancien fichier à jour ;
- l'app ignore les champs qu'elle ne connaît pas, et ne plante pas si un champ manque.

Exemple : les fiches bagages du build 6 sont dans `voyage.json` › `compagnies_v2` ; l'ancienne liste `compagnies` reste pour les builds 5 et moins.

## config.json — réglages généraux de l'app (build 6 et plus)

| Champ | Rôle |
|---|---|
| `version_min_conseillee`, `build_min_conseille` | En dessous, l'app affiche « Une mise à jour est disponible ». |
| `app_publiee` | `false` tant que l'app n'est pas sur l'App Store (« Noter Yonelbi » affiche alors un message). Passer à `true` le jour de la publication. |
| `app_store_url` | Page App Store (avis, partage). |
| `lien_partage`, `message_partage`, `message_partage_en` | « Partager Yonelbi » sur WhatsApp. `{lien}` est remplacé par le lien. |
| `confidentialite_url(_en)`, `support_url(_en)` | Liens « Politique de confidentialité » et « Aide et support » des Réglages. |
| `signaler_prix_url` | Formulaire Tally « Signaler un prix incorrect ». Vide : l'app ouvre un e-mail prérempli. Champs ajoutés au lien : `service`, `pays`, `montant_usd`, `recu_fcfa`, `taux`, `frais_usd`, `verifie`. |
| `mentions` | Textes légaux (comparateur, lien partenaire, logos, prix non vérifié), en français et `_en`. |

## prix.json — champs ajoutés au build 6

- `checkedAt` (à côté de `checkedOn`, gardé) : heure de la vérification, format ISO avec fuseau, ex. `"2026-12-13T12:23:00-05:00"`. L'app affiche « Prix vérifiés aujourd'hui à 12 h 23 » et un badge « à vérifier » après 24 h.
- Par service : `source` = `"auto"` (vérification automatique) ou `"manuel"` (relevé à la main) ; `manualCheckedOn` (`"AAAA-MM-JJ"`) pour un relevé manuel → « Vérifié manuellement le … ».
- Un service avec `rate: 0` (et `paused: false`) est affiché « sans prix » : nom + lien vers son site + « Prix non vérifié par Yonelbi », hors classement. C'est le cas de Remitly et Ria tant qu'aucun relevé manuel n'est fait. **Si Remitly ou Ria demande le retrait de ses prix : remettre `rate: 0` immédiatement.**

## Autres champs ajoutés au build 6

- `retraits.json` › `operateurs_par_pays` : moyens de réception proposés par pays (Sénégal : Wave, Orange ; Côte d'Ivoire : Wave, Orange, MTN, Moov).
- `villes.json` : `nom_en` des villes ; pour les restaurants `pays`, `notre_selection`, `plats(_en)`, `autres_adresses`, `prix_moyen`, `horaires`, `note`, `menu`, `instagram`.
- `colis.json` : `telephones` (plusieurs numéros), `description_en`.
- `voyage.json` : `compagnies_v2` (ordre d'affichage fixe ; `a_confirmer: true` = cachée), `vols_recherche_url`, `vols_recherche_partenaire`, `logos_note(_en)`.

## Champs ajoutés au build 7

- `config.json` : `telemetrydeck_app_id`, `telemetrydeck_namespace` — compteur de clics anonyme des restaurants (TelemetryDeck). Vides = rien n'est envoyé.
- `demarches.json` (lu par l'app à partir du build 7, Voyage › Consulat et Papiers) : `onglet.mention(_en)` (« non affilié ») ; `contacts` › `source` ; `demarches` › `documents(_en)` (listes), `frais(_en)` (vide = « vérifiez auprès du consulat »), `source`. Sources officielles uniquement.
- `villes.json` : catégorie `"epicerie"` pour Sondel › Épiceries (les builds 6 et moins l'ignorent). Le brouillon des épiceries est dans le dépôt privé `afqisllc/yonelbi-prive` (`brouillons/epiceries.json`) : ne copier ici que les épiceries confirmées par Mansour.

## Ghana et Nigeria (section 131)
- `corridors.json` › `ouvert_des_build` : ouvre le corridor (et montre son pays) seulement dans les versions de l'app à partir de ce build. Les versions plus anciennes lisent `ouvert: false`.
- `retraits.json` › `sans_mobile_money` : `true` quand le service livre en banque ou en espèces, pas sur un portefeuille mobile.
- `villes.json` › `latitude`, `longitude` : centre de la ville, pour « Près de moi » (calcul sur le téléphone) ; sans ces champs, la ville n'est pas proposée. `fuseau_utc` : heure d'hiver de la ville (-5 New York, -6 Chicago). Les anciennes versions ignorent ces champs.
- `retraits.json`, Nigeria : `opay`, `palmpay`, `moniepoint` seulement pour un service dont le site officiel les nomme (relevé du 27 déc. 2026).
- `actu.json` › `communautes` (facultatif) : liste de pays (`["GH"]`) pour les filtres d'événements.
- `config.json` › `logement_villes` : villes où l'on peut publier un logement.
- `lieux_culte.json` : églises et mosquées confirmées par leur site officiel. `site` et `verifie_le` obligatoires, sinon le lieu n'est pas affiché. Ordre alphabétique : ni classement, ni partenaire, ni commentaire.

## Guinée, Mali, « Autre pays » et Sondel vivant (sections 134 et 135)
- `corridors.json` › `pays` › `fete_nationale` (facultatif) : `{ jour: "10-02", titre, titre_en, texte, texte_en, source, verifie_le }`. Montrée dans Sondel à ceux qui ont choisi ce pays ; revient seule chaque année.
- `prix.json`, Guinée et Mali : `rate: 0` = service confirmé, prix à relever. `paused: true` = service non affiché (Remitly, Ria, et Taptap Send tant que son site ne confirme pas États-Unis → Guinée ou Mali).
- `retraits.json` › `operateurs_par_pays` : `cash` = filtre « Espèces ».
- `config.json` › `je_suis_la_actif`, `populaire_actif`, `autre_pays_actif` : `false` éteint la fonction. Absents = allumés.
- `config.json` › `formulaires_guinee_mali` : `true` affiche la Guinée et le Mali dans les formulaires. À allumer seulement APRÈS la mise à jour du serveur. Absent = éteint.
- `voyage.json` › `destinations_bientot` : villes sans informations officielles vérifiées (« Bientôt pour … »). Pour ouvrir une ville, l'ajouter dans `destinations`.
