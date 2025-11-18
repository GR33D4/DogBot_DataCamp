"""
DogBot – rule-based “AI” chatbot + image retrieval (GitHub only)

- Asks a series of questions about the user's lifestyle,
- Maps answers to numeric preferences (1–5) for various traits,
- Scores all breeds from `breed_traits.csv`,
- Recommends the top 3 breeds,
- Displays images for each breed using a GitHub image dataset (one folder per breed),
- Enriches textual explanations of each breed using `trait_description.csv`.
"""

import pandas as pd
from typing import Dict, List, Optional
import re
import unicodedata
import requests
import random
from urllib.parse import quote
from IPython.display import display, HTML

# =====================================================================
# 1. Data loading
# =====================================================================

BREED_TRAITS_PATH = "data/breed_traits.csv"
TRAIT_DESC_PATH = "data/trait_description.csv"

breed_data = pd.read_csv(BREED_TRAITS_PATH)
trait_descriptions = pd.read_csv(TRAIT_DESC_PATH)

# Clean column names to avoid subtle whitespace bugs
breed_data.columns = [c.strip() for c in breed_data.columns]
trait_descriptions.columns = [c.strip() for c in trait_descriptions.columns]

# =====================================================================
# 2. Image config: GitHub only
# =====================================================================

# Raw images from the public GitHub dataset (folder per breed)
GITHUB_BASE = "https://raw.githubusercontent.com/AtharvaTaras/Dog-Breeds-Dataset/master"

# =====================================================================
# 3. Text normalization helpers
# =====================================================================

def normalize_text_basic(text: str) -> str:
    """
    Basic normalization used for rule-based NLP:
    - Lowercase
    - Replace common French accented characters
    - Replace special chars like “ç”
    This is intentionally simple and language-agnostic beyond FR/EN accents.
    """
    text = text.lower()
    text = text.replace("é", "e").replace("è", "e").replace("ê", "e")
    text = text.replace("à", "a").replace("â", "a")
    text = text.replace("ù", "u")
    text = text.replace("ç", "c")
    return text


# =====================================================================
# 4. GitHub folder resolution: CSV breed → folder name
# =====================================================================

def github_image_exists(url: str, debug: bool = False) -> bool:
    """
    Small helper to check if an image actually exists on GitHub
    via a simple HTTP GET on the raw URL.
    """
    try:
        resp = requests.get(url, timeout=5)
        if debug:
            print(f"[DEBUG] GitHub URL test: {url} -> status {resp.status_code}")
        return resp.status_code == 200
    except Exception as e:
        if debug:
            print(f"[DEBUG] GitHub request error for {url}: {e}")
        return False


