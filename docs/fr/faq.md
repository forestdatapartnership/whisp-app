# FAQ Whisp

## Premiers pas

### Où trouver une démonstration ?

Une courte vidéo de démonstration est disponible sur YouTube : [Open Foris Whisp - Demo](https://youtu.be/S_FGZk9ovrc)

### Whisp est-il gratuit, et ai-je besoin d'un accord formel avec la FAO ?

Oui. Whisp est gratuit et open source, y compris l'application et l'API Whisp ainsi que l'extension QGIS. Whisp est publié sous [licence MIT](./legal/license), qui autorise l'usage commercial. L'utilisation de l'API est régie par nos [conditions d'utilisation](./legal/terms-of-service). La mention de Whisp est appréciée, mais la licence ne l'exige pas actuellement ; cela pourrait changer à l'avenir.

Les couches de données utilisées dans l'analyse peuvent provenir de fournisseurs tiers, chacun ayant ses propres conditions. Elles sont répertoriées, avec leurs sources, dans la [description des couches](https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md) ; veuillez consulter les conditions de chaque fournisseur concernant l'usage commercial et l'attribution.

En général, votre organisation **n'a pas besoin d'un accord formel** avec la FAO pour intégrer Whisp.

Whisp est conçu comme un élément d'une **infrastructure publique numérique** afin d'être hautement interopérable, ce qui permet à tout utilisateur d'appeler son API depuis son propre logiciel.

Si les politiques internes de votre organisation exigent un document formel spécifique, contactez l'équipe Whisp via le [formulaire](https://docs.google.com/forms/d/e/1FAIpQLSfzYtZtlgNESkYGohDUcd-qu2xSL8Eth5UjxeVPo8BEgdaVDQ/viewform) pour discuter de vos besoins.

### Ai-je besoin d'un compte Google Earth Engine (GEE) ?

Non, un compte GEE **n'est pas nécessaire** pour utiliser l'application et l'API Whisp ou l'extension QGIS. En revanche, vous devrez utiliser vos propres identifiants GEE si vous exécutez des analyses avec les [notebooks Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks).

Si vous avez un compte GEE, y compris un compte commercial, vous pouvez faire exécuter vos analyses par l'API Whisp sur ce compte en envoyant vos identifiants GEE dans les en-têtes de la requête. Consultez la [documentation de l'API](/api/docs) pour en savoir plus.

### Quels sont les avantages de Whisp par rapport à d'autres outils ?

Whisp est gratuit et open source. Il combine plusieurs jeux de données au lieu de s'appuyer sur une source unique, selon une approche de « convergence des preuves » pour évaluer le risque de non-conformité. La méthodologie, le code (disponible sur GitHub) et les jeux de données d'entrée sont transparents et publics. Les utilisateurs peuvent adapter l'API Whisp à leurs besoins et contribuer à son amélioration. Whisp soutient également la collaboration avec les pays pour intégrer des jeux de données nationaux.

## Données d'entrée et traitement

### Quels types de géométries Whisp peut-il traiter ? Quel format est requis ?

Whisp accepte des géométries de polygones et de points au format GeoJSON ou WKT, ou sous forme de GeoID. L'application web permet aussi de dessiner des géométries et accepte le WKT dans un fichier `.txt`.

### Les entités multiparties sont-elles acceptées dans mes données d'entrée ?

Les entités MultiPoint sont divisées en une ligne par point. Un MultiPolygon est analysé comme une seule parcelle (une ligne), mais chacune de ses parties compte dans la limite de géométries.

Pour éviter des résultats inattendus, nous recommandons de diviser les entités multiparties en parties simples avant d'utiliser Whisp. Des outils comme GeoRoots peuvent vous aider à préparer et nettoyer vos données : [https://georoots.eu/](https://georoots.eu/)

### Quelle projection mes données d'entrée doivent-elles utiliser ?

L'application web et l'API n'acceptent que l'EPSG:4326 et rejettent les autres systèmes de coordonnées ; convertissez donc vos données en EPSG:4326 avant de les importer. Le package Python reprojette les fichiers qui déclarent un autre système de coordonnées.

### Puis-je conserver les attributs de mes données d'entrée (p. ex. colonnes ou propriétés) dans les résultats ?

La conservation des attributs d'entrée dans l'API est en cours de développement. En attendant, cette fonctionnalité est disponible dans l'extension QGIS.

Remarque : en présence d'entités MultiPoint, les identifiants uniques de vos données d'entrée peuvent ne plus être uniques après le traitement.

### Quelles sont les limites d'utilisation de l'API Whisp ?

Whisp applique des limites de capacité pour garantir un accès rapide et équitable à tous les utilisateurs :

- Chaque compte peut exécuter un nombre limité d'analyses simultanément.
- Chaque clé d'API peut envoyer un nombre limité de requêtes par minute.
- Le nombre de géométries par requête et les délais d'expiration diffèrent entre le mode synchrone (`async=false`) et le mode asynchrone (`async=true`).
- La taille des requêtes et la superficie des parcelles sont également limitées.
- Les valeurs actuelles sont publiées sur [/api/config](/api/config).

*Remarque : si vous utilisez les notebooks Python de Whisp avec votre propre compte Google Earth Engine, aucune limite fixe de géométries ne s'applique.*

### Comment traiter des jeux de données qui dépassent la limite de géométries par requête ?

Vous pouvez diviser les grands jeux de données en lots plus petits, chacun dans la limite de géométries indiquée sur [/api/config](/api/config), et les soumettre les uns après les autres avec l'application web Whisp ou un client d'API comme Postman.

Pour de très grands jeux de données traités régulièrement, nous vous recommandons de contacter l'équipe Whisp pour étudier les options possibles, notamment un accompagnement à la prise en main des [notebooks Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks), qui n'ont pas de limite fixe de géométries et fonctionnent avec vos propres identifiants Google Earth Engine.

### Pourquoi mon analyse prend-elle plus de temps, et comment l'accélérer ?

Aux heures de pointe, les files d'attente publiques partagées peuvent ralentir le traitement. Vous pouvez contourner la file partagée en transmettant vos identifiants Google Earth Engine dans les en-têtes de la requête, ce qui oriente votre analyse vers une file moins encombrée (détails dans la [documentation de l'API](/api/docs)).

