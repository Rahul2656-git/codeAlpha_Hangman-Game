# Hangman Game – Python Programming Project

A minimalist, interactive **Hangman Game** built with **Python**, **Streamlit**, and **Matplotlib** for the **CodeAlpha Python Programming Internship**.

Designed around a clean mathematical notebook aesthetic, the application pairs a subtle light-grey graph paper background with hand-drawn style black Hangman illustrations, electric-blue word indicators, **12 real-world word categories** (plus **All Categories**), **3 difficulty levels**, and an interactive **question-based hint system**.

---

## Project Objective

Build a simple, complete, and engaging general-purpose word guessing game where players choose a category and difficulty, optionally reveal a question-based hint, and uncover the hidden word one letter at a time before reaching six incorrect guesses.

---

## Features

- **Curated Multi-Category Word Database (144 Words)**: Includes **12 unique words per category** across 12 real-world topics, with no repeated words until the active category/difficulty pool is exhausted.
- **Category Selection**: Choose **All Categories** or play within any specific category:
  - Animals
  - Food and Drinks
  - Countries and Places
  - Sports
  - Technology
  - Nature and Environment
  - Science
  - Professions
  - Everyday Objects
  - Transportation
  - Movies and Entertainment
  - Programming and Computer Science
- **Three Difficulty Levels**:
  - **Easy**: Familiar, shorter words with straightforward question hints.
  - **Medium**: Moderately familiar, medium-length words with more specific clues.
  - **Hard**: Longer or more challenging vocabulary requiring broader knowledge.
  - *(Maximum incorrect guesses remain **6** across every difficulty level.)*
- **Automatic Question Prompt + Extra Hint (`SHOW HINT`)**: Every word has a dedicated question-style prompt shown immediately as soon as you start a round or select a category/difficulty (without revealing the answer or any letters). You can also click **SHOW HINT** for an extra non-letter clue (word length, vowel count, and letter repetition) at zero attempt cost.
- **Progressive Hangman Drawing**: Renders a seven-stage (0–6 incorrect guesses) black gallows and stick-figure illustration using Matplotlib with fixed coordinates and proportions.
- **Interactive Alphabet Grid & Keyboard Input**: Click letters on the responsive `A–Z` button grid or type a letter manually; guessed letters are automatically disabled and crossed out.
- **Input Validation**: Accepts only single English letters (`A–Z`), normalizes input to uppercase, rejects numbers/symbols/empty input, and ignores duplicate guesses without penalty.
- **Live Game Status & Instant Reset**: Displays incorrect guesses (`0/6`), remaining attempts, guessed letters, win/loss feedback, and reveals the full word on loss. Changing category, changing difficulty, or clicking **New Game** / **Play Again** starts a fresh round immediately via Streamlit `session_state`.

---

## Technologies Used

- **Python 3** – Core game logic, curated word database, category/difficulty filtering, input validation, and exception handling
- **Streamlit** – Web interface, dropdown selectors, interactive controls, and `session_state` persistence
- **Matplotlib** – Hand-drawn style gallows and progressive stick-figure illustration
- **Custom CSS** – Graph paper grid background and minimalist visual styling

---

## Project Structure

```text
codeAlpha_Hangman-Game/
│
├── app.py                # Main Streamlit application, selectors, hint UI, and session state
├── game_logic.py         # 144-word database, categories, difficulties, hints, validation
├── hangman_drawing.py    # Matplotlib gallows and progressive stick-figure rendering
├── test_hangman.py       # Automated unit and Streamlit AppTest suite
├── requirements.txt      # Python package dependencies
├── README.md             # Project documentation
└── .gitignore            # Git ignore rules for Python, venv, and temporary files
```

---

## Installation

1. Clone or download this repository and open the project directory:

   ```bash
   cd codeAlpha_Hangman-Game
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # macOS / Linux:
   source venv/bin/activate
   ```

3. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

---

## Execution

Run the Streamlit application with:

```bash
python -m streamlit run app.py
```

*(Using `python -m streamlit run app.py` works reliably even on Windows systems where Application Control policies block `venv\Scripts\streamlit.exe`.)*

Then open the local URL printed in the terminal (usually `http://localhost:8501`) in your web browser.

---

## Running Tests

Verify the word database, category and difficulty filtering, non-repeating word selection, question-based hints, Matplotlib drawing stages, and Streamlit UI interactions by running:

```bash
python -m unittest test_hangman.py -v
```

---

## Game Rules

1. Select a **Category** (or **All Categories**) and a **Difficulty** (`Easy`, `Medium`, or `Hard`).
2. The question for the selected word appears immediately so you know what you are trying to solve.
3. Optionally click **SHOW HINT** for an extra non-letter clue (word length, vowel count, and letter repetition) at 0 attempt cost.
4. Guess one English letter (`A–Z`) at a time using the button grid or typed input box.
5. **Correct guess**: All matching positions are revealed on the electric-blue underlines.
6. **Incorrect guess**: Incorrect attempts increase by `1` and a new body part is added to the Hangman drawing (Head → Body → Left Arm → Right Arm → Left Leg → Right Leg).
7. **Win**: Reveal all letters in the hidden word before reaching `6` incorrect guesses.
8. **Lose**: Reach `6` incorrect guesses; the full word is revealed and guessing stops until you click **Play Again** or change settings.