# Manual mapping CSV breed name → GitHub repo folder name
CSV_TO_REPO_SPECIAL: Dict[str, str] = {
    "American English Coonhounds": "black and tan coonhound dog",
    "American Eskimo Dogs": "japanese spitz dog",
    "American Hairless Terriers": "peruvian hairless dog",
    "Anatolian Shepherd Dogs": "kangal shepherd dog",
    "Australian Cattle Dogs": "australian cattle dog",
    "Australian Shepherds": "australian shepherd dog",
    "Barbets": "french water dog",
    "Beagles": "beagle dog",
    "Beaucerons": "berger de beauce dog",
    "Belgian Malinois": "belgian shepherd dog",
    "Belgian Sheepdogs": "belgian shepherd dog",
    "Belgian Tervuren": "belgian shepherd dog",
    "Bergamasco Sheepdogs": "bergamasco shepherd dog",
    "Berger Picards": "picardy sheepdog",
    "Bernese Mountain Dogs": "bernese mountain dog",
    "Bichons Frises": "bichon frise dog",
    "Bluetick Coonhounds": "black and tan coonhound dog",
    "Boerboels": "mastiff dog",
    "Borzois": "borzoi - russian hunting sighthound dog",
    "Bouviers des Flandres": "bouvier des flandres dog",
    "Brittanys": "brittany spaniel dog",
    "Brussels Griffons": "griffon bruxellois dog",
    "Bulldogs": "bulldog",
    "Cairn Terriers": "cairn terrier dog",
    "Cane Corso": "italian cane corso dog",
    "Cardigan Welsh Corgis": "welsh corgi (cardigan) dog",
    "Chinooks": "greenland dog",
    "Chinese Shar-Pei": "shar pei dog",
    "Collies": "collie rough dog",
    "Coton de Tulear": "coton de tulear dog",
    "Dachshunds": "dachshund dog",
    "Dalmatians": "dalmatian dog",
    "Dandie Dinmont Terriers": "dandie dinmont terrier dog",
    "Dogo Argentinos": "dogo argentino",
    "Doberman Pinschers": "dobermann dog",
    "Dogues de Bordeaux": "dogue de bordeaux",
    "English Toy Spaniels": "king charles spaniel dog",
    "Entlebucher Mountain Dogs": "entlebuch cattle dog",
    "Finnish Lapphunds": "finnish lapponian dog",
    "Fox Terriers (Smooth)": "fox terrier (smooth) dog",
    "Fox Terriers (Wire)": "fox terrier (wire) dog",
    "French Bulldogs": "french bulldog",
    "German Pinschers": "german pinscher dog",
    "Giant Schnauzers": "giant schnauzer dog",
    "Glen of Imaal Terriers": "irish glen of imaal terrier dog",
    "Grand Basset Griffon Vendeens": "grand basset griffon vendeen dog",
    "Great Danes": "great dane dog",
    "Great Pyrenees": "pyrenean mountain dog",
    "Greater Swiss Mountain Dogs": "great swiss mountain dog",
    "Harriers": "harrier dog",
    "Icelandic Sheepdogs": "icelandic sheepdog",
    "Ibizan Hounds": "ibizan podenco dog",
    "Irish Terriers": "irish terrier dog",
    "Irish Wolfhounds": "irish wolfhound dog",
    "Italian Greyhounds": "italian sighthound dog",
    "Japanese Chin": "japanese chin dog",
    "Keeshonden": "german spitz dog",
    "Komondorok": "komondor dog",
    "Kuvaszok": "kuvasz dog",
    "Lagotti Romagnoli": "romagna water dog",
    "Lakeland Terriers": "lakeland terrier dog",
    "Leonbergers": "leonberger dog",
    "Lhasa Apsos": "lhasa apso dog",
    "Lowchen": "little lion dog",
    "Maltese": "maltese dog",
    "Mastiffs": "mastiff dog",
    "Miniature American Shepherds": "miniature american shepherd dog",
    "Miniature Bull Terriers": "miniature bull terrier dog",
    "Miniature Pinschers": "miniature pinscher dog",
    "Miniature Schnauzers": "miniature schnauzer dog",
    "Neapolitan Mastiffs": "neapolitan mastiff dog",
    "Nederlandse Kooikerhondjes": "nederlandse kooikerhondje dog",
    "Newfoundlands": "newfoundland dog",
    "Norwegian Buhunds": "norwegian buhund dog",
    "Norwegian Elkhounds": "norwegian elkhound grey dog",
    "Norwegian Lundehunds": "norwegian lundehund dog",
    "Norwich Terriers": "norwich terrier dog",
    "Old English Sheepdogs": "old english sheepdog",
    "Otterhounds": "otterhound dog",
    "Papillons": "continental toy spaniel dog",
    "Parson Russell Terriers": "parson russell terrier dog",
    "Pembroke Welsh Corgis": "welsh corgi (pembroke) dog",
    "Petits Bassets Griffons Vendeens": "petit basset griffon vendeen dog",
    "Pharaoh Hounds": "pharaoh hound dog",
    "Plott Hounds": "black and tan coonhound dog",
    "Pointers": "english pointer dog",
    "Pointers (German Shorthaired)": "german short- haired pointing dog",
    "Pointers (German Wirehaired)": "german wire- haired pointing dog",
    "Polish Lowland Sheepdogs": "polish lowland sheepdog",
    "Pomeranians": "german spitz dog",
    "Portuguese Podengo Pequenos": "portuguese warren hound-portuguese podengo dog",
    "Portuguese Water Dogs": "portuguese water dog",
    "Pugs": "pug dog",
    "Pulik": "puli dog",
    "Pumik": "pumi dog",
    "Pyrenean Shepherds": "pyrenean sheepdog - smooth faced",
    "Rat Terriers": "prague ratter dog",
    "Redbone Coonhounds": "black and tan coonhound dog",
    "Retrievers (Chesapeake Bay)": "chesapeake bay retriever dog",
    "Retrievers (Curly-Coated)": "curly coated retriever dog",
    "Retrievers (Flat-Coated)": "flat coated retriever dog",
    "Retrievers (Golden)": "golden retriever dog",
    "Retrievers (Labrador)": "labrador retriever dog",
    "Retrievers (Nova Scotia Duck Tolling)": "nova scotia duck tolling retriever dog",
    "Rhodesian Ridgebacks": "rhodesian ridgeback dog",
    "Rottweilers": "rottweiler dog",
    "Russell Terriers": "jack russell terrier dog",
    "Samoyeds": "samoyed dog",
    "Schipperkes": "schipperke dog",
    "Scottish Deerhounds": "deerhound dog",
    "Scottish Terriers": "scottish terrier dog",
    "Setters (English)": "english setter dog",
    "Setters (Gordon)": "gordon setter dog",
    "Setters (Irish)": "irish red setter dog",
    "Setters (Irish Red and White)": "irish red and white setter dog",
    "Shetland Sheepdogs": "shetland sheepdog",
    "Shiba Inu": "shiba dog",
    "Shih Tzu": "shih tzu dog",
    "Siberian Huskies": "siberian husky dog",
    "Silky Terriers": "australian silky terrier dog",
    "Skye Terriers": "skye terrier dog",
    "Soft Coated Wheaten Terriers": "irish soft coated wheaten terrier dog",
    "Spaniels (American Water)": "american water spaniel dog",
    "Spaniels (Boykin)": "american water spaniel dog",
    "Spaniels (Clumber)": "clumber spaniel dog",
    "Spaniels (Cocker)": "american cocker spaniel dog",
    "Spaniels (English Cocker)": "english cocker spaniel dog",
    "Spaniels (English Springer)": "english springer spaniel dog",
    "Spaniels (Field)": "field spaniel dog",
    "Spaniels (Irish Water)": "irish water spaniel dog",
    "Spaniels (Sussex)": "sussex spaniel dog",
    "Spaniels (Welsh Springer)": "welsh springer spaniel dog",
    "Spanish Water Dogs": "spanish water dog",
    "Spinoni Italiani": "italian spinone dog",
    "Standard Schnauzers": "schnauzer dog",
    "Staffordshire Bull Terriers": "staffordshire bull terrier dog",
    "Swedish Vallhunds": "swedish vallhund dog",
    "Toy Fox Terriers": "fox terrier (smooth) dog",
    "Treeing Walker Coonhounds": "black and tan coonhound dog",
    "Vizslas": "hungarian short-haired pointer (vizsla) dog",
    "Weimaraners": "weimaraner dog",
    "Welsh Terriers": "welsh terrier dog",
    "West Highland White Terriers": "west highland white terrier dog",
    "Whippets": "whippet dog",
    "Wirehaired Pointing Griffons": "wire-haired pointing griffon korthals dog",
    "Wirehaired Vizslas": "hungarian wire-haired pointer dog",
    "Xoloitzcuintli": "xoloitzcuintle dog",
    "Yorkshire Terriers": "yorkshire terrier dog",
}


