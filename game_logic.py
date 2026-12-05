"""Core game logic for the Hangman Game application.

Manages the curated multi-category word database, difficulty filtering,
non-repeating word selection, question-based hints, input validation,
guess processing, and win/loss status checks.
"""

import random

ALL_CATEGORIES: str = "All Categories"

CATEGORIES: list[str] = [
    "Animals",
    "Food and Drinks",
    "Countries and Places",
    "Sports",
    "Technology",
    "Nature and Environment",
    "Science",
    "Professions",
    "Everyday Objects",
    "Transportation",
    "Movies and Entertainment",
    "Programming and Computer Science",
]

CATEGORY_OPTIONS: list[str] = [ALL_CATEGORIES, *CATEGORIES]

DIFFICULTIES: list[str] = ["EASY", "MEDIUM", "HARD"]

# Maximum number of incorrect guesses allowed before losing across all difficulties.
MAX_INCORRECT_GUESSES: int = 6

# Ordered English alphabet used for validation and UI controls.
ALPHABET: str = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _make_entry(word: str, category: str, difficulty: str, hint: str) -> dict[str, str]:
    """Build a normalized word database entry."""
    return {
        "word": word.strip().upper(),
        "category": category,
        "difficulty": difficulty.strip().upper(),
        "hint": hint.strip(),
    }


