"""
DogBot Visualizer Module
========================
Visualization tools for dog breed recommendations.

This module handles all visual presentation of recommendations including
images, charts, and formatted outputs.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional
import matplotlib.pyplot as plt
import seaborn as sns
from IPython.display import display, HTML, Image, Markdown
import textwrap


class DogBotVisualizer:
    """
    Handles visualization and presentation of dog breed recommendations.

    Attributes:
        recommendations (pd.DataFrame): The recommended breeds with scores
        trait_descriptions (pd.DataFrame): Descriptions of dog traits
    """

    def __init__(self, trait_descriptions: pd.DataFrame):
        """
        Initialize the visualizer.

        Args:
            trait_descriptions: DataFrame with trait explanations
        """
        self.trait_descriptions = trait_descriptions

    def display_recommendations(self, recommendations: pd.DataFrame,
                               user_preferences: Dict[str, int]) -> None:
        """
        Display top breed recommendations with rich formatting.

        Args:
            recommendations: DataFrame of recommended breeds
            user_preferences: User's stated preferences
        """
        if recommendations.empty:
            print("Aucune recommandation disponible.")
            return

        print("\n" + "="*70)
        print("🎉 VOS RACES DE CHIENS RECOMMANDÉES 🎉".center(70))
        print("="*70 + "\n")

        for idx, (_, breed) in enumerate(recommendations.iterrows(), 1):
            self._display_single_breed(breed, idx)
            print("\n" + "-"*70 + "\n")

    def _display_single_breed(self, breed: pd.Series, rank: int) -> None:
        """
        Display a single breed recommendation.

        Args:
            breed: Series containing breed data
            rank: Ranking position (1, 2, 3)
        """
        medal = ["🥇", "🥈", "🥉"][rank - 1] if rank <= 3 else f"{rank}."
        breed_name = breed['Breed']
        match_score = breed.get('Match_Score', 0)

        print(f"{medal} {breed_name.upper()}")
        print(f"💯 Score de compatibilité: {match_score:.1f}%")
        print()

        # Display key characteristics
        self._display_breed_characteristics(breed)

        # Display personality summary
        self._display_personality_summary(breed)

    def _display_breed_characteristics(self, breed: pd.Series) -> None:
        """
        Display breed characteristics in a formatted way.

        Args:
            breed: Series containing breed data
        """
        # Key traits to highlight
        key_traits = {
            'Energy Level': '⚡',
            'Affectionate With Family': '❤️',
            'Trainability Level': '🎓',
            'Good With Young Children': '👶',
            'Good With Other Dogs': '🐕',
            'Coat Grooming Frequency': '✂️',
            'Barking Level': '🔊',
            'Mental Stimulation Needs': '🧩'
        }

        print("📊 Caractéristiques principales:")
        for trait, emoji in key_traits.items():
            if trait in breed.index:
                value = breed[trait]
                try:
                    value = int(float(value))
                    bar = self._create_bar_visual(value)
                    print(f"  {emoji} {trait:.<30} {bar} ({value}/5)")
                except (ValueError, TypeError):
                    print(f"  {emoji} {trait:.<30} {value}")
        print()

    def _create_bar_visual(self, value: int, max_value: int = 5) -> str:
        """
        Create a visual bar representation of a value.

        Args:
            value: The value to represent
            max_value: Maximum possible value

        Returns:
            str: Visual bar representation
        """
        filled = int(value)
        empty = max_value - filled
        return "█" * filled + "░" * empty

    def _display_personality_summary(self, breed: pd.Series) -> None:
        """
        Display a personality summary for the breed.

        Args:
            breed: Series containing breed data
        """
        print("🌟 Profil de personnalité:")

        # Energy level
        energy = int(float(breed.get('Energy Level', 3)))
        if energy >= 4:
            print("  • Un véritable athlète ! Ce chien a besoin de beaucoup d'exercice quotidien.")
        elif energy >= 3:
            print("  • Énergie modérée - quelques promenades actives par jour suffiront.")
        else:
            print("  • Un compagnon calme, parfait pour une vie plus tranquille.")

        # Affection
        affection = int(float(breed.get('Affectionate With Family', 3)))
        if affection >= 4:
            print("  • Extrêmement affectueux et dévoué à sa famille.")
        elif affection >= 3:
            print("  • Affectueux et loyal, un bon compagnon familial.")
        else:
            print("  • Plus indépendant, apprécie son espace personnel.")

        # Training
        trainability = int(float(breed.get('Trainability Level', 3)))
        if trainability >= 4:
            print("  • Facile à dresser - idéal pour les propriétaires débutants.")
        elif trainability >= 3:
            print("  • Bon apprenant avec une éducation cohérente.")
        else:
            print("  • Esprit indépendant - demande un maître expérimenté.")

        # Children
        if 'Good With Young Children' in breed.index:
            children = int(float(breed['Good With Young Children']))
            if children >= 4:
                print("  • Excellent avec les enfants - patient et doux.")
            elif children >= 3:
                print("  • Généralement bon avec les enfants sous supervision.")

        # Grooming
        grooming = int(float(breed.get('Coat Grooming Frequency', 3)))
        if grooming >= 4:
            print("  • Demande un toilettage régulier et assidu.")
        elif grooming >= 3:
            print("  • Entretien modéré nécessaire.")
        else:
            print("  • Entretien minimal - facile à maintenir.")

        print()

    def create_comparison_chart(self, recommendations: pd.DataFrame,
                                save_path: Optional[str] = None) -> None:
        """
        Create a radar chart comparing the top breeds.

        Args:
            recommendations: DataFrame of recommended breeds
            save_path: Optional path to save the chart
        """
        if len(recommendations) == 0:
            return

        # Select key traits for comparison
        traits = [
            'Energy Level',
            'Affectionate With Family',
            'Trainability Level',
            'Good With Young Children',
            'Good With Other Dogs',
            'Mental Stimulation Needs'
        ]

        # Prepare data
        breeds_data = []
        breed_names = []

        for _, breed in recommendations.iterrows():
            breed_names.append(breed['Breed'])
            values = []
            for trait in traits:
                if trait in breed.index:
                    try:
                        values.append(float(breed[trait]))
                    except (ValueError, TypeError):
                        values.append(3)  # Default middle value
                else:
                    values.append(3)
            breeds_data.append(values)

        # Create radar chart
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))

        angles = np.linspace(0, 2 * np.pi, len(traits), endpoint=False).tolist()
        angles += angles[:1]  # Complete the circle

        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']

        for idx, (breed_values, breed_name) in enumerate(zip(breeds_data, breed_names)):
            values = breed_values + breed_values[:1]  # Complete the circle
            ax.plot(angles, values, 'o-', linewidth=2, label=breed_name,
                   color=colors[idx % len(colors)])
            ax.fill(angles, values, alpha=0.15, color=colors[idx % len(colors)])

        # Simplify trait names for display
        trait_labels = [t.replace(' With ', ' w/ ').replace(' Level', '')
                       for t in traits]
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(trait_labels, size=10)
        ax.set_ylim(0, 5)
        ax.set_yticks([1, 2, 3, 4, 5])
        ax.set_yticklabels(['1', '2', '3', '4', '5'], size=8)
        ax.grid(True)

        plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        plt.title('Comparaison des races recommandées', size=16, weight='bold', pad=20)

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')

        plt.tight_layout()
        plt.show()

    def create_trait_heatmap(self, recommendations: pd.DataFrame,
                            save_path: Optional[str] = None) -> None:
        """
        Create a heatmap showing all traits for recommended breeds.

        Args:
            recommendations: DataFrame of recommended breeds
            save_path: Optional path to save the chart
        """
        if len(recommendations) == 0:
            return

        # Select numeric traits
        numeric_traits = [
            'Energy Level',
            'Affectionate With Family',
            'Trainability Level',
            'Playfulness Level',
            'Good With Young Children',
            'Good With Other Dogs',
            'Adaptability Level',
            'Mental Stimulation Needs',
            'Coat Grooming Frequency',
            'Shedding Level',
            'Barking Level'
        ]

        # Prepare data
        heatmap_data = []
        breed_names = []

        for _, breed in recommendations.iterrows():
            breed_names.append(breed['Breed'])
            values = []
            for trait in numeric_traits:
                if trait in breed.index:
                    try:
                        values.append(float(breed[trait]))
                    except (ValueError, TypeError):
                        values.append(np.nan)
                else:
                    values.append(np.nan)
            heatmap_data.append(values)

        df_heatmap = pd.DataFrame(heatmap_data,
                                 index=breed_names,
                                 columns=[t.replace(' Level', '').replace(' With ', ' w/ ')
                                         for t in numeric_traits])

        # Create heatmap
        plt.figure(figsize=(14, max(6, len(breed_names) * 1.5)))
        sns.heatmap(df_heatmap.T, annot=True, fmt='.0f', cmap='YlOrRd',
                   cbar_kws={'label': 'Score (1-5)'}, linewidths=0.5,
                   vmin=1, vmax=5)
        plt.title('Profil détaillé des races recommandées',
                 size=16, weight='bold', pad=20)
        plt.xlabel('Race de chien', size=12, weight='bold')
        plt.ylabel('Caractéristique', size=12, weight='bold')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')

        plt.show()

    def generate_social_post(self, breed: pd.Series, rank: int = 1) -> str:
        """
        Generate a social media ready post for a breed recommendation.

        Args:
            breed: Series containing breed data
            rank: Ranking position

        Returns:
            str: Social media post text
        """
        breed_name = breed['Breed']
        match_score = breed.get('Match_Score', 0)

        medal = ["🥇", "🥈", "🥉"][rank - 1] if rank <= 3 else ""

        post = f"""
{medal} Mon match parfait : {breed_name} ! {medal}