def normalize_breed_name_for_github(breed_name: str) -> str:
    """
    Convert a CSV breed name into a GitHub folder name.

    Strategy:
    1) Look up the cleaned name in CSV_TO_REPO_SPECIAL;
       if present, use the manually mapped folder name.
    2) Otherwise, apply generic normalization:
       - strip NBSP and whitespace
       - remove accents
       - lowercase
       - strip parentheses
       - basic plural → singular
       - ensure the suffix ' dog'
    """
    # Normalize the raw CSV key for dictionary lookup
    key = breed_name.strip().replace("\xa0", " ")

    # 1) Manual mapping for problematic cases
    if key in CSV_TO_REPO_SPECIAL:
        folder = CSV_TO_REPO_SPECIAL[key]
        print(f"[DEBUG] special_case GitHub: '{breed_name}' -> '{folder}'")
        return folder

    # 2) Generic normalization
    clean = key
    clean = unicodedata.normalize("NFD", clean)
    clean = "".join(c for c in clean if unicodedata.category(c) != "Mn")
    clean = clean.lower()

    # Remove any parentheses content
    clean = re.sub(r"\([^)]*\)", "", clean).strip()

    # Basic plural → singular + enforce ' dog' suffix
    if clean.endswith(" dogs"):
        base = clean[:-1]
    elif clean.endswith(" dog"):
        base = clean
    else:
        if clean.endswith("s") and not clean.endswith("ss"):
            clean = clean[:-1]
        base = clean
        if not base.endswith(" dog"):
            base = base + " dog"

    print(f"[DEBUG] normalize_breed_name_for_github: '{breed_name}' -> '{base}'")
    return base


# =====================================================================
# 5. Unified image retrieval: GitHub only (+ placeholder)
# =====================================================================