# Curated database of 144 unique words (12 per category: 4 EASY, 4 MEDIUM, 4 HARD).
WORD_DATABASE: list[dict[str, str]] = [
    # 1. Animals
    _make_entry("PANDA", "Animals", "EASY", "Which black-and-white bear mainly eats bamboo?"),
    _make_entry("TIGER", "Animals", "EASY", "Which large striped wild cat is native to Asia?"),
    _make_entry("ZEBRA", "Animals", "EASY", "Which African mammal looks like a horse with black and white stripes?"),
    _make_entry("KOALA", "Animals", "EASY", "Which tree-dwelling Australian marsupial feeds on eucalyptus leaves?"),
    _make_entry("ELEPHANT", "Animals", "MEDIUM", "Which large land animal is famous for its long trunk?"),
    _make_entry("DOLPHIN", "Animals", "MEDIUM", "Which intelligent ocean mammal is known for playful leaps and clicks?"),
    _make_entry("GIRAFFE", "Animals", "MEDIUM", "Which spotted mammal is the tallest living creature on land?"),
    _make_entry("PENGUIN", "Animals", "MEDIUM", "Which black-and-white flightless bird thrives in icy southern seas?"),
    _make_entry("CHEETAH", "Animals", "HARD", "Which spotted big cat is the fastest sprinter on land?"),
    _make_entry("KANGAROO", "Animals", "HARD", "Which hopping Australian animal carries its young in a pouch?"),
    _make_entry("CROCODILE", "Animals", "HARD", "Which large aquatic reptile has powerful jaws and armored scales?"),
    _make_entry("CHAMELEON", "Animals", "HARD", "Which lizard can shift its skin color and move its eyes independently?"),

    # 2. Food and Drinks
    _make_entry("PIZZA", "Food and Drinks", "EASY", "Which popular Italian dish is usually topped with cheese and baked in an oven?"),
    _make_entry("BREAD", "Food and Drinks", "EASY", "Which staple baked food is made from flour, yeast, and water?"),
    _make_entry("APPLE", "Food and Drinks", "EASY", "Which crisp orchard fruit grows in red, green, and yellow varieties?"),
    _make_entry("MANGO", "Food and Drinks", "EASY", "Which sweet golden tropical fruit has a single large flat pit inside?"),
    _make_entry("BURGER", "Food and Drinks", "MEDIUM", "Which grilled patty served inside a sliced bun is a classic diner meal?"),
    _make_entry("PANCAKE", "Food and Drinks", "MEDIUM", "Which flat round breakfast cake is cooked on a griddle and topped with syrup?"),
    _make_entry("POPCORN", "Food and Drinks", "MEDIUM", "Which puffy snack bursts open from heated corn kernels?"),
    _make_entry("SANDWICH", "Food and Drinks", "MEDIUM", "Which portable meal places fillings between two slices of bread?"),
    _make_entry("CHOCOLATE", "Food and Drinks", "HARD", "Which sweet treat is crafted from roasted cacao beans?"),
    _make_entry("STRAWBERRY", "Food and Drinks", "HARD", "Which bright red heart-shaped fruit has tiny seeds on its outer skin?"),
    _make_entry("WATERMELON", "Food and Drinks", "HARD", "Which huge green-striped summer fruit has sweet red flesh inside?"),
    _make_entry("CROISSANT", "Food and Drinks", "HARD", "Which flaky crescent-shaped French pastry is layered with butter?"),

    # 3. Countries and Places
    _make_entry("JAPAN", "Countries and Places", "EASY", "Which Asian country is famous for Mount Fuji and cherry blossoms?"),
    _make_entry("INDIA", "Countries and Places", "EASY", "Which South Asian nation is home to the Taj Mahal?"),
    _make_entry("EGYPT", "Countries and Places", "EASY", "Which North African country is known for the Nile River and ancient pyramids?"),
    _make_entry("ITALY", "Countries and Places", "EASY", "Which boot-shaped European country is home to Rome and Venice?"),
    _make_entry("BRAZIL", "Countries and Places", "MEDIUM", "Which South American nation holds most of the Amazon rainforest?"),
    _make_entry("CANADA", "Countries and Places", "MEDIUM", "Which northern country features a red maple leaf on its flag?"),
    _make_entry("GERMANY", "Countries and Places", "MEDIUM", "Which central European country has Berlin as its capital?"),
    _make_entry("ICELAND", "Countries and Places", "MEDIUM", "Which Nordic island nation is famous for geysers, glaciers, and the Northern Lights?"),
    _make_entry("AUSTRALIA", "Countries and Places", "HARD", "Which island continent is famous for the Outback and the Great Barrier Reef?"),
    _make_entry("SINGAPORE", "Countries and Places", "HARD", "Which Southeast Asian city-state sits at the southern tip of the Malay Peninsula?"),
    _make_entry("ARGENTINA", "Countries and Places", "HARD", "Which South American country is famous for tango and Patagonia?"),
    _make_entry("SWITZERLAND", "Countries and Places", "HARD", "Which Alpine European country is renowned for watches, neutrality, and mountain peaks?"),

    # 4. Sports
    _make_entry("TENNIS", "Sports", "EASY", "Which racket sport is played across a low net at Wimbledon?"),
    _make_entry("HOCKEY", "Sports", "EASY", "Which fast team game uses curved sticks to hit a puck or small sphere into a net?"),
    _make_entry("BOXING", "Sports", "EASY", "Which combat sport involves two gloved fighters inside a roped ring?"),
    _make_entry("GOLF", "Sports", "EASY", "Which outdoor club game aims to sink a dimpled sphere into 18 holes?"),
    _make_entry("CRICKET", "Sports", "MEDIUM", "Which sport uses a bat, ball, and wickets?"),
    _make_entry("FOOTBALL", "Sports", "MEDIUM", "Which global team sport is played on a grass pitch where players score goals?"),
    _make_entry("SWIMMING", "Sports", "MEDIUM", "Which aquatic sport races athletes across lanes of water?"),
    _make_entry("ARCHERY", "Sports", "MEDIUM", "Which precision sport involves shooting arrows at a ringed target with a bow?"),
    _make_entry("BADMINTON", "Sports", "HARD", "Which racket sport sends a feathered shuttlecock flying over a high net?"),
    _make_entry("VOLLEYBALL", "Sports", "HARD", "Which team sport involves hitting a sphere back and forth over a high net without catching it?"),
    _make_entry("BASKETBALL", "Sports", "HARD", "Which court sport challenges two teams of five to shoot through an elevated hoop?"),
    _make_entry("GYMNASTICS", "Sports", "HARD", "Which athletic discipline showcases flips, balance beams, and floor routines?"),

    # 5. Technology
    _make_entry("LAPTOP", "Technology", "EASY", "Which portable personal computer folds shut for travel?"),
    _make_entry("CAMERA", "Technology", "EASY", "Which device captures still photographs or video using a lens?"),
    _make_entry("TABLET", "Technology", "EASY", "Which flat handheld touchscreen device sits between a phone and a notebook PC?"),
    _make_entry("ROUTER", "Technology", "EASY", "Which networking box directs Wi-Fi traffic between your home devices and the web?"),
    _make_entry("KEYBOARD", "Technology", "MEDIUM", "Which computer input device contains rows of labeled buttons used for typing?"),
    _make_entry("COMPUTER", "Technology", "MEDIUM", "Which programmable electronic machine processes data and runs applications?"),
    _make_entry("INTERNET", "Technology", "MEDIUM", "Which worldwide network connects billions of digital devices together?"),
    _make_entry("PRINTER", "Technology", "MEDIUM", "Which office machine transfers digital documents onto physical paper?"),
    _make_entry("BLUETOOTH", "Technology", "HARD", "Which short-range wireless standard links speakers and accessories without cables?"),
    _make_entry("ROBOTICS", "Technology", "HARD", "Which engineering field designs automated machines that can sense and act?"),
    _make_entry("SMARTPHONE", "Technology", "HARD", "Which pocket-sized touchscreen device combines calling, messaging, and mobile apps?"),
    _make_entry("HEADPHONES", "Technology", "HARD", "Which wearable audio accessory lets you listen to music privately over your ears?"),

    # 6. Nature and Environment
    _make_entry("OCEAN", "Nature and Environment", "EASY", "What vast body of salt water covers most of Earth's surface?"),
    _make_entry("RIVER", "Nature and Environment", "EASY", "What flowing freshwater stream winds across land toward a sea or lake?"),
    _make_entry("FOREST", "Nature and Environment", "EASY", "What dense ecosystem is filled with tall trees, shade, and wildlife?"),
    _make_entry("DESERT", "Nature and Environment", "EASY", "What dry landscape receives very little rainfall throughout the year?"),
    _make_entry("MOUNTAIN", "Nature and Environment", "MEDIUM", "What towering landform rises steeply above the surrounding terrain?"),
    _make_entry("RAINBOW", "Nature and Environment", "MEDIUM", "Which colorful seven-band arc appears in the sky when sunlight meets mist?"),
    _make_entry("VOLCANO", "Nature and Environment", "MEDIUM", "What natural formation can release lava, ash, and gases?"),
    _make_entry("GLACIER", "Nature and Environment", "MEDIUM", "What slow-moving river of compacted ice forms in cold polar or alpine regions?"),
    _make_entry("WATERFALL", "Nature and Environment", "HARD", "What natural cascade occurs when a river plunges steeply over a rocky cliff?"),
    _make_entry("ECOSYSTEM", "Nature and Environment", "HARD", "What biological community includes living organisms interacting with their physical surroundings?"),
    _make_entry("HURRICANE", "Nature and Environment", "HARD", "What powerful rotating tropical storm forms over warm ocean waters?"),
    _make_entry("ATMOSPHERE", "Nature and Environment", "HARD", "What protective blanket of gases surrounds our planet?"),

    # 7. Science
    _make_entry("ATOM", "Science", "EASY", "What tiny building block of matter has a nucleus surrounded by orbiting particles?"),
    _make_entry("PLANET", "Science", "EASY", "What large celestial body orbits a star without producing its own light?"),
    _make_entry("OXYGEN", "Science", "EASY", "Which essential gas in the air do humans and animals breathe to survive?"),
    _make_entry("MAGNET", "Science", "EASY", "Which object produces an invisible field that attracts iron and steel?"),
    _make_entry("GRAVITY", "Science", "MEDIUM", "Which fundamental force keeps planets in orbit and pulls objects toward Earth?"),
    _make_entry("MOLECULE", "Science", "MEDIUM", "What chemical group forms when two or more atoms bond together?"),
    _make_entry("ELECTRON", "Science", "MEDIUM", "Which negatively charged subatomic particle orbits an atomic nucleus?"),
    _make_entry("ECLIPSE", "Science", "MEDIUM", "What astronomical event happens when one celestial body casts its shadow on another?"),
    _make_entry("TELESCOPE", "Science", "HARD", "Which optical instrument lets astronomers observe distant stars and galaxies?"),
    _make_entry("MICROSCOPE", "Science", "HARD", "Which laboratory instrument magnifies tiny cells invisible to the naked eye?"),
    _make_entry("THERMOMETER", "Science", "HARD", "Which scientific instrument measures how hot or cold something is?"),
    _make_entry("HYPOTHESIS", "Science", "HARD", "What testable educated explanation do scientists propose before running an experiment?"),

    # 8. Professions
    _make_entry("DOCTOR", "Professions", "EASY", "Which professional diagnoses illnesses and treats patients?"),
    _make_entry("PILOT", "Professions", "EASY", "Which trained specialist flies aircraft from the cockpit?"),
    _make_entry("CHEF", "Professions", "EASY", "Which culinary professional plans menus and leads a restaurant kitchen?"),
    _make_entry("NURSE", "Professions", "EASY", "Which healthcare caregiver assists patients and monitors recovery in clinics?"),
    _make_entry("TEACHER", "Professions", "MEDIUM", "Which educator guides students and explains lessons in a classroom?"),
    _make_entry("ENGINEER", "Professions", "MEDIUM", "Which specialist applies math and science to design bridges, machines, or systems?"),
    _make_entry("LAWYER", "Professions", "MEDIUM", "Which legal professional advises clients and argues cases in court?"),
    _make_entry("SCIENTIST", "Professions", "MEDIUM", "Which researcher conducts experiments to discover how the natural world works?"),
    _make_entry("ARCHITECT", "Professions", "HARD", "Which licensed designer plans the structure and appearance of buildings?"),
    _make_entry("JOURNALIST", "Professions", "HARD", "Which writer investigates current events and reports news stories?"),
    _make_entry("PHOTOGRAPHER", "Professions", "HARD", "Which visual artist uses lenses and lighting to capture memorable images?"),
    _make_entry("ASTRONOMER", "Professions", "HARD", "Which researcher studies stars, galaxies, and phenomena beyond Earth?"),

    # 9. Everyday Objects
    _make_entry("CLOCK", "Everyday Objects", "EASY", "Which household device tracks hours and minutes throughout the day?"),
    _make_entry("CANDLE", "Everyday Objects", "EASY", "Which wax stick has a central wick that burns to give gentle light?"),
    _make_entry("MIRROR", "Everyday Objects", "EASY", "Which smooth reflective surface shows your image when you stand before it?"),
    _make_entry("LAMP", "Everyday Objects", "EASY", "Which bedside or desk fixture holds a bulb to brighten a room?"),
    _make_entry("UMBRELLA", "Everyday Objects", "MEDIUM", "What folding object do people hold overhead to stay dry in the rain?"),
    _make_entry("BACKPACK", "Everyday Objects", "MEDIUM", "Which fabric bag with two shoulder straps carries books or travel gear?"),
    _make_entry("SCISSORS", "Everyday Objects", "MEDIUM", "Which two-bladed hand tool is used for cutting paper or cloth?"),
    _make_entry("BICYCLE", "Everyday Objects", "MEDIUM", "Which human-powered two-wheeler moves forward when you push the pedals?"),
    _make_entry("SUITCASE", "Everyday Objects", "HARD", "Which sturdy handled luggage holds folded clothes on a trip?"),
    _make_entry("CALENDAR", "Everyday Objects", "HARD", "Which chart organizes the year into months, weeks, and days?"),
    _make_entry("FLASHLIGHT", "Everyday Objects", "HARD", "Which handheld battery-powered beam helps you see in the dark?"),
    _make_entry("BINOCULARS", "Everyday Objects", "HARD", "Which dual-lens handheld viewer helps birdwatchers spot distant sights?"),

    # 10. Transportation
    _make_entry("TRAIN", "Transportation", "EASY", "Which connected string of railcars travels along steel tracks?"),
    _make_entry("SHIP", "Transportation", "EASY", "Which large ocean vessel carries cargo or passengers across seas?"),
    _make_entry("TRUCK", "Transportation", "EASY", "Which heavy road vehicle hauls freight and deliveries along highways?"),
    _make_entry("FERRY", "Transportation", "EASY", "Which boat regularly carries passengers and cars across a harbor or strait?"),
    _make_entry("AIRPLANE", "Transportation", "MEDIUM", "Which winged flying vehicle carries passengers across continents?"),
    _make_entry("SCOOTER", "Transportation", "MEDIUM", "Which nimble small-wheeled ride is propelled by kicking or a compact motor?"),
    _make_entry("TRACTOR", "Transportation", "MEDIUM", "Which rugged farm vehicle has huge rear tires for pulling plows?"),
    _make_entry("SUBWAY", "Transportation", "MEDIUM", "Which underground urban railway speeds commuters beneath busy city streets?"),
    _make_entry("HELICOPTER", "Transportation", "HARD", "Which aircraft uses spinning overhead rotor blades to hover and lift vertically?"),
    _make_entry("SUBMARINE", "Transportation", "HARD", "Which sealed naval vessel is built to dive and cruise deep underwater?"),
    _make_entry("MOTORCYCLE", "Transportation", "HARD", "Which two-wheeled engine-powered vehicle is ridden on open roads?"),
    _make_entry("AMBULANCE", "Transportation", "HARD", "Which emergency vehicle rushes medical crews and patients to a hospital?"),

    # 11. Movies and Entertainment
    _make_entry("CINEMA", "Movies and Entertainment", "EASY", "Where do audiences gather in a darkened hall to watch films on a big screen?"),
    _make_entry("COMEDY", "Movies and Entertainment", "EASY", "Which lighthearted film or stage genre aims to make audiences laugh?"),
    _make_entry("GUITAR", "Movies and Entertainment", "EASY", "Which six-stringed musical instrument is played by strumming or plucking?"),
    _make_entry("DRAMA", "Movies and Entertainment", "EASY", "Which serious storytelling genre focuses on emotional conflict and character?"),
    _make_entry("DANCING", "Movies and Entertainment", "MEDIUM", "Which performing art expresses rhythm and music through body movement?"),
    _make_entry("THEATRE", "Movies and Entertainment", "MEDIUM", "Which venue stages live plays and performances in front of an audience?"),
    _make_entry("CONCERT", "Movies and Entertainment", "MEDIUM", "What live musical event features singers or bands performing on stage?"),
    _make_entry("CARTOON", "Movies and Entertainment", "MEDIUM", "Which illustrated humorous show or comic uses drawn characters?"),
    _make_entry("ANIMATION", "Movies and Entertainment", "HARD", "Which filmmaking technique brings drawn or digital characters to life frame by frame?"),
    _make_entry("ORCHESTRA", "Movies and Entertainment", "HARD", "Which large ensemble of strings, brass, and percussion is led by a conductor?"),
    _make_entry("DOCUMENTARY", "Movies and Entertainment", "HARD", "Which non-fiction film explores real-life events, people, or history?"),
    _make_entry("SOUNDTRACK", "Movies and Entertainment", "HARD", "What collection of recorded music accompanies a film or video game?"),

    # 12. Programming and Computer Science
    _make_entry("PYTHON", "Programming and Computer Science", "EASY", "Which popular programming language is named after a British comedy group?"),
    _make_entry("CODING", "Programming and Computer Science", "EASY", "What everyday word describes writing instructions in a computer language?"),
    _make_entry("BINARY", "Programming and Computer Science", "EASY", "Which base-two number system uses only the digits 0 and 1?"),
    _make_entry("SYNTAX", "Programming and Computer Science", "EASY", "What term describes the grammar rules of a programming language?"),
    _make_entry("DATABASE", "Programming and Computer Science", "MEDIUM", "What structured system stores, organizes, and retrieves large collections of records?"),
    _make_entry("SOFTWARE", "Programming and Computer Science", "MEDIUM", "What term describes the programs and applications that run on hardware?"),
    _make_entry("NETWORK", "Programming and Computer Science", "MEDIUM", "What interconnected group of computers shares files, messages, and resources?"),
    _make_entry("VARIABLE", "Programming and Computer Science", "MEDIUM", "What named container holds a value that can change while code runs?"),
    _make_entry("ALGORITHM", "Programming and Computer Science", "HARD", "What step-by-step logical procedure solves a computational problem?"),
    _make_entry("JAVASCRIPT", "Programming and Computer Science", "HARD", "Which widely used web language adds interactive behavior inside browser pages?"),
    _make_entry("FRAMEWORK", "Programming and Computer Science", "HARD", "What reusable code foundation provides structure for building applications?"),
    _make_entry("ENCRYPTION", "Programming and Computer Science", "HARD", "Which security process scrambles readable data into ciphered form?"),
]