🤖 Grâce à DogBot AI, j'ai découvert ma race de chien idéale !
💯 Score de compatibilité : {match_score:.0f}%

"""

        # Add key highlights
        energy = int(float(breed.get('Energy Level', 3)))
        affection = int(float(breed.get('Affectionate With Family', 3)))

        if energy >= 4:
            post += "⚡ Compagnon énergique pour mes aventures\n"
        else:
            post += "⚡ Parfait pour mon style de vie tranquille\n"

        if affection >= 4:
            post += "❤️ Ultra affectueux et câlin\n"

        post += f"""
#DogBot #DogLover #{breed_name.replace(' ', '')}
#PerfectMatch #AIRecommendation #DogBreeds
"""

        return post.strip()

    def create_summary_card(self, breed: pd.Series) -> None:
        """
        Create a beautiful summary card for a breed (HTML for notebooks).

        Args:
            breed: Series containing breed data
        """
        breed_name = breed['Breed']
        match_score = breed.get('Match_Score', 0)

        # Extract key info
        energy = int(float(breed.get('Energy Level', 3)))
        affection = int(float(breed.get('Affectionate With Family', 3)))
        trainability = int(float(breed.get('Trainability Level', 3)))
        grooming = int(float(breed.get('Coat Grooming Frequency', 3)))

        html = f"""
        <div style="border: 3px solid #4ECDC4; border-radius: 15px; padding: 20px;
                    margin: 20px 0; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white; font-family: Arial, sans-serif;">
            <h2 style="margin-top: 0; font-size: 28px;">🐕 {breed_name}</h2>
            <div style="background: rgba(255,255,255,0.2); padding: 15px; border-radius: 10px; margin: 15px 0;">
                <h3 style="margin-top: 0;">Compatibilité: {match_score:.1f}%</h3>
                <div style="background: #fff; height: 30px; border-radius: 15px; overflow: hidden;">
                    <div style="background: linear-gradient(90deg, #56ab2f 0%, #a8e063 100%);
                               height: 100%; width: {match_score}%;
                               transition: width 1s ease;"></div>
                </div>
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 20px;">
                <div>⚡ Énergie: {'█' * energy}{'░' * (5-energy)}</div>
                <div>❤️ Affection: {'█' * affection}{'░' * (5-affection)}</div>
                <div>🎓 Dressage: {'█' * trainability}{'░' * (5-trainability)}</div>
                <div>✂️ Toilettage: {'█' * grooming}{'░' * (5-grooming)}</div>
            </div>
        </div>
        """

        display(HTML(html))

    def display_trait_explanation(self, trait_name: str) -> None:
        """
        Display explanation for a specific trait.

        Args:
            trait_name: Name of the trait to explain
        """
        trait_info = self.trait_descriptions[
            self.trait_descriptions['Trait'] == trait_name
        ]

        if trait_info.empty:
            print(f"Aucune information disponible pour: {trait_name}")
            return

        trait_info = trait_info.iloc[0]

        print(f"\n📚 {trait_name}")
        print("=" * 60)
        print(f"\n{trait_info['Description']}")
        print(f"\n  Score 1: {trait_info['Trait_1']}")
        print(f"  Score 5: {trait_info['Trait_5']}")
        print()


def create_welcome_banner():
    """
    Create a welcome banner for the notebook.

    Returns:
        str: HTML banner
    """
    html = """
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 40px; border-radius: 20px; text-align: center;
                color: white; font-family: Arial, sans-serif; margin: 20px 0;">
        <h1 style="font-size: 48px; margin: 0;">🐕 DogBot 🤖</h1>
        <h2 style="font-size: 24px; margin: 10px 0; font-weight: 300;">
            Trouvez votre race de chien idéale grâce à l'IA
        </h2>
        <p style="font-size: 16px; margin: 20px 0; opacity: 0.9;">
            Un chatbot intelligent qui analyse votre style de vie<br>
            et vous recommande les races parfaitement compatibles
        </p>
        <div style="margin-top: 30px; font-size: 14px; opacity: 0.8;">
            🏆 DataCamp Competition Challenge | Powered by AI ⚡
        </div>
    </div>
    """
    return HTML(html)


def create_footer():
    """
    Create a footer for the notebook.

    Returns:
        str: HTML footer
    """
    html = """
    <div style="background: #2c3e50; color: white; padding: 30px;
                border-radius: 10px; text-align: center; margin: 40px 0;">
        <h3 style="margin: 0 0 15px 0;">🐕 Merci d'avoir utilisé DogBot ! 🐕</h3>
        <p style="margin: 10px 0; opacity: 0.8;">
            N'oubliez pas : adopter un chien est un engagement à long terme.<br>
            Renseignez-vous bien sur la race choisie et visitez des refuges locaux !
        </p>
        <div style="margin-top: 20px; font-size: 12px; opacity: 0.6;">
            DogBot - DataCamp AI Competition 2024
        </div>
    </div>
    """
    return HTML(html)