def get_image_urls_for_breed(breed_name: str, max_images: int = 4) -> List[str]:
    """
    Given a CSV breed name, return up to `max_images` URLs to display.

    Strategy:
    1) Convert CSV name → GitHub folder name (manual mapping + normalization),
       and try to load Image_1.jpg from that folder.
    2) If Image_1.jpg exists, probe for additional images (Image_2..Image_n).
    3) If GitHub does not have Image_1.jpg, return a placeholder image URL.
    """
    print(f"\n[DEBUG] === Image lookup for breed: '{breed_name}' ===")

    breed_folder = normalize_breed_name_for_github(breed_name)
    breed_folder_encoded = quote(breed_folder)
    print(f"[DEBUG] GitHub folder candidate: '{breed_folder}' (encoded: '{breed_folder_encoded}')")

    first_url = f"{GITHUB_BASE}/{breed_folder_encoded}/Image_1.jpg"
    print(f"[DEBUG] Testing first GitHub image: {first_url}")

    if github_image_exists(first_url, debug=True):
        print("[DEBUG] Found Image_1 on GitHub → using GitHub images")
        urls = [first_url]
        possible_nums = list(range(2, 36))  # dataset typically has up to ~35 images per breed
        random.shuffle(possible_nums)
        for num in possible_nums:
            if len(urls) >= max_images:
                break
            url = f"{GITHUB_BASE}/{breed_folder_encoded}/Image_{num}.jpg"
            if github_image_exists(url):
                print(f"[DEBUG] Additional GitHub image found: {url}")
                urls.append(url)
        print(f"[DEBUG] Total GitHub images used: {len(urls)}")
        return urls

    print("[DEBUG] GitHub Image_1 not found → using placeholder")
    placeholder = f"https://via.placeholder.com/230x230/667eea/ffffff?text={breed_name.replace(' ', '+')}"
    return [placeholder]


# =====================================================================
# 6. Rule-based NLP: mapping free text → trait preferences
# =====================================================================

def extract_traits_from_text(text: str) -> Dict[str, float]:
    """
    Lightweight rule-based NLP to infer approximate trait preferences from text.
    No ML, just keyword rules:
    - apartment / garden
    - children / family
    - activity level
    - grooming, barking, guard vs social, etc.
    """
    t = normalize_text_basic(text)
    prefs: Dict[str, float] = {}

    # Living space
    if "apartment" in t or "flat" in t or "studio" in t:
        prefs["Adaptability Level"] = 5
        prefs["Energy Level"] = min(prefs.get("Energy Level", 3), 3)
    if "garden" in t or "yard" in t or "house" in t:
        prefs["Energy Level"] = max(prefs.get("Energy Level", 3), 4)

    # Children / family
    if "child" in t or "children" in t or "baby" in t or "family" in t:
        prefs["Good With Young Children"] = 5
        prefs["Affectionate With Family"] = 5

    # Energy / activity
    if any(w in t for w in ["very active", "super active", "sporty", "run a lot", "runner"]):
        prefs["Energy Level"] = 5
        prefs["Playfulness Level"] = 5
        prefs["Mental Stimulation Needs"] = 5

    if "active" in t and "very active" not in t:
        prefs["Energy Level"] = max(prefs.get("Energy Level", 3), 4)
        prefs["Playfulness Level"] = max(prefs.get("Playfulness Level", 3), 4)

    if any(w in t for w in ["walk a lot", "walks every day", "daily walks"]):
        prefs.setdefault("Energy Level", 3)
        prefs.setdefault("Playfulness Level", 3)

    if any(w in t for w in ["not very active", "quite calm", "couch", "sofa", "relaxed", "chill"]):
        prefs["Energy Level"] = 1
        prefs["Playfulness Level"] = min(prefs.get("Playfulness Level", 3), 2)

    # Experience / training
    if any(w in t for w in ["first dog", "never had a dog", "beginner"]):
        prefs["Trainability Level"] = 5
        prefs["Adaptability Level"] = 5
    if any(w in t for w in ["experienced", "a lot of experience", "trainer"]):
        prefs["Trainability Level"] = max(prefs.get("Trainability Level", 3), 3)
        prefs["Mental Stimulation Needs"] = max(prefs.get("Mental Stimulation Needs", 3), 4)

    # Coat / grooming
    if any(w in t for w in ["allergy", "allergic", "hypoallergenic", "low shedding"]):
        prefs["Shedding Level"] = 1
    if any(w in t for w in ["low grooming", "easy coat", "low maintenance"]):
        prefs["Coat Grooming Frequency"] = 1
    if any(w in t for w in ["long hair", "long coat", "lots of grooming"]):
        prefs["Coat Grooming Frequency"] = 5

    # Barking / noise
    if any(w in t for w in ["neighbors", "noise", "barking", "no barking", "quiet dog"]):
        prefs["Barking Level"] = 1

    # Guard vs social
    if any(w in t for w in ["guard dog", "protect the house", "protective"]):
        prefs["Watchdog/Protective Nature"] = 5
        prefs["Openness To Strangers"] = min(prefs.get("Openness To Strangers", 3), 2)
    if any(w in t for w in ["friendly with everyone", "very social", "loves people"]):
        prefs["Openness To Strangers"] = 5
        prefs["Watchdog/Protective Nature"] = min(prefs.get("Watchdog/Protective Nature", 3), 2)

    # Other dogs
    if any(w in t for w in ["other dog", "dog park", "pack", "several dogs"]):
        prefs["Good With Other Dogs"] = 5

    return prefs