# Fast lookup table keyed by uppercase word.
WORD_BY_NAME: dict[str, dict[str, str]] = {
    entry["word"]: entry for entry in WORD_DATABASE
}

# Flat list of all available words (kept for compatibility).
WORD_LIST: list[str] = [entry["word"] for entry in WORD_DATABASE]


def normalize_difficulty(difficulty: str | None) -> str | None:
    """Validate and normalize a difficulty level ('EASY', 'MEDIUM', 'HARD')."""
    if difficulty is None:
        return None
    cleaned = str(difficulty).strip().upper()
    if cleaned not in DIFFICULTIES:
        raise ValueError(f"Unsupported difficulty '{difficulty}'. Choose from {DIFFICULTIES}.")
    return cleaned


def normalize_category(category: str | None) -> str:
    """Validate and normalize a category name."""
    if category is None:
        return ALL_CATEGORIES
    cleaned = str(category).strip()
    if cleaned not in CATEGORY_OPTIONS:
        raise ValueError(f"Unsupported category '{category}'.")
    return cleaned


def get_filtered_entries(
    category: str = ALL_CATEGORIES,
    difficulty: str | None = None,
) -> list[dict[str, str]]:
    """Return word entries filtered by category and optional difficulty."""
    valid_category = normalize_category(category)
    valid_difficulty = normalize_difficulty(difficulty)

    filtered: list[dict[str, str]] = []
    for entry in WORD_DATABASE:
        if valid_category != ALL_CATEGORIES and entry["category"] != valid_category:
            continue
        if valid_difficulty is not None and entry["difficulty"] != valid_difficulty:
            continue
        filtered.append(entry)
    return filtered


