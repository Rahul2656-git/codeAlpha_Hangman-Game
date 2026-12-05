"""Automated tests for the Hangman Game database, logic, drawing, and Streamlit UI.

Covers all 14 upgrade test requirements including category filtering,
difficulty levels, question-based hints, non-repeating word selection,
progressive Hangman drawing, and interactive Streamlit AppTest flows.
"""

import unittest
from streamlit.testing.v1 import AppTest

from game_logic import (
    ALL_CATEGORIES,
    CATEGORIES,
    CATEGORY_OPTIONS,
    DIFFICULTIES,
    MAX_INCORRECT_GUESSES,
    WORD_DATABASE,
    WORD_LIST,
    create_new_game,
    get_filtered_entries,
    get_hint,
    get_masked_word,
    get_remaining_attempts,
    process_guess,
    reveal_hint,
    select_random_entry,
    select_random_word,
)
from hangman_drawing import create_hangman_figure


class TestWordDatabaseAndFiltering(unittest.TestCase):
    """Tests for the curated 144-word database, categories, difficulties, and hints."""

    def test_01_and_02_categories_word_counts_and_uniqueness(self) -> None:
        expected_categories = [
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
        self.assertEqual(CATEGORIES, expected_categories)
        self.assertEqual(CATEGORY_OPTIONS, [ALL_CATEGORIES, *expected_categories])
        self.assertGreaterEqual(len(WORD_DATABASE), 80)

        # All words must be unique and pure A-Z uppercase letters.
        self.assertEqual(len(WORD_LIST), len(set(WORD_LIST)))
        for entry in WORD_DATABASE:
            word = entry["word"]
            self.assertTrue(word.isalpha() and word.isupper(), f"Invalid word: {word}")
            self.assertTrue(all("A" <= ch <= "Z" for ch in word), f"Non-ASCII word: {word}")

        # Every category must have >= 8 words and coverage in every difficulty.
        for category in CATEGORIES:
            cat_entries = get_filtered_entries(category=category)
            self.assertGreaterEqual(len(cat_entries), 8, f"Too few words in {category}")
            for diff in DIFFICULTIES:
                diff_entries = get_filtered_entries(category=category, difficulty=diff)
                self.assertGreaterEqual(
                    len(diff_entries),
                    3,
                    f"Missing words for {category} / {diff}",
                )

    def test_03_all_categories_draws_across_database(self) -> None:
        seen_categories = {
            select_random_entry(category=ALL_CATEGORIES, difficulty=None)["category"]
            for _ in range(80)
        }
        self.assertGreater(len(seen_categories), 5)

    def test_04_difficulty_filtering(self) -> None:
        for diff in DIFFICULTIES:
            entries = get_filtered_entries(category=ALL_CATEGORIES, difficulty=diff)
            self.assertGreater(len(entries), 0)
            self.assertTrue(all(e["difficulty"] == diff for e in entries))

            game = create_new_game(category=ALL_CATEGORIES, difficulty=diff)
            self.assertEqual(game["difficulty"], diff)
            self.assertEqual(game["max_incorrect"], MAX_INCORRECT_GUESSES)

    def test_05_every_word_has_valid_question_hint(self) -> None:
        for entry in WORD_DATABASE:
            word = entry["word"]
            hint = get_hint(word)
            self.assertTrue(hint.endswith("?"), f"Hint for {word} is not a question: {hint}")
            self.assertNotEqual(hint.lower(), entry["category"].lower())
            self.assertNotIn(word, hint.upper(), f"Hint leaks answer {word}: {hint}")

    def test_13_no_repeated_words_until_pool_exhausted(self) -> None:
        used_words: set[str] = set()
        pool = get_filtered_entries(category="Animals", difficulty="EASY")
        pool_words = {e["word"] for e in pool}

        drawn_first_cycle: list[str] = []
        for _ in range(len(pool)):
            entry = select_random_entry(
                category="Animals",
                difficulty="EASY",
                used_words=used_words,
            )
            drawn_first_cycle.append(entry["word"])

        # Every word in the pool was picked exactly once before any repeat.
        self.assertEqual(len(drawn_first_cycle), len(pool_words))
        self.assertEqual(set(drawn_first_cycle), pool_words)

        # Next draw resets the pool without crashing and picks a valid word.
        next_entry = select_random_entry(
            category="Animals",
            difficulty="EASY",
            used_words=used_words,
            last_word=drawn_first_cycle[-1],
        )
        self.assertIn(next_entry["word"], pool_words)
        if len(pool_words) > 1:
            self.assertNotEqual(next_entry["word"], drawn_first_cycle[-1])


class TestGameLogic(unittest.TestCase):
    """Unit tests for guess validation, hints, win/loss detection, and resets."""

    def test_07_showing_hint_does_not_reduce_attempts(self) -> None:
        game = create_new_game(secret_word="ELEPHANT")
        self.assertFalse(game["hint_shown"])
        self.assertEqual(game["hint"], get_hint("ELEPHANT"))

        reveal_hint(game)
        self.assertTrue(game["hint_shown"])
        self.assertEqual(game["incorrect_guesses"], 0)
        self.assertEqual(get_remaining_attempts(game["incorrect_guesses"]), 6)

        # Calling reveal_hint again keeps the exact same hint and attempts.
        first_hint = game["hint"]
        reveal_hint(game)
        self.assertEqual(game["hint"], first_hint)
        self.assertEqual(game["incorrect_guesses"], 0)

    def test_08_duplicate_and_invalid_guesses(self) -> None:
        game = create_new_game(secret_word="PYTHON")
        process_guess(game, "z")
        process_guess(game, "Z")
        self.assertEqual(game["incorrect_guesses"], 1)
        self.assertEqual(game["feedback_type"], "warning")

        for invalid in ["", " ", "5", "$", "AB", "é", None]:
            process_guess(game, invalid)  # type: ignore[arg-type]
            self.assertEqual(game["incorrect_guesses"], 1)
            self.assertEqual(game["feedback_type"], "error")

    def test_09_six_incorrect_guesses_lose(self) -> None:
        game = create_new_game(secret_word="PIZZA")
        for letter in ["B", "C", "D", "E", "F", "G"]:
            process_guess(game, letter)

        self.assertEqual(game["incorrect_guesses"], 6)
        self.assertEqual(get_remaining_attempts(game["incorrect_guesses"]), 0)
        self.assertEqual(game["status"], "lost")
        self.assertIn("PIZZA", game["feedback_message"])

        # Guesses after losing do not mutate state.
        process_guess(game, "P")
        self.assertNotIn("P", game["guessed_letters"])

    def test_10_correct_guesses_win(self) -> None:
        game = create_new_game(secret_word="JAPAN")
        for letter in ["j", "a", "p", "n"]:
            process_guess(game, letter)

        self.assertEqual(game["status"], "won")
        self.assertEqual(get_masked_word("JAPAN", game["guessed_letters"]), "J A P A N")
        self.assertEqual(game["incorrect_guesses"], 0)


class TestHangmanDrawing(unittest.TestCase):
    """Tests for Matplotlib progressive Hangman illustration."""

    def test_14_progressive_body_part_rendering(self) -> None:
        line_counts: list[int] = []
        patch_counts: list[int] = []

        for stage in range(0, 7):
            fig = create_hangman_figure(stage)
            ax = fig.axes[0]
            line_counts.append(len(ax.lines))
            patch_counts.append(len(ax.patches))
            self.assertEqual(ax.get_xlim(), (0.8, 9.2))
            self.assertEqual(ax.get_ylim(), (0.7, 9.2))

        self.assertEqual(line_counts, [5, 5, 6, 7, 8, 9, 10])
        self.assertEqual(patch_counts, [0, 1, 1, 1, 1, 1, 1])

    def test_invalid_stage_raises_errors(self) -> None:
        with self.assertRaises(ValueError):
            create_hangman_figure(-1)
        with self.assertRaises(ValueError):
            create_hangman_figure(7)
        with self.assertRaises(TypeError):
            create_hangman_figure(True)


class TestStreamlitApp(unittest.TestCase):
    """End-to-end UI tests using Streamlit AppTest."""

    def test_01_06_07_11_12_ui_categories_difficulty_hints_and_restart(self) -> None:
        at = AppTest.from_file("app.py").run()
        self.assertFalse(at.exception)

        # Selectors display all categories and difficulties.
        category_box = at.selectbox(key="selected_category")
        difficulty_box = at.selectbox(key="selected_difficulty")
        self.assertEqual(category_box.options, CATEGORY_OPTIONS)
        self.assertEqual(difficulty_box.options, ["Easy", "Medium", "Hard"])

        # Switch category to Animals and difficulty to Hard -> starts fresh game.
        category_box.select("Animals").run()
        self.assertFalse(at.exception)
        difficulty_box.select("Hard").run()
        self.assertFalse(at.exception)

        game = at.session_state["game"]
        self.assertEqual(game["category"], "Animals")
        self.assertEqual(game["difficulty"], "HARD")
        self.assertEqual(game["incorrect_guesses"], 0)
        self.assertFalse(game["hint_shown"])
        # Question is displayed immediately upon selecting options (before clicking SHOW HINT)
        self.assertTrue(any(game["question"] in md.value for md in at.markdown))

        # Make one wrong guess, then click SHOW HINT twice.
        # Pick a letter guaranteed NOT in secret_word.
        wrong_letter = next(ch for ch in "XYZQWV" if ch not in game["secret_word"])
        at.button(key=f"letter_btn_{wrong_letter}").click().run()
        self.assertEqual(at.session_state["game"]["incorrect_guesses"], 1)

        at.button(key="show_hint_button").click().run()
        self.assertFalse(at.exception)
        self.assertTrue(at.session_state["game"]["hint_shown"])
        self.assertEqual(at.session_state["game"]["incorrect_guesses"], 1)
        shown_clue = at.session_state["game"]["extra_hint"]
        self.assertTrue(any(shown_clue in md.value for md in at.markdown))

        # Repeated SHOW HINT click preserves same clue & attempts.
        at.button(key="show_hint_button").click().run()
        self.assertEqual(at.session_state["game"]["extra_hint"], shown_clue)
        self.assertEqual(at.session_state["game"]["incorrect_guesses"], 1)

        # Changing category mid-game resets the round cleanly and shows new question immediately.
        at.selectbox(key="selected_category").select("Science").run()
        self.assertFalse(at.exception)
        science_game = at.session_state["game"]
        self.assertEqual(science_game["category"], "Science")
        self.assertEqual(science_game["difficulty"], "HARD")
        self.assertEqual(science_game["incorrect_guesses"], 0)
        self.assertEqual(science_game["guessed_letters"], set())
        self.assertFalse(science_game["hint_shown"])
        self.assertTrue(any(science_game["question"] in md.value for md in at.markdown))

    def test_win_loss_and_restart_flows(self) -> None:
        at = AppTest.from_file("app.py").run()
        self.assertFalse(at.exception)

        # Win flow
        at.session_state["game"] = create_new_game(secret_word="PYTHON")
        at.run()
        for letter in ["P", "Y", "T", "H", "O", "N"]:
            at.button(key=f"letter_btn_{letter}").click().run()
            self.assertFalse(at.exception)

        self.assertEqual(at.session_state["game"]["status"], "won")
        self.assertTrue(at.button(key="letter_btn_A").disabled)
        self.assertTrue(at.button(key="show_hint_button").disabled)

        # Restart resets everything including hint_shown
        at.button(key="restart_button").click().run()
        self.assertFalse(at.exception)
        reset_game = at.session_state["game"]
        self.assertEqual(reset_game["incorrect_guesses"], 0)
        self.assertEqual(reset_game["guessed_letters"], set())
        self.assertFalse(reset_game["hint_shown"])
        self.assertEqual(reset_game["status"], "playing")

        # Loss flow with invalid typed input check
        at.session_state["game"] = create_new_game(secret_word="PYTHON")
        at.run()
        at.text_input[0].input("9").run()
        at.button(key="FormSubmitter:typed_letter_form-Guess").click().run()
        self.assertEqual(at.session_state["game"]["incorrect_guesses"], 0)

        for wrong in ["A", "B", "C", "D", "E", "F"]:
            at.button(key=f"letter_btn_{wrong}").click().run()
            self.assertFalse(at.exception)

        self.assertEqual(at.session_state["game"]["status"], "lost")
        self.assertEqual(at.session_state["game"]["incorrect_guesses"], 6)
        self.assertTrue(at.button(key="letter_btn_P").disabled)


if __name__ == "__main__":
    unittest.main()