def map_answer_to_option(question_id: str, answer: str) -> Optional[str]:
    """
    Map a free-form answer back to A/B/C for a given question id.
    This allows answers like "very active" instead of just "A".
    """
    txt = normalize_text_basic(answer)

    if question_id == "living_space":
        if "apartment" in txt or "flat" in txt or "studio" in txt:
            return "A"
        if "small garden" in txt or "small yard" in txt:
            return "B"
        if "big garden" in txt or "large garden" in txt or "big house" in txt:
            return "C"

    if question_id == "family_situation":
        if "baby" in txt or "young child" in txt or "small kids" in txt:
            return "A"
        if "teen" in txt or "teenager" in txt:
            return "B"
        if "no kids" in txt or "no children" in txt or "alone" in txt:
            return "C"

    if question_id == "energy_lifestyle":
        if any(w in txt for w in ["very active", "super active", "sporty", "run", "runner"]):
            return "A"
        if any(w in txt for w in ["walk", "walks", "moderate", "sometimes active"]):
            return "B"
        if any(w in txt for w in ["not very active", "calm", "couch", "sofa", "relaxed", "chill"]):
            return "C"

    if question_id == "other_dogs":
        if "yes" in txt or "already" in txt or "another dog" in txt:
            return "A"
        if "park" in txt:
            return "B"
        if "no" in txt or "only dog" in txt or "just one" in txt:
            return "C"

    if question_id == "grooming":
        if any(w in txt for w in ["every day", "daily", "often", "a lot"]):
            return "A"
        if any(w in txt for w in ["sometimes", "from time to time", "occasionally"]):
            return "B"
        if any(w in txt for w in ["minimum", "little", "rarely"]):
            return "C"

    if question_id == "training":
        if any(w in txt for w in ["experienced", "a lot of experience", "trainer"]):
            return "A"
        if any(w in txt for w in ["had a dog", "had dogs", "already had one"]):
            return "B"
        if any(w in txt for w in ["first dog", "beginner", "no experience"]):
            return "C"

    if question_id == "protective":
        if "yes" in txt and "a bit" not in txt:
            return "A"
        if "a bit" in txt or "somewhat" in txt:
            return "B"
        if "no" in txt or "not really" in txt:
            return "C"

    if question_id == "noise":
        if "yes" in txt or "problem" in txt or "neighbors" in txt or "quiet" in txt:
            return "A"
        if "a bit" in txt or "not too much" in txt:
            return "B"
        if "no" in txt or "no problem" in txt or "doesn't matter" in txt:
            return "C"

    return None


# =====================================================================
# 7. DogChatbot – rule-based conversational recommender
# =====================================================================