def get_hint(word: str) -> str:
    """Return the question-based hint associated with a word in the database."""
    normalized = str(word).strip().upper()
    if normalized in WORD_BY_NAME:
        return WORD_BY_NAME[normalized]["hint"]
    raise ValueError(f"No hint found for word '{word}'.")


def select_random_entry(
    category: str = ALL_CATEGORIES,
    difficulty: str | None = None,
    used_words: set[str] | None = None,
    last_word: str | None = None,
) -> dict[str, str]:
    """Select a random entry from the matching pool without repeating until exhausted."""
    pool = get_filtered_entries(category=category, difficulty=difficulty)
    if not pool:
        raise ValueError(
            f"No words available for category='{category}' and difficulty='{difficulty}'."
        )

    if used_words is None:
        return random.choice(pool)

    available = [entry for entry in pool if entry["word"] not in used_words]
    if not available:
        # Reset only the words belonging to the exhausted pool.
        pool_words = {entry["word"] for entry in pool}
        used_words.difference_update(pool_words)
        available = list(pool)
        if last_word and len(available) > 1:
            non_immediate = [entry for entry in available if entry["word"] != last_word]
            if non_immediate:
                available = non_immediate

    chosen = random.choice(available)
    used_words.add(chosen["word"])
    return chosen


def select_random_word(
    word_list: list[str] | None = None,
    category: str = ALL_CATEGORIES,
    difficulty: str | None = None,
    used_words: set[str] | None = None,
) -> str:
    """Select and return a random uppercase word."""
    if word_list is not None:
        if not word_list:
            raise ValueError("Word list cannot be empty.")
        return str(random.choice(word_list)).strip().upper()

    entry = select_random_entry(
        category=category,
        difficulty=difficulty,
        used_words=used_words,
    )
    return entry["word"]


