"""Streamlit application for the Hangman Game.

Provides a minimalist, graph-paper notebook interface where players choose
categories and difficulty levels, reveal question-based hints, and guess
one letter at a time using A-Z buttons or keyboard input.
"""

from html import escape
import io
import streamlit as st

from game_logic import (
    ALL_CATEGORIES,
    ALPHABET,
    CATEGORY_OPTIONS,
    DIFFICULTIES,
    create_new_game,
    get_remaining_attempts,
    get_revealed_letters,
    process_guess,
    reveal_hint,
)
from hangman_drawing import create_hangman_figure


st.set_page_config(
    page_title="Hangman Game",
    page_icon="✏️",
    layout="centered",
)


def _inject_styles() -> None:
    """Apply minimal notebook graph-paper CSS matching the design palette."""
    st.markdown(
        """
        <style>
        /* White background with subtle light-grey graph paper grid */
        .stApp,
        [data-testid="stAppViewContainer"] {
            background-color: #FFFFFF;
            background-image:
                linear-gradient(to right, #E5E5E5 1px, transparent 1px),
                linear-gradient(to bottom, #E5E5E5 1px, transparent 1px);
            background-size: 24px 24px;
            color: #111111;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
                "Helvetica Neue", Arial, sans-serif;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 680px;
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
        }

        /* Heading and instruction */
        .hangman-title {
            text-align: center;
            color: #111111;
            font-size: clamp(1.9rem, 4vw, 2.5rem);
            font-weight: 700;
            letter-spacing: 0.04em;
            margin: 0 0 0.25rem 0;
        }

        .hangman-subtitle {
            text-align: center;
            color: #555555;
            font-size: 0.96rem;
            margin: 0 0 0.85rem 0;
        }

        /* Category and difficulty selectors */
        .st-key-controls_row {
            max-width: 560px;
            margin: 0 auto 0.45rem auto;
        }

        .st-key-controls_row label p {
            color: #555555 !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
        }

        .st-key-controls_row [data-baseweb="select"] > div {
            background-color: rgba(255, 255, 255, 0.94) !important;
            border: 1.5px solid #D4D4D4 !important;
            border-radius: 6px !important;
            color: #111111 !important;
            box-shadow: none !important;
        }

        .st-key-controls_row [data-baseweb="select"] > div:focus-within {
            border-color: #1826E8 !important;
        }

        /* Active round metadata line */
        .meta-line {
            text-align: center;
            color: #555555;
            font-size: 0.88rem;
            margin: 0.15rem 0 0.35rem 0;
        }

        .meta-line strong {
            color: #111111;
            font-weight: 600;
        }

        /* Center the Matplotlib figure cleanly */
        .st-key-hangman_figure {
            display: flex;
            justify-content: center;
        }

        .st-key-hangman_figure [data-testid="stImage"] {
            display: flex;
            justify-content: center;
        }

        .st-key-hangman_figure img {
            max-width: min(310px, 80vw);
            height: auto;
            background: transparent !important;
        }

        /* Hidden word display with electric-blue underline indicators */
        .word-display {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: clamp(6px, 1.6vw, 12px);
            margin: 0.65rem 0 0.9rem 0;
        }

        .word-slot {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: clamp(22px, 5.5vw, 42px);
            height: clamp(34px, 7vw, 50px);
            border-bottom: 3px solid #1826E8;
            color: #1826E8;
            font-size: clamp(1.3rem, 3.8vw, 2.0rem);
            font-weight: 700;
            line-height: 1;
            user-select: none;
        }

        .word-slot.missed-reveal {
            color: #B91C1C;
            border-bottom-color: #B91C1C;
        }

        /* Always-visible question box when options are selected */
        .question-box {
            max-width: 560px;
            margin: 0.35rem auto 0.65rem auto;
            padding: 0.65rem 1rem;
            background-color: rgba(255, 255, 255, 0.94);
            border: 1px solid #E5E5E5;
            border-left: 3px solid #1826E8;
            border-radius: 6px;
            color: #111111;
            font-size: 0.98rem;
            text-align: center;
            line-height: 1.45;
        }

        .question-label {
            color: #1826E8;
            font-weight: 700;
            margin-right: 0.35rem;
        }

        /* Hint button and optional extra clue box */
        .st-key-hint_btn_wrap {
            display: flex;
            justify-content: center;
            margin: 0.2rem 0 0.55rem 0;
        }

        .st-key-hint_btn_wrap button {
            background-color: rgba(255, 255, 255, 0.94) !important;
            color: #1826E8 !important;
            border: 1.5px solid #1826E8 !important;
            border-radius: 6px !important;
            padding: 0.35rem 1.25rem !important;
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            letter-spacing: 0.03em;
            box-shadow: none !important;
        }

        .st-key-hint_btn_wrap button:hover:not(:disabled) {
            background-color: #1826E8 !important;
            color: #FFFFFF !important;
        }

        .st-key-hint_btn_wrap button:disabled {
            color: #999999 !important;
            border-color: #D4D4D4 !important;
            cursor: not-allowed;
        }

        .hint-box {
            max-width: 540px;
            margin: 0 auto 0.85rem auto;
            padding: 0.6rem 0.95rem;
            background-color: rgba(255, 255, 255, 0.94);
            border: 1px solid #E5E5E5;
            border-left: 3px solid #1826E8;
            border-radius: 6px;
            color: #111111;
            font-size: 0.95rem;
            text-align: center;
            line-height: 1.45;
        }

        .hint-label {
            color: #1826E8;
            font-weight: 700;
            margin-right: 0.35rem;
        }

        /* Subtle feedback message */
        .feedback-banner {
            text-align: center;
            padding: 0.5rem 0.9rem;
            border-radius: 6px;
            font-size: 0.95rem;
            font-weight: 500;
            margin: 0.2rem auto 0.9rem auto;
            max-width: 520px;
        }

        .feedback-success {
            color: #166534;
            background-color: rgba(236, 253, 243, 0.88);
            border: 1px solid #BBF7D0;
        }

        .feedback-error {
            color: #991B1B;
            background-color: rgba(254, 242, 242, 0.88);
            border: 1px solid #FECACA;
        }

        .feedback-warning {
            color: #555555;
            background-color: rgba(255, 255, 255, 0.9);
            border: 1px solid #D4D4D4;
        }

        .feedback-info {
            color: #555555;
            background-color: rgba(255, 255, 255, 0.85);
            border: 1px solid #E5E5E5;
        }

        /* Responsive A-Z keyboard grid: wrap neatly even on small screens */
        .st-key-alphabet_grid [data-testid="stHorizontalBlock"] {
            display: flex !important;
            flex-wrap: wrap !important;
            justify-content: center !important;
            gap: 6px !important;
        }

        .st-key-alphabet_grid [data-testid="stColumn"] {
            flex: 0 0 auto !important;
            width: auto !important;
            min-width: 0 !important;
        }

        .st-key-alphabet_grid button {
            width: clamp(36px, 9vw, 46px) !important;
            height: clamp(36px, 9vw, 44px) !important;
            min-height: 0 !important;
            padding: 0 !important;
            background-color: rgba(255, 255, 255, 0.9) !important;
            color: #1826E8 !important;
            border: 1.5px solid #1826E8 !important;
            border-radius: 6px !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            box-shadow: none !important;
            transition: background-color 0.15s ease, color 0.15s ease;
        }

        .st-key-alphabet_grid button:hover:not(:disabled) {
            background-color: #1826E8 !important;
            color: #FFFFFF !important;
            border-color: #1826E8 !important;
        }

        .st-key-alphabet_grid button:disabled {
            background-color: rgba(245, 245, 245, 0.85) !important;
            color: #999999 !important;
            border-color: #D4D4D4 !important;
            text-decoration: line-through;
            opacity: 0.75 !important;
            cursor: not-allowed;
        }

        /* Optional typed-letter form styling */
        .st-key-letter_input_row {
            max-width: 280px;
            margin: 0.4rem auto 0 auto;
        }

        .st-key-letter_input_row [data-testid="stHorizontalBlock"] {
            display: flex !important;
            flex-wrap: nowrap !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 8px !important;
        }

        .st-key-letter_input_row [data-testid="stColumn"] {
            min-width: 0 !important;
        }

        .st-key-letter_input_row input {
            background-color: rgba(255, 255, 255, 0.92) !important;
            color: #111111 !important;
            border: 1.5px solid #D4D4D4 !important;
            text-align: center;
            font-weight: 600;
            text-transform: uppercase;
        }

        .st-key-letter_input_row input:focus {
            border-color: #1826E8 !important;
            box-shadow: none !important;
        }

        .st-key-letter_input_row button {
            background-color: rgba(255, 255, 255, 0.92) !important;
            color: #1826E8 !important;
            border: 1.5px solid #1826E8 !important;
            border-radius: 6px !important;
            font-weight: 600 !important;
            box-shadow: none !important;
        }

        .st-key-letter_input_row button:hover:not(:disabled) {
            background-color: #1826E8 !important;
            color: #FFFFFF !important;
        }

        .st-key-letter_input_row button:disabled {
            color: #999999 !important;
            border-color: #D4D4D4 !important;
        }

        /* Game status summary */
        .status-bar {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 0.6rem 1.4rem;
            margin: 1rem 0 0.45rem 0;
            color: #555555;
            font-size: 0.95rem;
        }

        .status-bar strong {
            color: #111111;
            font-weight: 600;
        }

        .guessed-line {
            text-align: center;
            color: #555555;
            font-size: 0.92rem;
            margin: 0 0 1rem 0;
            word-break: break-word;
        }

        /* Restart / Play Again button */
        .st-key-restart_btn_wrap {
            display: flex;
            justify-content: center;
        }

        .st-key-restart_btn_wrap button {
            background-color: #FFFFFF !important;
            color: #1826E8 !important;
            border: 1.5px solid #1826E8 !important;
            border-radius: 6px !important;
            padding: 0.45rem 1.5rem !important;
            font-weight: 600 !important;
            box-shadow: none !important;
        }

        .st-key-restart_btn_wrap button:hover {
            background-color: #1826E8 !important;
            color: #FFFFFF !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _initialize_session_state() -> None:
    """Initialize category/difficulty selectors, used words, and game state."""
    if "selected_category" not in st.session_state:
        st.session_state.selected_category = ALL_CATEGORIES
    if "selected_difficulty" not in st.session_state:
        st.session_state.selected_difficulty = "MEDIUM"
    if "used_words" not in st.session_state:
        st.session_state.used_words = set()
    if "game" not in st.session_state:
        st.session_state.game = create_new_game(
            category=st.session_state.selected_category,
            difficulty=st.session_state.selected_difficulty,
            used_words=st.session_state.used_words,
        )


def _start_fresh_game() -> None:
    """Start a fresh round using the active category, difficulty, and word pool."""
    previous_word = (
        st.session_state.game.get("secret_word")
        if "game" in st.session_state
        else None
    )
    st.session_state.game = create_new_game(
        category=st.session_state.selected_category,
        difficulty=st.session_state.selected_difficulty,
        used_words=st.session_state.used_words,
        last_word=previous_word,
    )


def _handle_letter_guess(letter: str) -> None:
    """Process a guess from an A-Z button click."""
    st.session_state.game = process_guess(st.session_state.game, letter)


def _handle_show_hint() -> None:
    """Reveal the question-based hint for the current word without penalty."""
    st.session_state.game = reveal_hint(st.session_state.game)


def _render_game_selectors() -> None:
    """Render Category and Difficulty dropdowns that start a new round on change."""
    with st.container(key="controls_row"):
        cat_col, diff_col = st.columns([1.6, 1])
        with cat_col:
            st.selectbox(
                "Category",
                options=CATEGORY_OPTIONS,
                key="selected_category",
                on_change=_start_fresh_game,
            )
        with diff_col:
            st.selectbox(
                "Difficulty",
                options=DIFFICULTIES,
                format_func=str.title,
                key="selected_difficulty",
                on_change=_start_fresh_game,
            )


def _render_word_display(game: dict) -> None:
    """Render the hidden word slots with electric-blue underline indicators."""
    secret_word: str = game["secret_word"]
    guessed_letters: set[str] = game["guessed_letters"]
    status: str = game["status"]
    revealed = get_revealed_letters(secret_word, guessed_letters)

    slots_html: list[str] = []
    for index, char in enumerate(revealed):
        if char != "_":
            slots_html.append(f'<span class="word-slot">{escape(char)}</span>')
        elif status == "lost":
            actual_char = escape(secret_word[index])
            slots_html.append(
                f'<span class="word-slot missed-reveal">{actual_char}</span>'
            )
        else:
            slots_html.append('<span class="word-slot">&nbsp;</span>')

    st.markdown(
        f'<div class="word-display" aria-label="Hidden word">{"".join(slots_html)}</div>',
        unsafe_allow_html=True,
    )


def _render_question_prompt(game: dict) -> None:
    """Display the question immediately for the selected category and difficulty."""
    question_text = escape(game.get("question") or game.get("hint", ""))
    st.markdown(
        f'<div class="question-box"><span class="question-label">Question:</span>{question_text}</div>',
        unsafe_allow_html=True,
    )


def _render_hint_section(game: dict) -> None:
    """Render the SHOW HINT button and the optional extra clue when revealed."""
    is_game_over = game["status"] != "playing"
    with st.container(key="hint_btn_wrap"):
        st.button(
            "SHOW HINT",
            key="show_hint_button",
            disabled=is_game_over,
            on_click=_handle_show_hint,
        )

    if game.get("hint_shown"):
        clue_text = escape(game.get("extra_hint") or game.get("hint", ""))
        st.markdown(
            f'<div class="hint-box"><span class="hint-label">Hint:</span>{clue_text}</div>',
            unsafe_allow_html=True,
        )


def _render_feedback(game: dict) -> None:
    """Display subtle success, error, warning, or info feedback."""
    message: str = game.get("feedback_message", "")
    if not message:
        return

    feedback_type: str = game.get("feedback_type", "info")
    css_class = {
        "success": "feedback-success",
        "error": "feedback-error",
        "warning": "feedback-warning",
    }.get(feedback_type, "feedback-info")

    st.markdown(
        f'<div class="feedback-banner {css_class}">{escape(message)}</div>',
        unsafe_allow_html=True,
    )


def _render_alphabet_buttons(game: dict) -> None:
    """Render the responsive A-Z button grid."""
    guessed_letters: set[str] = game["guessed_letters"]
    is_game_over = game["status"] != "playing"

    # Arrange 26 letters into balanced rows of 9, 9, and 8 buttons.
    rows = [ALPHABET[0:9], ALPHABET[9:18], ALPHABET[18:26]]
    with st.container(key="alphabet_grid"):
        for row_letters in rows:
            columns = st.columns(len(row_letters))
            for col, letter in zip(columns, row_letters):
                with col:
                    is_disabled = is_game_over or (letter in guessed_letters)
                    st.button(
                        letter,
                        key=f"letter_btn_{letter}",
                        disabled=is_disabled,
                        on_click=_handle_letter_guess,
                        args=(letter,),
                    )


def _render_typed_guess_input(game: dict) -> None:
    """Allow players to optionally type a single letter via keyboard input."""
    is_game_over = game["status"] != "playing"
    with st.container(key="letter_input_row"):
        with st.form("typed_letter_form", clear_on_submit=True, border=False):
            input_col, btn_col = st.columns([1.8, 1])
            with input_col:
                typed_value = st.text_input(
                    "Or type a letter (A-Z)",
                    max_chars=5,
                    placeholder="Type A-Z",
                    disabled=is_game_over,
                    label_visibility="collapsed",
                )
            with btn_col:
                submitted = st.form_submit_button(
                    "Guess",
                    disabled=is_game_over,
                    width="stretch",
                )

    if submitted and not is_game_over:
        st.session_state.game = process_guess(st.session_state.game, typed_value)
        st.rerun()


def _render_status(game: dict) -> None:
    """Render incorrect count, remaining attempts, game status, and guessed letters."""
    incorrect = game["incorrect_guesses"]
    max_incorrect = game["max_incorrect"]
    remaining = get_remaining_attempts(incorrect, max_incorrect)
    status_label = {
        "playing": "Playing",
        "won": "Won",
        "lost": "Lost",
    }.get(game["status"], "Playing")

    st.markdown(
        f"""
        <div class="status-bar">
            <span>Incorrect guesses: <strong>{incorrect}/{max_incorrect}</strong></span>
            <span>Remaining attempts: <strong>{remaining}</strong></span>
            <span>Status: <strong>{status_label}</strong></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    guessed_order: list[str] = game.get("guessed_order", [])
    guessed_text = ", ".join(guessed_order) if guessed_order else "None yet"
    st.markdown(
        f'<p class="guessed-line">Guessed letters: <strong>{escape(guessed_text)}</strong></p>',
        unsafe_allow_html=True,
    )


def main() -> None:
    """Run the Streamlit Hangman application."""
    _inject_styles()
    _initialize_session_state()

    game = st.session_state.game

    # 1. Application heading & 2. Small game instruction
    st.markdown('<h1 class="hangman-title">Hangman</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="hangman-subtitle">'
        "Choose a category and difficulty, then guess the hidden word one letter at a time."
        "</p>",
        unsafe_allow_html=True,
    )

    # Category & Difficulty selectors
    _render_game_selectors()

    # Active round category & difficulty info
    st.markdown(
        f'<p class="meta-line">Category: <strong>{escape(game["category"])}</strong>'
        f' &middot; Difficulty: <strong>{escape(game["difficulty"].title())}</strong></p>',
        unsafe_allow_html=True,
    )

    # Question shown immediately for the active round and selected options
    _render_question_prompt(game)

    # Hangman illustration (6-stage progressive drawing)
    figure = create_hangman_figure(game["incorrect_guesses"])
    image_buffer = io.BytesIO()
    figure.savefig(image_buffer, format="png", transparent=True, dpi=200)
    image_buffer.seek(0)
    with st.container(key="hangman_figure"):
        st.image(image_buffer, width="content")

    # Hidden word display
    _render_word_display(game)

    # Show Hint button & question-based hint display
    _render_hint_section(game)

    # Feedback banner (subtle green / subtle red)
    _render_feedback(game)

    # Alphabet selection area
    _render_alphabet_buttons(game)
    _render_typed_guess_input(game)

    # Game status, remaining attempts, and guessed letters
    _render_status(game)

    # Restart / Play Again button
    button_label = "Play Again" if game["status"] != "playing" else "New Game"
    with st.container(key="restart_btn_wrap"):
        st.button(button_label, key="restart_button", on_click=_start_fresh_game)


if __name__ == "__main__":
    main()