class DogChatbot:
    def __init__(self, breed_data: pd.DataFrame, trait_descriptions: pd.DataFrame):
        self.breed_data = breed_data
        self.trait_descriptions = trait_descriptions
        self.user_preferences: Dict[str, float] = {}
        self.conversation_history: List[Dict] = []

        # Build lookup for trait_description.csv:
        # expected columns: Trait, Trait_1, Trait_5, Description
        if trait_descriptions is not None and "Trait" in trait_descriptions.columns:
            self.trait_desc_lookup: Dict[str, Dict[str, str]] = (
                trait_descriptions
                .set_index("Trait")[["Trait_1", "Trait_5", "Description"]]
                .to_dict(orient="index")
            )
        else:
            self.trait_desc_lookup = {}

        self.questions: List[Dict] = [
            {
                "id": "living_space",
                "question": (
                    "🏠 Let's start with your living situation.\n"
                    "You can answer A/B/C or with a sentence.\n"
                    "A) Apartment / flat\n"
                    "B) House with a small garden\n"
                    "C) Large house with a big garden"
                ),
                "trait_mapping": {
                    "A": {"Adaptability Level": 5, "Energy Level": 2},
                    "B": {"Adaptability Level": 4, "Energy Level": 3},
                    "C": {"Energy Level": 5},
                },
                "covered_traits": ["Adaptability Level", "Energy Level"],
            },
            {
                "id": "family_situation",
                "question": (
                    "👨‍👩‍👧‍👦 Tell me about your family.\n"
                    "A) I live with young children\n"
                    "B) I live with teenagers\n"
                    "C) I don't have children at home"
                ),
                "trait_mapping": {
                    "A": {"Good With Young Children": 5, "Affectionate With Family": 5},
                    "B": {"Good With Young Children": 3, "Playfulness Level": 4},
                    "C": {},
                },
                "covered_traits": ["Good With Young Children", "Affectionate With Family"],
            },
            {
                "id": "energy_lifestyle",
                "question": (
                    "⚡ How would you describe your lifestyle?\n"
                    "A) Very active (sports, running, hiking...)\n"
                    "B) Moderate (daily walks, some activity)\n"
                    "C) Quite calm (more relaxed, couch time)"
                ),
                "trait_mapping": {
                    "A": {"Energy Level": 5, "Playfulness Level": 5, "Mental Stimulation Needs": 5},
                    "B": {"Energy Level": 3, "Playfulness Level": 3},
                    "C": {"Energy Level": 1, "Playfulness Level": 2},
                },
                "covered_traits": ["Energy Level", "Playfulness Level", "Mental Stimulation Needs"],
            },
            {
                "id": "other_dogs",
                "question": (
                    "🐕 Do you already have other dogs or plan to visit the dog park often?\n"
                    "A) Yes, I already have dog(s)\n"
                    "B) No, but I will go to the dog park often\n"
                    "C) No, this will be my only dog"
                ),
                "trait_mapping": {
                    "A": {"Good With Other Dogs": 5},
                    "B": {"Good With Other Dogs": 4},
                    "C": {},
                },
                "covered_traits": ["Good With Other Dogs"],
            },
            {
                "id": "grooming",
                "question": (
                    "✂️ How much time are you willing to spend on grooming (brushing, coat care)?\n"
                    "A) A lot – daily brushing is fine\n"
                    "B) Some – from time to time\n"
                    "C) As little as possible"
                ),
                "trait_mapping": {
                    "A": {"Coat Grooming Frequency": 5},
                    "B": {"Coat Grooming Frequency": 3, "Shedding Level": 3},
                    "C": {"Coat Grooming Frequency": 1, "Shedding Level": 2},
                },
                "covered_traits": ["Coat Grooming Frequency", "Shedding Level"],
            },
            {
                "id": "training",
                "question": (
                    "🎓 How experienced are you with dogs?\n"
                    "A) Very experienced (I've trained several dogs)\n"
                    "B) Some experience (I've had a dog before)\n"
                    "C) Beginner (this will be my first dog)"
                ),
                "trait_mapping": {
                    "A": {"Trainability Level": 3, "Mental Stimulation Needs": 5},
                    "B": {"Trainability Level": 4},
                    "C": {"Trainability Level": 5, "Adaptability Level": 5},
                },
                "covered_traits": ["Trainability Level", "Adaptability Level", "Mental Stimulation Needs"],
            },
            {
                "id": "protective",
                "question": (
                    "🛡️ Are you looking for a protective / guard dog?\n"
                    "A) Yes, that's important\n"
                    "B) A bit, just to alert\n"
                    "C) No, I prefer a very social dog"
                ),
                "trait_mapping": {
                    "A": {"Watchdog/Protective Nature": 5, "Openness To Strangers": 2},
                    "B": {"Watchdog/Protective Nature": 3},
                    "C": {"Openness To Strangers": 5, "Watchdog/Protective Nature": 1},
                },
                "covered_traits": ["Watchdog/Protective Nature", "Openness To Strangers"],
            },
            {
                "id": "noise",
                "question": (
                    "🔊 Are barking and noise a concern for you (neighbors, apartment, etc.)?\n"
                    "A) Yes, I want a quiet dog\n"
                    "B) It's okay as long as it's not extreme\n"
                    "C) It doesn't matter"
                ),
                "trait_mapping": {
                    "A": {"Barking Level": 1},
                    "B": {"Barking Level": 3},
                    "C": {},
                },
                "covered_traits": ["Barking Level"],
            },
        ]

    def greet(self) -> str:
        msg = (
            "🐶 Hi, I'm DogBot – a rule-based assistant to help you find your ideal dog breed.\n"
            "I'll ask you a few questions about your lifestyle and preferences.\n"
            "You can answer with A/B/C or in natural language.\n"
            "At the end I’ll recommend 3 breeds and show you some pictures.\n"
        )
        self.conversation_history.append({"role": "bot", "message": msg})
        return msg

    def _question_already_asked(self, q_text: str) -> bool:
        return any(h["role"] == "bot" and h["message"] == q_text for h in self.conversation_history)

    def ask_next_question(self) -> Optional[str]:
        """
        Select the next question based on which traits are still unknown
        (greedy heuristic over trait coverage).
        """
        best_q_idx = None
        best_need_score = -1.0

        for idx, q in enumerate(self.questions):
            if self._question_already_asked(q["question"]):
                continue

            needed = 0.0
            for trait in q.get("covered_traits", []):
                if trait not in self.user_preferences:
                    needed += 1.0
                else:
                    # If we are close to neutral (3), allow a small weight to refine it.
                    if abs(self.user_preferences[trait] - 3.0) < 0.5:
                        needed += 0.3

            if needed > best_need_score:
                best_need_score = needed
                best_q_idx = idx

        if best_q_idx is None or best_need_score <= 0:
            return None

        qtext = self.questions[best_q_idx]["question"]
        self.conversation_history.append({"role": "bot", "message": qtext})
        return qtext

    def process_answer(self, answer: str) -> Dict:
        """
        Process a user answer:
        - Try direct A/B/C mapping for the last asked question,
        - Try mapping free text back to A/B/C,
        - Fallback to full-text extraction rules.
        """
        raw = answer.strip()
        upper = raw.upper()

        self.conversation_history.append({"role": "user", "message": raw})
        trait_updates: Dict[str, float] = {}

        # Find the last question asked by the bot
        last_bot_q_text = None
        for h in reversed(self.conversation_history[:-1]):
            if h["role"] == "bot":
                last_bot_q_text = h["message"]
                break

        last_q = None
        if last_bot_q_text is not None:
            for q in self.questions:
                if q["question"] == last_bot_q_text:
                    last_q = q
                    break

        # 1) Direct A/B/C
        if upper in ["A", "B", "C"] and last_q is not None:
            trait_updates = last_q["trait_mapping"].get(upper, {})

        # 2) Free text → A/B/C
        if not trait_updates and last_q is not None:
            opt = map_answer_to_option(last_q["id"], raw)
            if opt is not None:
                trait_updates = last_q["trait_mapping"].get(opt, {})

        # 3) Full text extraction
        if not trait_updates:
            trait_updates = extract_traits_from_text(raw)

        if not trait_updates:
            return {
                "status": "error",
                "message": "I did not fully understand. Please add more details or answer A/B/C."
            }

        # Aggregate preferences by averaging if the same trait is updated multiple times
        for trait, val in trait_updates.items():
            if trait in self.user_preferences:
                self.user_preferences[trait] = (self.user_preferences[trait] + val) / 2.0
            else:
                self.user_preferences[trait] = float(val)

        return {"status": "success", "message": "Got it, thanks. Let's continue."}

    def is_conversation_complete(self) -> bool:
        """
        Heuristic: consider the conversation 'good enough' when at least
        5 important traits have been explicitly set.
        """
        important_traits = [
            "Energy Level",
            "Good With Young Children",
            "Trainability Level",
            "Adaptability Level",
            "Coat Grooming Frequency",
            "Watchdog/Protective Nature",
            "Barking Level",
        ]
        covered = sum(1 for t in important_traits if t in self.user_preferences)
        return covered >= 5

    def get_recommendations(self, top_n: int = 3) -> pd.DataFrame:
        """
        Score each breed by trait similarity:
        similarity = 4 - |breed_value - preferred_value|
        Sum over all traits present in user_preferences, then normalize to 0–100.
        """
        if not self.user_preferences:
            return pd.DataFrame()

        scores = []
        for _, row in self.breed_data.iterrows():
            score = 0.0
            max_score = 0.0
            for trait, pref in self.user_preferences.items():
                if trait in row.index:
                    try:
                        v = float(row[trait])
                        pref = float(pref)
                    except (TypeError, ValueError):
                        continue
                    diff = abs(v - pref)
                    sim = 4 - diff
                    score += sim
                    max_score += 4

            match_pct = (score / max_score) * 100.0 if max_score > 0 else 0.0
            scores.append({
                "Breed": row["Breed"],
                "Match_Score": match_pct,
                "Raw_Score": score,
            })

        rec = pd.DataFrame(scores).sort_values("Match_Score", ascending=False)
        top = rec.head(top_n).reset_index(drop=True)
        result = top.merge(self.breed_data, on="Breed", how="left")
        return result

    # ---------- Trait description integration (trait_description.csv) ----------

    def _describe_trait_level(self, trait_name: str, score: float) -> Optional[str]:
        """
        Convert (trait_name, score) into a short human-readable sentence
        using trait_description.csv semantics:

        - score <= 2 → Trait_1
        - score >= 4 → Trait_5
        - otherwise → generic sentence based on Description
        """
        meta = self.trait_desc_lookup.get(trait_name)
        if meta is None:
            return None

        try:
            s = float(score)
        except (TypeError, ValueError):
            return None

        low_label = meta.get("Trait_1")
        high_label = meta.get("Trait_5")
        desc = meta.get("Description")

        if s <= 2 and low_label:
            return low_label
        if s >= 4 and high_label:
            return high_label

        if desc:
            return f"Moderate level: {desc}"
        return None

    def describe_breed(self, breed_row: pd.Series) -> str:
        """
        Produce a human-readable explanation combining:
        - A high-level summary (energy, affection, trainability, grooming),
        - A detailed trait overview driven by trait_description.csv.
        """
        name = breed_row["Breed"]
        energy = float(breed_row.get("Energy Level", 3))
        affection = float(breed_row.get("Affectionate With Family", 3))
        train = float(breed_row.get("Trainability Level", 3))
        groom = float(breed_row.get("Coat Grooming Frequency", 3))

        parts: List[str] = [f"🐕 **{name}**"]

        # High-level summary (fallback text)
        if energy >= 4:
            parts.append("⚡ Very energetic – ideal for an active owner.")
        elif energy >= 3:
            parts.append("⚡ Moderate energy – good balance between play and rest.")
        else:
            parts.append("⚡ Rather calm – suitable for a quieter lifestyle.")

        if affection >= 4:
            parts.append("❤️ Very affectionate and close to its family.")
        elif affection >= 3:
            parts.append("❤️ Affectionate and loyal.")
        else:
            parts.append("❤️ More independent in character.")

        if train >= 4:
            parts.append("🎓 Easy to train – good choice for beginners.")
        elif train >= 3:
            parts.append("🎓 Learns well with some patience.")
        else:
            parts.append("🎓 More independent – better for experienced owners.")

        if groom >= 4:
            parts.append("✂️ Requires frequent grooming.")
        elif groom >= 3:
            parts.append("✂️ Moderate grooming needs.")
        else:
            parts.append("✂️ Easy-care coat with minimal grooming.")

        # Detailed trait overview driven by trait_description.csv
        traits_for_detail = [
            ("Affectionate With Family", affection),
            ("Good With Young Children", float(breed_row.get("Good With Young Children", 3))),
            ("Good With Other Dogs", float(breed_row.get("Good With Other Dogs", 3))),
            ("Energy Level", energy),
            ("Barking Level", float(breed_row.get("Barking Level", 3))),
            ("Trainability Level", train),
            ("Watchdog/Protective Nature", float(breed_row.get("Watchdog/Protective Nature", 3))),
            ("Coat Grooming Frequency", groom),
            ("Shedding Level", float(breed_row.get("Shedding Level", 3))),
        ]

        enriched_blocks: List[str] = []
        for trait_name, score in traits_for_detail:
            label = self._describe_trait_level(trait_name, score)
            if label:
                enriched_blocks.append(f"- **{trait_name}**: {label}")

        if enriched_blocks:
            parts.append("\nDetailed trait overview:")
            parts.extend(enriched_blocks)

        return "\n".join(parts)