def get_extra_hint(secret_word: str) -> str:
    """Return a non-letter clue (word length, vowel count, and letter repetition)."""
    normalized = str(secret_word).strip().upper()
    vowel_count = sum(1 for ch in normalized if ch in "AEIOU")
    vowel_word = "vowel" if vowel_count == 1 else "vowels"
    repeat_note = (
        "includes a repeated letter"
        if len(set(normalized)) < len(normalized)
        else "has no repeated letters"
    )
    return (
        f"This {len(normalized)}-letter word has {vowel_count} A-E-I-O-U "
        f"{vowel_word} and {repeat_note}."
    )


def create_new_game(
    secret_word: str | None = None,
    category: str = ALL_CATEGORIES,
    difficulty: str | None = "MEDIUM",
    used_words: set[str] | None = None,
    hint: str | None = None,
    last_word: str | None = None,
) -> dict:
    """Create and return a fresh game state dictionary for a new round."""
    selected_category = normalize_category(category)
    selected_difficulty = normalize_difficulty(difficulty) if difficulty is not None else "MEDIUM"

    if secret_word is None:
        entry = select_random_entry(
            category=selected_category,
            difficulty=difficulty,
            used_words=used_words,
            last_word=last_word,
        )
        chosen_word = entry["word"]
        word_category = entry["category"]
        word_difficulty = entry["difficulty"]
        word_hint = entry["hint"]
    else:
        chosen_word = str(secret_word).strip().upper()
        if not chosen_word:
            raise ValueError("Secret word cannot be empty.")
        if chosen_word in WORD_BY_NAME:
            entry = WORD_BY_NAME[chosen_word]
            word_category = entry["category"]
            word_difficulty = entry["difficulty"]
            word_hint = hint if hint is not None else entry["hint"]
        else:
            word_category = selected_category if selected_category != ALL_CATEGORIES else "General"
            word_difficulty = selected_difficulty
            word_hint = (
                hint
                if hint is not None
                else f"Which {len(chosen_word)}-letter word matches the clues?"
            )

    return {
        "secret_word": chosen_word,
        "category": word_category,
        "selected_category": selected_category,
        "difficulty": word_difficulty,
        "selected_difficulty": selected_difficulty,
        "question": word_hint,
        "hint": word_hint,
        "extra_hint": get_extra_hint(chosen_word),
        "hint_shown": False,
        "guessed_letters": set(),
        "guessed_order": [],
        "incorrect_guesses": 0,
        "max_incorrect": MAX_INCORRECT_GUESSES,
        "status": "playing",
        "feedback_message": "",
        "feedback_type": "info",
    }


