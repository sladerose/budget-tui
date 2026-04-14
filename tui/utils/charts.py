"""Chart theming helpers for plotext-based TUI widgets.

Provides apply_omarchy_theme to apply the active Omarchy palette to a
plotext instance, and cents_to_rands for axis value conversion.
"""

from tui.utils.theme import get_omarchy_colors


def apply_omarchy_theme(plt) -> dict[str, str]:
    """Apply the active Omarchy theme to a plotext instance.

    Configures canvas, axes, and tick colors from the current palette.

    Args:
        plt: A plotext instance (e.g., the .plt attribute of a PlotextPlot widget).

    Returns:
        The full Omarchy colors dict so callers can use color1/color2/accent
        for individual data series without re-fetching the palette.
    """
    colors = get_omarchy_colors()
    bg = colors["background"]
    fg = colors["foreground"]
    plt.canvas_color(bg)
    plt.axes_color(bg)
    plt.ticks_color(fg)
    return colors


def cents_to_rands(cents: int) -> float:
    """Convert integer cents to a float Rands value for chart axes."""
    return cents / 100.0
