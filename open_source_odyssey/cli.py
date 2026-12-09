"""Interactive terminal runner for Open Source Odyssey."""

import argparse
import sys
import textwrap
from typing import Callable, Optional

from . import __version__
from .engine import GameState
from .story import Scene


class Palette:
    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled

    def _wrap(self, code: str, text: str) -> str:
        if not self.enabled:
            return text
        return f"\033[{code}m{text}\033[0m"

    def bold(self, text: str) -> str:
        return self._wrap("1", text)

    def cyan(self, text: str) -> str:
        return self._wrap("36", text)

    def green(self, text: str) -> str:
        return self._wrap("32", text)

    def yellow(self, text: str) -> str:
        return self._wrap("33", text)

    def magenta(self, text: str) -> str:
        return self._wrap("35", text)

    def red(self, text: str) -> str:
        return self._wrap("31", text)

    def dim(self, text: str) -> str:
        return self._wrap("2", text)


BANNER = r"""
   ___                      ____                           ___      _
  / _ \ _ __   ___ _ __    / ___|  ___  _   _ _ __ ___ ___/ _ \  __| |_   _ ___ ___  ___ _   _
 | | | | '_ \ / _ \ '_ \   \___ \ / _ \| | | | '__/ __/ _ \ | | |/ _` | | | / __/ __|/ _ \ | | |
 | |_| | |_) |  __/ | | |   ___) | (_) | |_| | | | (_|  __/ |_| | (_| | |_| \__ \__ \  __/ |_| |
  \___/| .__/ \___|_| |_|  |____/ \___/ \__,_|_|  \___\___|\___/ \__,_|\__, |___/___/\___|\__, |
       |_|                                                             |___/              |___/
"""


def render_bar(value: int, width: int = 10) -> str:
    filled = round((value / 100) * width)
    return "#" * filled + "-" * (width - filled)


def format_status(state: GameState, palette: Palette) -> str:
    items = ", ".join(state.inventory) if state.inventory else "None"
    lines = [
        palette.dim("-" * 74),
        (
            f"{palette.bold('Energy:')} [{render_bar(state.energy)}] {state.energy:3d}%   "
            f"{palette.bold('Reputation:')} {state.reputation:3d}   "
            f"{palette.bold('Build:')} {state.build_health:3d}%"
        ),
        f"{palette.bold('Inventory:')} {items}",
        palette.dim("-" * 74),
    ]
    return "\n".join(lines)


def wrap_narrative(text: str, width: int = 74) -> str:
    wrapped_paragraphs = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            wrapped_paragraphs.append("")
        elif paragraph.startswith("  "):
            wrapped_paragraphs.append(paragraph)
        else:
            wrapped_paragraphs.append(textwrap.fill(paragraph, width=width))
    return "\n".join(wrapped_paragraphs)


def display_scene(scene: Scene, state: GameState, palette: Palette, out: Callable[[str], None]) -> None:
    out("")
    out(palette.cyan(f"=== {scene.title} ==="))
    out(palette.dim(scene.location))
    out(format_status(state, palette))
    out("")
    out(wrap_narrative(scene.narrative))
    out("")


def run_game(
    no_color: bool = False,
    demo: bool = False,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> GameState:
    palette = Palette(enabled=not no_color and (sys.stdout.isatty() or demo))
    state = GameState()

    output_fn(palette.magenta(BANNER.strip("\n")))
    output_fn(palette.bold(f"  Global Hack Week: Open Source Week — CLI Adventure (v{__version__})"))
    output_fn(palette.dim("  Commands: enter a choice number, or type [s]tatus, [h]elp, [r]estart, [q]uit"))

    demo_choices = ["1", "1", "1", "1"]
    demo_idx = 0

    while True:
        scene = state.current_scene
        display_scene(scene, state, palette, output_fn)

        if state.is_finished:
            rank = scene.ending_rank or "ADVENTURE COMPLETE"
            output_fn(palette.green(f"  ★ {rank} ★"))
            output_fn(
                palette.bold(
                    f"  Final Score: {state.score()}  |  Turns: {state.turns}  |  Items: {len(state.inventory)}"
                )
            )
            output_fn("")
            if demo:
                return state
            try:
                again = input_fn("Play again? (y/n): ").strip().lower()
            except EOFError:
                return state
            if again in ("y", "yes"):
                state = GameState()
                continue
            output_fn(palette.cyan("Thanks for playing Open Source Odyssey! Happy hacking!"))
            return state

        choices = state.available_choices()
        for idx, choice in enumerate(choices, start=1):
            output_fn(f"  {palette.yellow(f'[{idx}]')} {choice.label}")
        output_fn("")

        if demo and demo_idx < len(demo_choices):
            raw = demo_choices[demo_idx]
            demo_idx += 1
            output_fn(palette.dim(f"> Demo selects: {raw}"))
        else:
            try:
                raw = input_fn("Choose an action > ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                output_fn("\nExiting Open Source Odyssey. See you next hack week!")
                return state

        if raw in ("q", "quit", "exit"):
            output_fn(palette.cyan("Goodbye! Thanks for playing Open Source Odyssey."))
            return state
        if raw in ("s", "status"):
            output_fn(format_status(state, palette))
            continue
        if raw in ("h", "help"):
            output_fn(
                palette.dim(
                    "Type a number (1..N) to make a decision, 's' for stats, 'r' to restart, or 'q' to quit."
                )
            )
            continue
        if raw in ("r", "restart"):
            output_fn(palette.yellow("Restarting your adventure from 21:00..."))
            state = GameState()
            continue

        if raw.isdigit():
            choice_num = int(raw)
            if 1 <= choice_num <= len(choices):
                chosen, _ = state.apply_choice(choice_num - 1)
                if chosen.outcome_note:
                    output_fn("")
                    output_fn(palette.green(f"  -> {chosen.outcome_note}"))
                continue

        output_fn(palette.red(f"Invalid input '{raw}'. Enter a number from 1 to {len(choices)} (or 'h' for help)."))


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="open-source-odyssey",
        description="Open Source Odyssey — a CLI choose-your-own-adventure game.",
    )
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI terminal colors.")
    parser.add_argument("--demo", action="store_true", help="Run an automated demo playthrough.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    run_game(no_color=args.no_color, demo=args.demo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
