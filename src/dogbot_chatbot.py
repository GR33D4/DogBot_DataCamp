"""
DogBot Chatbot Module
=====================
Interactive chatbot for dog breed recommendations.

This module provides conversational AI capabilities to extract user preferences
and match them with ideal dog breeds.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import re


class DogBot:
    """
    An intelligent chatbot that helps users find their perfect dog breed match.

    Attributes:
        breed_data (pd.DataFrame): Dog breed characteristics data
        trait_descriptions (pd.DataFrame): Descriptions of various dog traits
        user_preferences (dict): Collected user preferences during conversation
        conversation_history (list): Record of the conversation
    """

    def __init__(self, breed_data: pd.DataFrame, trait_descriptions: pd.DataFrame):
        """
        Initialize DogBot with breed data and trait descriptions.

        Args:
            breed_data: DataFrame containing breed characteristics
            trait_descriptions: DataFrame containing trait explanations
        """
        self.breed_data = breed_data
        self.trait_descriptions = trait_descriptions
        self.user_preferences = {}
        self.conversation_history = []
        self.current_question = 0

        # Define conversation flow
        self.questions = [
            {
                "id": "living_space",
                "question": "🏠 Parlons de votre espace de vie ! Vivez-vous plutôt en (A) Appartement, (B) Maison avec petit jardin, ou (C) Grande maison avec grand jardin ?",
                "trait_mapping": {"A": {"Adaptability Level": 5, "Energy Level": 2},
                                "B": {"Adaptability Level": 4, "Energy Level": 3},
                                "C": {"Energy Level": 5}}
            },
            {
                "id": "family_situation",
                "question": "👨‍👩‍👧‍👦 Avez-vous des enfants à la maison ? (A) Oui, des jeunes enfants, (B) Oui, des adolescents, (C) Non, pas d'enfants",
                "trait_mapping": {"A": {"Good With Young Children": 5, "Affectionate With Family": 5},
                                "B": {"Good With Young Children": 3, "Playfulness Level": 4},
                                "C": {}}
            },
            {
                "id": "energy_lifestyle",
                "question": "⚡ Comment décririez-vous votre style de vie ? (A) Très actif - j'adore le sport et les activités en plein air, (B) Modéré - quelques promenades quotidiennes, (C) Calme - je préfère me détendre à la maison",
                "trait_mapping": {"A": {"Energy Level": 5, "Playfulness Level": 5, "Mental Stimulation Needs": 5},
                                "B": {"Energy Level": 3, "Playfulness Level": 3},
                                "C": {"Energy Level": 1, "Playfulness Level": 2}}
            },
            {
                "id": "other_dogs",
                "question": "🐕 Avez-vous d'autres chiens ou prévoyez-vous d'aller souvent au parc à chiens ? (A) Oui, j'ai déjà un/des chien(s), (B) Non mais j'irai au parc, (C) Non, ce sera mon seul chien",
                "trait_mapping": {"A": {"Good With Other Dogs": 5},
                                "B": {"Good With Other Dogs": 4},
                                "C": {}}
            },
            {
                "id": "grooming",
                "question": "✂️ Êtes-vous prêt(e) à consacrer du temps au toilettage ? (A) Oui, je veux bien brosser quotidiennement, (B) Un brossage occasionnel, (C) Le minimum possible",
                "trait_mapping": {"A": {"Coat Grooming Frequency": 5},
                                "B": {"Coat Grooming Frequency": 3, "Shedding Level": 3},
                                "C": {"Coat Grooming Frequency": 1, "Shedding Level": 2}}
            },
            {
                "id": "training",
                "question": "🎓 Quelle est votre expérience avec les chiens ? (A) Expert - j'ai déjà dressé plusieurs chiens, (B) Intermédiaire - j'ai eu un chien avant, (C) Débutant - ce sera mon premier chien",
                "trait_mapping": {"A": {"Trainability Level": 3, "Mental Stimulation Needs": 5},
                                "B": {"Trainability Level": 4},
                                "C": {"Trainability Level": 5, "Adaptability Level": 5}}
            },
            {
                "id": "protective",
                "question": "🛡️ Recherchez-vous un chien protecteur/gardien ? (A) Oui, c'est important, (B) Un peu, juste pour alerter, (C) Non, je préfère un chien sociable avec tous",
                "trait_mapping": {"A": {"Watchdog/Protective Nature": 5, "Openness To Strangers": 2},
                                "B": {"Watchdog/Protective Nature": 3},
                                "C": {"Openness To Strangers": 5, "Watchdog/Protective Nature": 1}}
            },
            {
                "id": "noise",
                "question": "🔊 Les aboiements vous dérangent-ils ? (A) Je vis dans un endroit calme, peu d'aboiements SVP, (B) Ça ne me dérange pas trop, (C) Peu importe",
                "trait_mapping": {"A": {"Barking Level": 1},
                                "B": {"Barking Level": 3},
                                "C": {}}
            }
        ]

    def greet(self) -> str:
        """
        Return a friendly greeting message.

        Returns:
            str: Welcome message
        """
        greeting = """
        🐕 Bonjour ! Je suis DogBot, votre assistant personnel pour trouver le chien parfait ! 🐕

        Je vais vous poser quelques questions sur votre style de vie et vos préférences.
        À la fin, je vous recommanderai les 3 races de chiens qui vous correspondent le mieux !

        Répondez simplement par A, B, ou C à chaque question.

        Prêt(e) à commencer ? 🎉
        """
        self.conversation_history.append({"role": "bot", "message": greeting})
        return greeting

    def ask_next_question(self) -> Optional[str]:
        """
        Ask the next question in the conversation flow.

        Returns:
            Optional[str]: Next question or None if all questions asked
        """
        if self.current_question < len(self.questions):
            question = self.questions[self.current_question]["question"]
            self.conversation_history.append({"role": "bot", "message": question})
            return question
        return None

    def process_answer(self, answer: str) -> Dict:
        """
        Process user's answer and update preferences.

        Args:
            answer: User's response (A, B, or C)

        Returns:
            dict: Processing result with status and message
        """
        # Normalize answer
        answer = answer.strip().upper()

        # Validate answer
        if answer not in ['A', 'B', 'C']:
            return {
                "status": "error",
                "message": "Merci de répondre par A, B, ou C ! 😊"
            }

        # Record answer
        self.conversation_history.append({"role": "user", "message": answer})

        # Update preferences based on answer
        current_q = self.questions[self.current_question]
        trait_updates = current_q["trait_mapping"].get(answer, {})

        for trait, value in trait_updates.items():
            if trait in self.user_preferences:
                # Average with existing preference
                self.user_preferences[trait] = (self.user_preferences[trait] + value) / 2
            else:
                self.user_preferences[trait] = value

        self.current_question += 1

        return {
            "status": "success",
            "message": "Merci ! Question suivante..."
        }

    def is_conversation_complete(self) -> bool:
        """
        Check if all questions have been answered.

        Returns:
            bool: True if conversation is complete
        """
        return self.current_question >= len(self.questions)

    def get_recommendations(self, top_n: int = 3) -> pd.DataFrame:
        """
        Calculate breed recommendations based on user preferences.

        Args:
            top_n: Number of top breeds to recommend

        Returns:
            pd.DataFrame: Top recommended breeds with scores
        """
        if not self.user_preferences:
            return pd.DataFrame()

        # Calculate matching scores for each breed
        scores = []

        for idx, breed_row in self.breed_data.iterrows():
            score = 0
            max_possible_score = 0

            for trait, preferred_value in self.user_preferences.items():
                if trait in breed_row.index:
                    breed_value = breed_row[trait]

                    # Convert to numeric if needed
                    try:
                        breed_value = float(breed_value)
                        preferred_value = float(preferred_value)

                        # Calculate similarity (inverse of difference)
                        # Max difference is 4 (1 to 5), so max similarity is 4
                        difference = abs(breed_value - preferred_value)
                        similarity = 4 - difference

                        score += similarity
                        max_possible_score += 4

                    except (ValueError, TypeError):
                        # Skip non-numeric traits
                        continue

            # Normalize score to percentage
            if max_possible_score > 0:
                normalized_score = (score / max_possible_score) * 100
            else:
                normalized_score = 0

            scores.append({
                'Breed': breed_row['Breed'],
                'Match_Score': normalized_score,
                'Raw_Score': score
            })

        # Create DataFrame and sort by score
        recommendations = pd.DataFrame(scores)
        recommendations = recommendations.sort_values('Match_Score', ascending=False)

        # Add breed details to top recommendations
        top_recommendations = recommendations.head(top_n).copy()

        for idx, rec in top_recommendations.iterrows():
            breed_name = rec['Breed']
            breed_details = self.breed_data[self.breed_data['Breed'] == breed_name].iloc[0]

            # Add key characteristics
            for col in self.breed_data.columns:
                if col != 'Breed':
                    top_recommendations.loc[idx, col] = breed_details[col]

        return top_recommendations

    def generate_breed_description(self, breed_row: pd.Series) -> str:
        """
        Generate an engaging description for a recommended breed.

        Args:
            breed_row: Series containing breed characteristics

        Returns:
            str: Engaging breed description
        """
        breed_name = breed_row['Breed']

        # Extract key characteristics
        energy = int(breed_row.get('Energy Level', 3))
        affection = int(breed_row.get('Affectionate With Family', 3))
        trainability = int(breed_row.get('Trainability Level', 3))
        grooming = int(breed_row.get('Coat Grooming Frequency', 3))

        # Build description
        description = f"**{breed_name}**\n\n"

        # Energy description
        if energy >= 4:
            description += "⚡ Très énergique - Parfait pour les personnes actives !\n"
        elif energy >= 3:
            description += "⚡ Énergie modérée - Un bon équilibre entre jeu et détente.\n"
        else:
            description += "⚡ Calme et posé - Idéal pour un style de vie tranquille.\n"

        # Affection description
        if affection >= 4:
            description += "❤️ Extrêmement affectueux - Un vrai pot de colle !\n"
        elif affection >= 3:
            description += "❤️ Affectueux et loyal envers sa famille.\n"
        else:
            description += "❤️ Indépendant mais attaché à sa famille.\n"

        # Training description
        if trainability >= 4:
            description += "🎓 Très facile à dresser - Parfait pour les débutants !\n"
        elif trainability >= 3:
            description += "🎓 Bonne capacité d'apprentissage avec de la patience.\n"
        else:
            description += "🎓 Esprit indépendant - Nécessite un maître expérimenté.\n"

        # Grooming description
        if grooming >= 4:
            description += "✂️ Toilettage fréquent nécessaire - Préparez votre brosse !\n"
        elif grooming >= 3:
            description += "✂️ Entretien modéré - Quelques brossages par semaine.\n"
        else:
            description += "✂️ Entretien facile - Peu de toilettage requis.\n"

        return description

    def generate_social_media_post(self, breed_row: pd.Series) -> str:
        """
        Generate a fun social media post about the recommended breed.

        Args:
            breed_row: Series containing breed characteristics

        Returns:
            str: Social media ready post
        """
        breed_name = breed_row['Breed']
        match_score = breed_row.get('Match_Score', 0)

        post = f"""
