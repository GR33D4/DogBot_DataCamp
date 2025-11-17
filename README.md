# 🐕 DogBot - Trouvez votre race de chien idéale avec l'IA 🤖

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![DataCamp](https://img.shields.io/badge/DataCamp-Competition-orange.svg)](https://www.datacamp.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Un chatbot intelligent basé sur l'IA qui aide les futurs propriétaires de chiens à trouver la race parfaite selon leur style de vie et leurs préférences.

![DogBot Banner](https://via.placeholder.com/800x200/667eea/ffffff?text=DogBot+-+Your+Perfect+Dog+Match)

## 🎯 Vue d'Ensemble

**DogBot** analyse votre profil à travers une conversation naturelle et recommande les 3 races de chiens les plus compatibles avec votre mode de vie. Le système utilise un algorithme de matching multi-critères basé sur 16+ caractéristiques canines.

### ✨ Fonctionnalités Principales

- 🤖 **Chatbot Conversationnel** : Interface naturelle et engageante
- 📊 **Analyse Data-Driven** : Basé sur 50 races et 16 traits par race
- 🎯 **Recommandations Personnalisées** : Top 3 races avec scores de compatibilité
- 📈 **Visualisations Riches** : Radars charts, heatmaps, profils détaillés
- 📱 **Contenu Social Media** : Posts prêts à partager automatiquement générés
- 🎨 **Interface Visuelle** : Design moderne et intuitif

## 🚀 Démarrage Rapide

### Installation

```bash
# Cloner le repository
git clone https://github.com/GR33D4/DogBot_DataCamp.git
cd DogBot_DataCamp

# Installer les dépendances
pip install -r requirements.txt

# Lancer Jupyter Notebook
jupyter notebook notebook.ipynb
```

### Utilisation sur DataCamp

1. **Créer un nouveau workspace** sur DataCamp
2. **Copier le contenu** de `notebook.ipynb` dans votre workspace
3. **Télécharger les données**:
   - Copier `data/breed_traits.csv` dans DataCamp
   - Copier `data/trait_description.csv` dans DataCamp
4. **Copier les modules** (optionnel):
   - Si vous voulez utiliser les modules, copier le contenu de `src/dogbot_chatbot.py` et `src/dogbot_visualizer.py` dans des cellules
5. **Exécuter** le notebook !

### Utilisation Simple

```python
from src.dogbot_chatbot import DogBot
import pandas as pd

# Charger les données
breed_traits = pd.read_csv('data/breed_traits.csv')
trait_descriptions = pd.read_csv('data/trait_description.csv')

# Initialiser DogBot
dogbot = DogBot(breed_traits, trait_descriptions)

# Commencer la conversation
print(dogbot.greet())

# Poser une question
question = dogbot.ask_next_question()
print(question)

# Traiter une réponse (A, B, ou C)
dogbot.process_answer('A')

# Après toutes les questions, obtenir les recommandations
recommendations = dogbot.get_recommendations(top_n=3)
print(recommendations)
```

## 📁 Structure du Projet

```
DogBot_DataCamp/
│
├── data/                           # Données
│   ├── breed_traits.csv           # Traits des races (50 races × 16 traits)
│   └── trait_description.csv      # Descriptions des traits
│
├── src/                            # Code source
│   ├── dogbot_chatbot.py          # Module chatbot et recommandation
│   └── dogbot_visualizer.py       # Module visualisation
│
├── images/                         # Images des races (optionnel)
│   └── (à télécharger depuis GitHub)
│
├── notebook.ipynb                  # Notebook principal pour DataCamp
├── requirements.txt                # Dépendances Python
└── README.md                       # Ce fichier
```

## 🧮 Comment ça Marche ?

### 1. Conversation Interactive

DogBot pose 8 questions stratégiques pour comprendre votre profil :

- 🏠 Votre espace de vie (appartement, maison, jardin)
- 👨‍👩‍👧‍👦 Votre situation familiale (enfants, adolescents)
- ⚡ Votre niveau d'activité (sportif, modéré, calme)
- 🐕 Vos interactions avec d'autres chiens
- ✂️ Votre disponibilité pour le toilettage
- 🎓 Votre expérience avec les chiens
- 🛡️ Vos besoins en protection/gardiennage
- 🔊 Votre tolérance au bruit/aboiements

### 2. Algorithme de Matching

L'algorithme utilise un **scoring multi-critères** :

```
Pour chaque race:
    score = 0
    Pour chaque préférence utilisateur:
        similarité = 4 - |valeur_race - valeur_préférence|
        score += similarité

    score_normalisé = (score / score_max_possible) × 100
```

**Avantages** :
- Prend en compte tous les traits importants
- Normalise les scores pour comparaison équitable
- Pénalise les grandes différences
- Récompense les correspondances exactes

### 3. Présentation des Résultats

- **Top 3 races** avec scores de compatibilité
- **Profils détaillés** pour chaque race
- **Comparaisons visuelles** (radar charts, heatmaps)
- **Posts social media** générés automatiquement

## 📊 Les Données

### Traits de Races (breed_traits.csv)

16 caractéristiques pour chaque race, notées de 1 à 5 :

| Trait | Description |
|-------|-------------|
| Affectionate With Family | Niveau d'affection envers la famille |
| Good With Young Children | Compatibilité avec les jeunes enfants |
| Good With Other Dogs | Sociabilité avec autres chiens |
| Shedding Level | Niveau de perte de poils |
| Coat Grooming Frequency | Fréquence de toilettage nécessaire |
| Drooling Level | Niveau de bave |
| Openness To Strangers | Ouverture aux étrangers |
| Playfulness Level | Niveau de jeu |
| Watchdog/Protective Nature | Instinct de protection |
| Adaptability Level | Capacité d'adaptation |
| Trainability Level | Facilité de dressage |
| Energy Level | Niveau d'énergie |
| Barking Level | Fréquence d'aboiements |
| Mental Stimulation Needs | Besoins en stimulation mentale |

Plus 2 traits qualitatifs : **Coat Type** et **Coat Length**

### Sources

- **Traits de races** : American Kennel Club (AKC)
- **Images** : [Dog Breed Images Dataset](https://github.com/aschleg/dog-breed-images)

## 🎨 Visualisations

Le projet inclut plusieurs types de visualisations :

### 1. Radar Chart Comparatif
Compare les 3 races recommandées sur 6 dimensions clés.

### 2. Heatmap des Traits
Montre tous les traits pour une comparaison détaillée.

### 3. Distribution des Scores
Visualise comment les races recommandées se comparent à toutes les autres.

### 4. Cartes Visuelles
Design moderne avec barres de progression et gradients.

## 📱 Génération de Contenu Social Media

DogBot génère automatiquement :

- ✅ **Posts texte** prêts pour Instagram/Facebook/Twitter
- ✅ **Hashtags pertinents** (#DogBot #DogLover #[Race])
- ✅ **Scripts vidéo** (concept pour 15-20 secondes)
- ✅ **Descriptions engageantes** avec emojis

Exemple de post généré :
```
🥇 Mon match parfait : Labrador Retriever ! 🥇

🤖 Grâce à DogBot AI, j'ai découvert ma race de chien idéale !
💯 Score de compatibilité : 92%

⚡ Compagnon énergique pour mes aventures
❤️ Ultra affectueux et câlin

#DogBot #DogLover #LabradorRetriever
#PerfectMatch #AIRecommendation #DogBreeds
```

## 🏆 Critères de Jugement DataCamp

| Critère | Poids | Notre Approche |
|---------|-------|----------------|
| **Creativity & Functionality** | 40% | Chatbot conversationnel naturel avec personnalité, interface visuelle moderne, génération de contenu social media |
| **Data Use & Insight** | 35% | Algorithme de matching multi-critères transparent, analyse détaillée trait par trait, visualisations comparatives |
| **Presentation & Storytelling** | 25% | Résumé exécutif clair, structure narrative logique, visualisations engageantes, documentation pédagogique |

## 💡 Fonctionnalités Avancées

### Mode Simplifié

Pour une utilisation sans conversation :

```python
from src.dogbot_chatbot import DogBotSimple

simple_bot = DogBotSimple(breed_traits)

preferences = {
    'Energy Level': 5,
    'Affectionate With Family': 5,
    'Trainability Level': 5,
    'Good With Young Children': 5
}

recommendations = simple_bot.recommend_breeds(preferences, top_n=3)
```

### Explications des Traits

```python
from src.dogbot_visualizer import DogBotVisualizer

visualizer = DogBotVisualizer(trait_descriptions)
visualizer.display_trait_explanation('Energy Level')
```

## 🔮 Améliorations Futures (v2.0)

- [ ] **Machine Learning** : Clustering des profils utilisateurs
- [ ] **Questions adaptatives** : Questions dynamiques selon réponses
- [ ] **Intégration refuges** : API pour trouver des chiens disponibles
- [ ] **Estimations de coûts** : Budget annuel par race
- [ ] **Problèmes de santé** : Informations vétérinaires
- [ ] **Chat vocal** : NLP pour interaction vocale
- [ ] **Application mobile** : Version native iOS/Android
- [ ] **Réalité augmentée** : Visualiser le chien chez soi

## 🤝 Contribution

Les contributions sont les bienvenues ! Voici comment contribuer :

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit vos changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📝 License

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 🙏 Remerciements

- **DataCamp** pour le challenge et la plateforme
- **American Kennel Club (AKC)** pour les données sur les races
- **aschleg** pour le [Dog Breed Images Dataset](https://github.com/aschleg/dog-breed-images)
- Tous les futurs propriétaires de chiens qui adoptent plutôt qu'achètent ! 🐕❤️

## 📧 Contact

Projet créé pour le DataCamp AI Competition Challenge

**Important** : Rappelez-vous toujours - adoptez, ne shoppez pas ! Visitez vos refuges locaux. 🏠🐕

---

*Fait avec ❤️ et 🐕 par l'équipe DogBot*
