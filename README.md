🇫🇷 Version Française



\# Prédiction de la Consommation Énergétique et des Émissions de CO₂ des Bâtiments de Seattle



\## Description du projet



Ce projet a été réalisé dans le cadre d'une mission pour la ville de Seattle, qui s'est fixé pour objectif de devenir une ville neutre en émissions de carbone d'ici 2050.



L'objectif est de prédire la consommation totale d'énergie (en kBtu) et les émissions de gaz à effet de serre (en tonnes métriques de CO₂) des bâtiments non destinés à l'habitation, à partir de leurs caractéristiques structurelles (taille, usage, année de construction, situation géographique, sources d'énergie utilisées, etc.).



Les relevés énergétiques réalisés par les agents de la ville étant coûteux, ce modèle permet d'estimer les émissions et consommations de bâtiments non encore mesurés.



Le projet est ensuite exposé via une API en temps réel grâce à BentoML, afin qu'un citoyen propriétaire d'un bâtiment puisse entrer les informations de son bâtiment et obtenir une prédiction instantanée.



\## Objectifs



1. Analyse exploratoire des données pour faire ressortir des insights clés sur les bâtiments.

2\. Modélisation supervisée : comparaison de plusieurs modèles de Machine Learning.

3\. Détermination des facteurs principaux impactant les prédictions (feature importances).

4\. Déploiement d'une API via BentoML et conteneurisation Docker.



\## Structure du projet



```

projet-6/

│

├── donnees/

│   └── Building\_Energy\_Benchmarking\_Data\_2015-Present.csv

│

├── ulesie\_sebastien\_modelistation\_supervisee.ipynb   # Analyse \& modélisation

├── ulesie\_sebastien\_modele\_predictif\_api.ipynb        # Création \& déploiement API

│

├── service.py                                         # Logique de l'API BentoML

├── bentofile.yaml                                     # Configuration du Bento

├── requirements.txt                                   # Dépendances

│

├── random\_forest\_model\_consommation.joblib            # Modèle consommation

├── random\_forest\_model\_emissions.joblib               # Modèle émissions

├── feature\_names.json                                 # Noms des features

│

└── README.md

```



\## Démarche de modélisation

\### Analyse exploratoire



* Nettoyage des données (typage, gestion des valeurs manquantes, outliers via méthode IQR).
* Analyse des corrélations (heatmaps) et tests de distribution (Shapiro-Wilk).



\### Modèles testés

Plusieurs modèles supervisés ont été comparés en validation croisée (métriques : R² et MAE) :



* `RandomForestRegressor`
* `GradientBoostingRegressor`
* `SVR`



\### Modèles retenus



```

| Cible             | Modèle retenu         | Justification                                                                   |

|-------------------|-----------------------|---------------------------------------------------------------------------------|

| \*\*Émissions CO₂\*\* | RandomForestRegressor | Meilleure MAE moyenne, R² équivalent au Gradient Boosting                       |

| \*\*Consommation\*\*  | RandomForestRegressor | Compromis performance / stabilité / interprétabilité / cohérence méthodologique |



```



\### Facteurs principaux (Feature Importances)



Émissions : `NaturalGasUse` et `PropertyGFATotal` sont les variables les plus influentes. <br>

Consommation : analyse similaire menée pour identifier les variables clés.



\## L'API BentoML

L'API `PredictionEmissionConsommation` expose deux modèles et renvoie :



* emissions : émissions totales de GES prédites (tonnes métriques)
* consommations : consommation totale d'énergie prédite (kBtu)



\### Validation des entrées (Pydantic)

Les données sont validées via Pydantic avec des règles métier :



* Le `building\_type` est restreint à une liste fermée de valeurs (`Literal`).
* Un 3ᵉ usage ne peut exister sans un 2ᵉ usage.
* Le bâtiment doit utiliser au moins une source d'énergie (électricité, gaz naturel ou vapeur).



\## Installation \& Utilisation

1\. Cloner le dépôt et installer les dépendances

```

git clone <url-du-repo>

cd projet-6

pip install -r requirements.txt

```

2\. Lancer l'API en local

```

bentoml serve service:PredictionEmissionConsommation

L'API est accessible sur http://localhost:3000

```

3\. Construire le Bento

```

bentoml build

```

4\. Conteneuriser avec Docker

```

bentoml containerize prediction-emission-consommation-seattle:latest

```

5\. Lancer le conteneur Docker

```

docker run -p 3000:3000 prediction-emission-consommation-seattle:latest

```



\## Technologies utilisées



* Python 3.12
* scikit-learn – Modélisation
* pandas / numpy – Manipulation des données
* BentoML – Déploiement de l'API
* Pydantic – Validation des entrées
* Docker – Conteneurisation
* AWS ECR – Registre d'images conteneurisées



\## Auteur

Sébastien Ulesie – Data Engineer