def reveal_hint(game_state: dict) -> dict:
    """Reveal the question-based hint without reducing remaining attempts."""
    game_state["hint_shown"] = True
    return game_state


def validate_guess(raw_input: str, guessed_letters: set[str]) -> tuple[bool, str, str]:
    """Validate a player's letter guess.

    Returns:
        A tuple of (is_valid, normalized_letter, error_or_warning_message).
    """
    try:
        cleaned_input = raw_input.strip().upper()
    except AttributeError:
        return False, "", "Invalid input. Please enter an English letter (A-Z)."

    if not cleaned_input:
        return False, "", "Please enter a letter from A to Z."

    if len(cleaned_input) != 1:
        return False, "", "Please enter only one letter at a time."

    # Restrict strictly to English alphabet characters A-Z.
    if not ("A" <= cleaned_input <= "Z"):
        return False, "", "Invalid input. Only English letters (A-Z) are allowed."

    if cleaned_input in guessed_letters:
        return False, cleaned_input, f"You already guessed '{cleaned_input}'. Try another letter."

    return True, cleaned_input, ""


def get_revealed_letters(secret_word: str, guessed_letters: set[str]) -> list[str]:
    """Return a list of characters with unguessed letters represented as '_'."""
    display_chars: list[str] = []
    for character in secret_word:
        if character in guessed_letters:
            display_chars.append(character)
        else:
            display_chars.append("_")
    return display_chars