🐕 J'ai trouvé mon match parfait ! 🐕

Grâce à DogBot, j'ai découvert que le **{breed_name}** est le chien idéal pour moi !

💯 Score de compatibilité : {match_score:.1f}%

{self.generate_breed_description(breed_row)}

#DogBot #DogLover #{breed_name.replace(' ', '')} #PerfectMatch #DogBreeds #AIRecommendation
        """

        return post.strip()


class DogBotSimple:
    """
    Simplified version of DogBot for quick interactions without extensive conversation.
    Uses direct preference input instead of conversational flow.
    """

    def __init__(self, breed_data: pd.DataFrame):
        """
        Initialize simplified DogBot.

        Args:
            breed_data: DataFrame containing breed characteristics
        """
        self.breed_data = breed_data

    def recommend_breeds(self, preferences: Dict[str, int], top_n: int = 3) -> pd.DataFrame:
        """
        Recommend breeds based on direct preference input.

        Args:
            preferences: Dictionary of trait preferences (e.g., {"Energy Level": 5, "Trainability Level": 4})
            top_n: Number of recommendations to return

        Returns:
            pd.DataFrame: Top recommended breeds
        """
        scores = []

        for idx, breed_row in self.breed_data.iterrows():
            score = 0
            max_possible = 0

            for trait, pref_value in preferences.items():
                if trait in breed_row.index:
                    try:
                        breed_value = float(breed_row[trait])
                        pref_value = float(pref_value)

                        difference = abs(breed_value - pref_value)
                        similarity = 4 - difference

                        score += similarity
                        max_possible += 4
                    except (ValueError, TypeError):
                        continue

            if max_possible > 0:
                normalized_score = (score / max_possible) * 100
            else:
                normalized_score = 0

            scores.append({
                'Breed': breed_row['Breed'],
                'Match_Score': normalized_score
            })

        recommendations = pd.DataFrame(scores)
        recommendations = recommendations.sort_values('Match_Score', ascending=False).head(top_n)

        # Add breed details
        result = recommendations.merge(self.breed_data, on='Breed', how='left')

        return result