# =====================================================================
# 8. Rendering recommendations with images in the notebook
# =====================================================================

def render_recommendations_with_images(
    recs: pd.DataFrame,
    bot: DogChatbot,
    max_images_per_breed: int = 4
) -> None:
    """
    Render the top recommendations as HTML:
    - medal and match score,
    - up to 4 images per breed,
    - rich textual explanation from DogBot.
    """
    medals = ["🥇", "🥈", "🥉"]

    for idx, row in recs.iterrows():
        breed_name = row["Breed"]
        score = row["Match_Score"]
        urls = get_image_urls_for_breed(breed_name, max_images=max_images_per_breed)

        images_html = "".join(
            f"""
            <img src="{url}" 
                 style="width: 230px; height: 230px; object-fit: cover; 
                        border-radius: 10px; margin: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.2);"
                 onerror="this.style.display='none';">
            """
            for url in urls
        )

        desc = bot.describe_breed(row).replace("\n", "<br>")

        html = f"""
        <div style="border: 3px solid #667eea; border-radius: 15px; padding: 25px; 
                    margin: 30px 0; background: #f8f9fa;">
            
            <h2 style="color: #667eea; margin: 0 0 10px 0; text-align: center;">
                {medals[idx]} {breed_name} – {score:.1f}% match
            </h2>
            
            <div style="text-align: center; margin: 20px 0; display: flex; 
                        justify-content: center; flex-wrap: wrap; gap: 10px;">
                {images_html}
            </div>
            
            <div style="text-align: left; margin-top: 20px; padding-top: 10px; border-top: 1px solid #ddd;">
                <p style="font-size: 14px; color:#333; line-height:1.5;">
                    {desc}
                </p>
            </div>
        </div>
        """
        display(HTML(html))


# =====================================================================
# 9. Interactive run inside the notebook
# =====================================================================

bot = DogChatbot(breed_data, trait_descriptions)

print(bot.greet())

while not bot.is_conversation_complete():
    q = bot.ask_next_question()
    if q is None:
        break
    print()
    print(q)

    while True:
        user_answer = input("Your answer: ")
        res = bot.process_answer(user_answer)
        print(res["message"])
        if res["status"] == "success":
            break
        else:
            print("(You can answer A/B/C or rephrase your answer.)")

print("\n✅ Enough information collected, computing recommendations...\n")
recs = bot.get_recommendations(top_n=3)
display(recs[["Breed", "Match_Score"]])

print("\n🎨 Rendering recommendations with images (GitHub-only + debug logs in console)\n")
render_recommendations_with_images(recs, bot, max_images_per_breed=4)
