"""Matplotlib-based Hangman illustration module.

Draws a minimalist black hand-drawn style gallows and progressive six-part
stick figure with consistent coordinates across all seven stages (0 to 6).
"""

from matplotlib import patches
from matplotlib.figure import Figure

# Visual constants matching the minimalist notebook palette.
STROKE_COLOR: str = "#111111"
GALLOWS_LINE_WIDTH: float = 5.0
ROPE_LINE_WIDTH: float = 3.2
FIGURE_LINE_WIDTH: float = 4.0
MAX_STAGE: int = 6


def _draw_line(
    ax,
    x_coords: tuple[float, float],
    y_coords: tuple[float, float],
    linewidth: float,
) -> None:
    """Draw a single black line segment with rounded endpoints."""
    ax.plot(
        x_coords,
        y_coords,
        color=STROKE_COLOR,
        linewidth=linewidth,
        solid_capstyle="round",
        solid_joinstyle="round",
    )


def create_hangman_figure(incorrect_guesses: int) -> Figure:
    """Create and return a Matplotlib Figure for the given incorrect guess count.

    Stages:
        0: Empty gallows
        1: Head
        2: Body
        3: Left arm
        4: Right arm
        5: Left leg
        6: Right leg
    """
    if isinstance(incorrect_guesses, bool) or not isinstance(incorrect_guesses, int):
        raise TypeError("incorrect_guesses must be an integer between 0 and 6.")
    if incorrect_guesses < 0 or incorrect_guesses > MAX_STAGE:
        raise ValueError(f"incorrect_guesses must be between 0 and {MAX_STAGE}.")

    fig = Figure(figsize=(4.4, 4.2), dpi=160)
    fig.patch.set_alpha(0.0)

    ax = fig.add_subplot(111)
    ax.patch.set_alpha(0.0)
    ax.set_xlim(0.8, 9.2)
    ax.set_ylim(0.7, 9.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)

    # Draw the gallows in fixed order:
    # 1. Horizontal ground/base line
    _draw_line(ax, (1.5, 5.6), (1.2, 1.2), GALLOWS_LINE_WIDTH)
    # 2. Vertical wooden support
    _draw_line(ax, (2.7, 2.7), (1.2, 8.6), GALLOWS_LINE_WIDTH)
    # 3. Horizontal top beam
    _draw_line(ax, (2.7, 6.6), (8.6, 8.6), GALLOWS_LINE_WIDTH)
    # 4. Diagonal support beam
    _draw_line(ax, (2.7, 4.2), (7.1, 8.6), GALLOWS_LINE_WIDTH)
    # 5. Rope hanging from the top beam
    _draw_line(ax, (6.6, 6.6), (8.6, 7.3), ROPE_LINE_WIDTH)

    # Progressively draw the six stick-figure parts using fixed coordinates:
    if incorrect_guesses >= 1:
        # 1. Head – circular outline
        head = patches.Circle(
            (6.6, 6.55),
            radius=0.75,
            fill=False,
            edgecolor=STROKE_COLOR,
            linewidth=FIGURE_LINE_WIDTH,
        )
        ax.add_patch(head)

    if incorrect_guesses >= 2:
        # 2. Body – vertical line
        _draw_line(ax, (6.6, 6.6), (5.8, 3.6), FIGURE_LINE_WIDTH)

    if incorrect_guesses >= 3:
        # 3. Left arm – diagonal line
        _draw_line(ax, (6.6, 5.55), (5.2, 4.3), FIGURE_LINE_WIDTH)

    if incorrect_guesses >= 4:
        # 4. Right arm – diagonal line
        _draw_line(ax, (6.6, 7.65), (5.2, 4.3), FIGURE_LINE_WIDTH)

    if incorrect_guesses >= 5:
        # 5. Left leg – diagonal line
        _draw_line(ax, (6.6, 5.7), (3.6, 2.15), FIGURE_LINE_WIDTH)

    if incorrect_guesses >= 6:
        # 6. Right leg – diagonal line
        _draw_line(ax, (6.6, 7.5), (3.6, 2.15), FIGURE_LINE_WIDTH)

    return fig