### Comment Whisp garantit-il des résultats fiables lorsque les couches d'entrée ont des résolutions différentes ?

Whisp échantillonne toutes les couches à une résolution de 10 m, celle des jeux de données les plus fins de la pile (pixels de 10 m × 10 m). Cela se fait à la volée lors de l'étape de statistiques zonales dans GEE, en fixant le paramètre scale à 10 dans reduceRegions. Les couches de résolution plus faible (p. ex. Hansen, à 30 m) sont lues à chaque point d'échantillonnage de 10 m, de sorte que leurs valeurs de pixel se répètent dans les cellules correspondantes.

Il y aura bien sûr de petites différences par rapport à l'utilisation de chaque couche à sa résolution native, mais elles sont généralement négligeables (< 1 %). C'est un compromis en faveur de la rapidité et des performances. N'hésitez pas à nous faire part de vos commentaires si cette approche ne convient pas à votre cas d'utilisation.

## Intégration et personnalisation

### Puis-je utiliser Whisp dans d'autres logiciels SIG ?

Whisp peut être utilisé directement dans QGIS grâce à son [extension QGIS](https://github.com/forestdatapartnership/whisp-plugin). Vous pouvez aussi importer les résultats en GeoJSON, sous forme de points à partir des centroïdes, ou sous forme de parcelles à partir des attributs de géométrie de la sortie.

### Comment modifier le code de Whisp ?

Le code de Whisp est open source, et tous ses composants peuvent être modifiés. Leurs dépôts sont listés sous GitHub, dans la section Ressources.

### Puis-je ajouter mes propres données à Whisp ?

Oui. Vous pouvez demander l'inclusion de nouveaux jeux de données ou intégrer vos propres données avec les notebooks Python. Pour en savoir plus, consultez la documentation GitHub (« adding data to Whisp ») [ici](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_add_data).

### Comment pouvons-nous adapter l'arbre de décision de Whisp ?

Vous pouvez personnaliser les jeux de données sources et l'arbre de décision avec les [notebooks Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks). Vous pouvez aussi mettre en œuvre votre propre arbre de décision avec de simples fichiers Excel à partir des statistiques zonales de Whisp. Proposez vos améliorations via les [issues GitHub](https://github.com/forestdatapartnership/whisp/issues).

### Comment intégrer Whisp dans mon outil ? (API)

Whisp fournit une API REST qui accepte des géométries au format GeoJSON, WKT ou GeoID et renvoie des indicateurs de risque par entité. La documentation interactive complète de l'API est disponible sur [/api/docs](/api/docs).

Pour commencer :

- Obtenez une clé d'API : connectez-vous, ouvrez **Clés d'API** dans le menu utilisateur et cliquez sur **Régénérer** (ou **Générer une clé** si vous n'en avez pas encore). Copiez-la immédiatement, car elle ne s'affiche qu'une seule fois, et incluez-la comme `X-API-KEY` dans l'en-tête de chaque requête
- Choisissez votre format d'entrée : soumettez les géométries sous forme de FeatureCollection GeoJSON via `POST /api/submit/geojson`, de chaîne WKT via `POST /api/submit/wkt` ou de GeoID via `POST /api/submit/geo-ids`
- Choisissez votre mode de traitement : définissez `async=true` dans analysisOptions pour un traitement en arrière-plan (recommandé pour les lots importants et les charges de production), ou `async=false` pour une réponse immédiate
- Récupérez les résultats : pour les requêtes asynchrones, utilisez le jeton et la statusUrl renvoyés dans la réponse pour suivre l'avancement via `GET /api/status/{token}` jusqu'à ce que le statut soit analysis_completed

Des limites de débit par défaut s'appliquent par clé d'API ; contactez l'équipe Whisp si votre cas d'utilisation nécessite des limites plus élevées. Le code source est ouvert et peut être auto-hébergé avec vos propres identifiants Google Earth Engine.

### Puis-je relier Whisp à des données cadastrales ?

Oui, indirectement. Whisp ne se connecte pas directement aux systèmes cadastraux, mais vous pouvez relier vos données cadastrales aux résultats de Whisp grâce au champ `externalIdColumn` d'analysisOptions, qui indique la propriété de votre GeoJSON contenant l'identifiant de la parcelle cadastrale. Whisp inclura cet identifiant dans les résultats, ce qui vous permettra de joindre directement les résultats de l'analyse de risque à vos registres cadastraux.

### Puis-je utiliser des images de drone à haute résolution ou des cartes foncières locales comme couche personnalisée pour mon évaluation des risques ?

Oui. Vous pouvez inclure des couches spatiales personnalisées (images de drone, cartes foncières ou tout autre jeu de données matriciel) avec la pile Whisp et modifier les arbres de décision dans les notebooks pour produire une analyse de risque personnalisée. La couche doit être importée dans GEE comme ressource d'image GeoTIFF et mise en forme comme couche binaire (valeurs de pixel 0 ou 1, où 1 indique la présence de l'élément). Il vous faudra aussi un projet GEE Cloud (enregistré pour un usage commercial s'il sert à la conformité aux réglementations commerciales) et une certaine expérience de Python et de GEE.

Nous étendons cette souplesse à l'application web et à l'API afin de réduire les obstacles à l'avenir.

### Existe-t-il un moyen de savoir si les résultats de Whisp proviennent de l'analyse standard de la FAO ou d'une version modifiée de son code, puisqu'il s'agit d'une solution open source ?

Actuellement, la seule façon d'exécuter une analyse Whisp modifiée passe par les notebooks, et la sortie ne comporte aucun indicateur précisant si l'analyse est standard ou personnalisée. À mesure que la possibilité de modification sera étendue à l'application web et à l'API, nous prévoyons d'ajouter une colonne indicatrice (ou un équivalent) pour que le statut standard ou personnalisé soit visible dans la sortie. Il n'est pas possible d'exclure toute falsification des résultats, du moins pas avec les formats de données ouverts et largement utilisés dans Whisp. Toutefois, une partie tierce qui vérifierait les résultats pourrait relancer une analyse standard et voir si les résultats sont identiques.

## Sécurité et confidentialité des données

### Mes données sont-elles en sécurité ?

Oui. Whisp utilise l'authentification unique (SSO) de la FAO, de sorte que Whisp ne stocke jamais votre mot de passe SSO. Les jetons JWT sont stockés dans des cookies HttpOnly, Secure et SameSite=Strict, l'API applique une limitation du débit, et aucun cookie de suivi ou publicitaire n'est utilisé.

Les géométries sont stockées temporairement sur le système de fichiers du serveur, mais ne sont pas conservées de façon permanente. Les fichiers temporaires sont supprimés automatiquement, conformément à l'[Avis relatif à la protection et à la confidentialité des données](https://www.fao.org/contact-us/data-protection-and-privacy/fr/) de la FAO, et sont nommés par un identifiant aléatoire (UUID). Google Earth Engine (GEE) ne reçoit que les coordonnées des géométries et les paramètres techniques (p. ex. nationalCodes, unitType), jamais les identifiants d'utilisateur, les adresses e-mail, les adresses IP ni les clés d'API. GEE agit uniquement comme moteur de calcul et ne stocke aucune donnée personnelle des utilisateurs de WHISP. L'analyse géospatiale s'exécute entièrement côté serveur, et l'interface ne communique pas directement avec Google Earth Engine (GEE). Votre navigateur charge les fonds de carte directement depuis Google, CARTO et OpenStreetMap, qui reçoivent votre adresse IP et la zone de la carte que vous consultez. Pour en savoir plus, consultez [Séparation des données GEE](./legal/gee-data-separation).

### Mes appels à l'API sont-ils enregistrés d'une manière ou d'une autre ?

Oui, mais seules des métadonnées opérationnelles sont enregistrées. Chaque requête crée un enregistrement de tâche contenant :

- Le type de requête (`ui` ou `api`)
- Votre compte et la clé d'API utilisée
- L'adresse IP
- La version de l'API et le point de terminaison
- Les options d'analyse
- Le nombre d'entités, les superficies et le nombre de sommets, le statut du traitement et les messages d'erreur
- Les horodatages

Vos géométries ne sont pas enregistrées dans la base de données. Les adresses IP sont automatiquement anonymisées (effacées) après une période de conservation configurable, conformément à l'[Avis relatif à la protection et à la confidentialité des données](https://www.fao.org/contact-us/data-protection-and-privacy/fr/) de la FAO. Les journaux de l'application enregistrent les requêtes en échec (adresse IP, méthode, chemin et code de statut) et chaque analyse avec les identifiants de la tâche, du compte et de la clé d'API, à des fins de débogage et de sécurité, et sont conservés pendant une durée limitée.

## Résultats, jeux de données et évaluation des risques

### Où trouver les colonnes de sortie et les jeux de données utilisés dans l'analyse ?

Les colonnes de sortie, leurs jeux de données sources et les champs utilisés par les arbres de décision des risques sont décrits champ par champ dans les [champs de résultats](./docs/reference/result-fields). Les descriptions des jeux de données et les étapes de prétraitement figurent dans la [description des couches](https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md), qui répertorie aussi les jeux de données de la configuration par défaut. Dans l'application Whisp, ouvrez **Sélectionner les champs** et choisissez **Risque uniquement** pour n'afficher que les champs utilisés par les arbres de décision.

### Comment interpréter le fichier CSV de sortie (p. ex. les risques pcrop, acrop et timber) ?

Le [fichier README](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_datasets) sur GitHub explique comment interpréter les champs de sortie et les classifications de risque.

### Ai-je besoin d'une licence pour utiliser Power BI ou Tableau ?

**Non, vous n'avez pas besoin de licence ; les deux proposent des versions gratuites, mais avec des restrictions différentes en matière de confidentialité des données et de partage :**

- **Power BI :** le logiciel peut être téléchargé et utilisé gratuitement ; vous pouvez créer des rapports et des tableaux de bord et partager le fichier Power BI avec n'importe qui. Il vous faut toutefois une licence payante pour partager des rapports interactifs en ligne de façon sécurisée ou publique, ou via SharePoint par exemple.
- **Tableau Public :** le logiciel peut être téléchargé et utilisé gratuitement, en ligne ou localement sur votre ordinateur, mais il est conçu pour publier automatiquement votre travail en ligne, de sorte que n'importe qui peut voir votre tableau de bord. Vous pouvez empêcher le téléchargement des données brutes, mais la visualisation reste publique. Pour garder vos données privées, vous devez acheter une licence.
- **Tableau Desktop Free Edition :** le logiciel peut être téléchargé et utilisé gratuitement, et vous pouvez créer un nombre illimité de visualisations sur votre ordinateur, sans possibilité de les partager.

**En résumé :** pour des données privées, utilisez Power BI gratuit ou Tableau Desktop Free Edition en local. Pour des données publiques ou un partage en ligne, utilisez Tableau Public ou un abonnement payant à Power BI.

### Les résultats de l'évaluation des risques changeront-ils au fil des mises à jour des jeux de données de Whisp ?

Oui. Les résultats peuvent changer à mesure que les jeux de données sous-jacents sont mis à jour ou améliorés. Cela contribue à maintenir les évaluations aussi précises et à jour que possible.

### Qu'est-ce que Whisp Map ?

Whisp Map est l'interface cartographique web interactive d'Open Foris Whisp. Elle permet de visualiser, d'explorer et d'analyser des informations à l'échelle de la parcelle et les résultats de l'évaluation des risques directement sur une carte, à l'aide de nombreux jeux de données géospatiales sur les forêts, l'utilisation des terres, les produits de base et la déforestation. [Accéder à Whisp Map](https://whisp.earthmap.org/?map=%7B%22center%22%3A%7B%22lat%22%3A7%2C%22lng%22%3A4%7D%2C%22zoom%22%3A3%2C%22mapType%22%3A%22satellite%22%7D)

### Existe-t-il un moyen d'expliquer les classifications de risque de Whisp, comme « risque élevé », aux agriculteurs sur le terrain ?

Oui. Whisp Map intègre déjà une fonction bêta d'explication assistée par l'IA, conçue pour aider les utilisateurs à mieux comprendre les classifications de risque dans un langage simple et accessible. La solution continue d'être développée pour fournir des explications contextuelles plus claires des risques identifiés et des jeux de données qui contribuent à l'évaluation.

### Les résultats de l'évaluation des risques sont-ils disponibles par produit de base ?

| Colonne d'évaluation des risques | Produit de base | Description |
|---|---|---|
| `risk_pcrop` | Café, cacao, caoutchouc, palmier à huile | Risque de déforestation lié aux cultures pérennes |
| `risk_acrop` | Soja | Risque de déforestation lié aux cultures annuelles |
| `risk_cattle` | Bovins | Risque de déforestation lié à l'élevage bovin (bientôt disponible) |
| `risk_timber` | Bois | Risque de déforestation et de dégradation lié au bois |

Vous pouvez analyser plusieurs produits de base ensemble puis sélectionner la colonne de risque de chacun, ou filtrer les résultats par produit de base selon vos besoins.

### Quelle est exactement la différence entre un résultat « risque élevé » et un résultat « informations complémentaires requises » dans le tableau de bord ?

En bref, la différence tient à la présence de preuves de perte de couvert arboré après 2020. La version longue apporte un peu de contexte :

**« Risque élevé »** signifie qu'il existe des preuves de perte de couvert arboré sur la parcelle après fin 2020, ce qui est compatible avec une déforestation au sens de réglementations comme le RDUE.

Une parcelle obtient un **« risque faible »** par l'une de trois voies : absence de couvert arboré fin 2020, détection d'une production agricole fin 2020 par un jeu de données sur les produits de base, ou (PCrop uniquement) perturbation antérieure à 2020 suggérant que la plantation a été établie avant la date butoir.

**« Informations complémentaires requises »** correspond aux cas où aucune de ces conditions n'est remplie : couvert arboré présent, aucun produit de base détecté, aucune perturbation ni avant ni après 2020. La parcelle peut être un système agroforestier légitime (reconnu comme non forestier au sens du RDUE, par exemple), une forêt naturelle ou un défrichement non détecté. Il s'agit d'une demande de preuves, pas d'un rejet.

### Comment améliorer la convergence des preuves de Whisp ?

Nous sommes ouverts aux suggestions, notamment des jeux de données utiles à ajouter ou des moyens d'améliorer les arbres de décision. Les arbres de décision et les indicateurs de risque indiquent où les preuves peuvent suggérer un risque, mais il existe de nombreuses façons de les interpréter. À cet égard, le tableau des statistiques zonales de chaque jeu de données est en soi une ressource importante : bien compris, il permet à un utilisateur de construire sa propre analyse de risque et ses propres preuves de conformité.

### Pouvons-nous auditer nos propres zones d'approvisionnement avec des données publiques et vérifiables ?

Oui. L'analyse de Whisp repose entièrement sur des jeux de données publics (p. ex. JRC TMF, Hansen Global Forest Change, alertes RADD, cartes des produits de base de FDaP), et le code de traitement est open source. Toute personne disposant des géométries des parcelles d'entrée peut relancer la même analyse et reproduire les résultats. La liste des jeux de données sous-jacents se trouve [ici](./docs/reference/result-fields), ce qui permet à un tiers qui audite l'approvisionnement de vérifier chaque résultat à partir de la même base de preuves.

### Quelle définition de la forêt l'analyse de Whisp applique-t-elle ?

Whisp applique la définition de la forêt de la [FAO](https://www.fao.org/4/y1997e/y1997e1m.htm#:~:text=Forest%20includes%20natural%20forests%20and,trees%20planted%20in%20agroforestry%20systems.), telle qu'utilisée dans le règlement de l'UE sur la déforestation (RDUE) :

- Superficie minimale : 0,5 hectare
- Hauteur des arbres : au moins 5 mètres à maturité
- Couvert arboré : plus de 10 % de la surface (ou densité de peuplement équivalente)

Cette définition est cohérente avec celle utilisée dans la couche forestière mondiale EUFO du JRC.

### Pourquoi utilisons-nous ces jeux de données ? Qui a décidé de les inclure ?

Whisp vise à inclure tout jeu de données mondial ou régional couvrant des périodes, des zones et des résolutions pertinentes, et utile pour évaluer le risque de déforestation ou le risque lié aux produits de base. Les utilisateurs peuvent demander l'ajout de jeux de données en ouvrant une issue ici : [Issues · forestdatapartnership/whisp · GitHub](https://github.com/forestdatapartnership/whisp/issues).

Des jeux de données nationaux peuvent aussi être ajoutés en dialogue avec les pays et les partenaires nationaux, lorsqu'ils complètent les couches mondiales.

Quant aux jeux de données réellement utilisés, certains sont conservés dans les tableaux de sortie par souci de transparence ou pour de nouvelles analyses, même s'ils ne sont pas utilisés dans les arbres de décision des risques par défaut. Cela peut être dû à une erreur de commission élevée (c.-à-d. un risque de faux positifs) ou au fait qu'ils étaient surtout destinés à servir de couches de contexte. L'inclusion des jeux de données, en particulier dans les arbres de décision des risques, est décidée par l'équipe Whisp, et nous travaillons activement à une démarche plus transparente.

### Quelle est la précision des couches de produits de base de Whisp ?

La précision dépend de la source de données d'origine. Les utilisateurs doivent consulter la liste des données et les métadonnées associées pour savoir si les produits de données ont fait l'objet d'une validation systématique.

## Conformité aux réglementations « zéro déforestation », gouvernance et assistance

### Puis-je utiliser le rapport Whisp comme certificat de chaîne d'approvisionnement zéro déforestation ?

Vous pouvez utiliser Whisp pour étayer vos rapports de diligence raisonnée, mais aucune certification n'est en jeu. La conformité au RDUE relève exclusivement de la responsabilité des autorités compétentes des États membres de l'UE.

### Whisp est-il approuvé par la Commission européenne ?

Whisp est cité parmi les outils pouvant servir à étayer la diligence raisonnée, plus précisément dans la question 9.10.6 (page 92) de la 5e version de la [FAQ sur la mise en œuvre du RDUE](https://environment.ec.europa.eu/publications/faq-eudr-implementation_en), comme exemple de la manière dont les systèmes d'information géographique peuvent servir à croiser des données de points ou de polygones avec des informations spatialement explicites issues de cartes.

### Qui contacter en cas de message d'erreur ?

N'hésitez pas à nous contacter directement via le [formulaire de contact](https://docs.google.com/forms/d/e/1FAIpQLSfzYtZtlgNESkYGohDUcd-qu2xSL8Eth5UjxeVPo8BEgdaVDQ/viewform) ou à signaler les problèmes sur la [page des issues GitHub](https://github.com/forestdatapartnership/whisp-app/issues).

## Ressources

**GitHub**

- [API Whisp](https://github.com/forestdatapartnership/whisp-app)
- [Bibliothèque Whisp](https://github.com/forestdatapartnership/whisp)
- [Extension QGIS Whisp](https://github.com/forestdatapartnership/whisp-plugin)

**Manuels et guides**

- [Démonstration de Whisp : 28e INA Lunchbreak, 2024](https://www.nachhaltige-agrarlieferketten.org/en/events/ina-lunchbreak-on-supply-chain-due-diligence-act-part-28)

**Supports et ressources**

- [Towards a digital public infrastructure for deforestation-related trade regulations](https://www.youtube.com/watch?v=qz-1ni7mE2E)
- [Vers une infrastructure publique numérique pour régulations commerciales liées à la déforestation](https://www.youtube.com/watch?v=xuKSsIjqVGY)
- [Hacia una infraestructura pública digital para las regulaciones relacionadas con la deforestación](https://www.youtube.com/watch?v=1vflHCm8fLQ)
- [Site de la FAO : Forest Monitoring for Transparent Supply Chains](https://www.fao.org/transparent-supply-chains/en)
- [Towards a digital public infrastructure for deforestation-related trade regulations](https://openknowledge.fao.org/items/e9284dc7-4b19-4f9c-b3e1-e6c142585865)
