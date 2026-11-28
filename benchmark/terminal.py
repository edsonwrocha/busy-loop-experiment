import sys

NEON_RED = (255, 51, 102)
NEON_GREEN = (57, 255, 20)
BG = (12, 12, 24)
FG = (220, 220, 235)

RESET = "\033[0m"
BOLD = "\033[1m"


def rgb(c):
    return f"\033[38;2;{c[0]};{c[1]};{c[2]}m"


def paint(text, color, bold=False):
    return f"{BOLD if bold else ''}{rgb(color)}{text}{RESET}"


def dim(color, factor):
    return tuple(int(v * factor) for v in color)


def hide_cursor():
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()


def show_cursor():
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()


def put(row, col, text):
    sys.stdout.write(f"\033[{row};{col}H{text}")


def center_plain(text, width):
    return text.center(width)