def get_masked_word(secret_word: str, guessed_letters: set[str]) -> str:
    """Return the hidden word formatted with spaces between letters and blanks."""
    return " ".join(get_revealed_letters(secret_word, guessed_letters))


def get_remaining_attempts(
    incorrect_guesses: int,
    max_incorrect: int = MAX_INCORRECT_GUESSES,
) -> int:
    """Return the number of remaining incorrect guesses allowed."""
    return max(0, max_incorrect - incorrect_guesses)


def check_game_status(
    secret_word: str,
    guessed_letters: set[str],
    incorrect_guesses: int,
    max_incorrect: int = MAX_INCORRECT_GUESSES,
) -> str:
    """Determine whether the current game is 'won', 'lost', or still 'playing'."""
    all_letters_guessed = True
    for character in secret_word:
        if character not in guessed_letters:
            all_letters_guessed = False
            break

    if all_letters_guessed:
        return "won"
    if incorrect_guesses >= max_incorrect:
        return "lost"
    return "playing"


def process_guess(game_state: dict, raw_input: str) -> dict:
    """Process one player guess and return the updated game state dictionary."""
    if game_state.get("status") != "playing":
        game_state["feedback_message"] = "The round has ended. Click Play Again to start a new game."
        game_state["feedback_type"] = "info"
        return game_state

    guessed_letters: set[str] = game_state["guessed_letters"]
    is_valid, letter, validation_message = validate_guess(raw_input, guessed_letters)

    if not is_valid:
        game_state["feedback_message"] = validation_message
        game_state["feedback_type"] = "warning" if letter else "error"
        return game_state

    guessed_letters.add(letter)
    game_state["guessed_order"].append(letter)

    secret_word: str = game_state["secret_word"]
    max_incorrect: int = game_state.get("max_incorrect", MAX_INCORRECT_GUESSES)

    if letter in secret_word:
        new_status = check_game_status(
            secret_word,
            guessed_letters,
            game_state["incorrect_guesses"],
            max_incorrect,
        )
        game_state["status"] = new_status
        if new_status == "won":
            game_state["feedback_message"] = (
                f"Congratulations! You guessed the word {secret_word}."
            )
        else:
            game_state["feedback_message"] = f"Nice! '{letter}' is in the word."
        game_state["feedback_type"] = "success"
    else:
        game_state["incorrect_guesses"] += 1
        new_status = check_game_status(
            secret_word,
            guessed_letters,
            game_state["incorrect_guesses"],
            max_incorrect,
        )
        game_state["status"] = new_status
        if new_status == "lost":
            game_state["feedback_message"] = (
                f"Game over! You ran out of attempts. The word was {secret_word}."
            )
        else:
            remaining = get_remaining_attempts(game_state["incorrect_guesses"], max_incorrect)
            unit = "attempt" if remaining == 1 else "attempts"
            game_state["feedback_message"] = (
                f"'{letter}' is not in the word. {remaining} {unit} left."
            )
        game_state["feedback_type"] = "error"

    return game_state
