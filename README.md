# Open Source Odyssey

A zero-dependency Python 3 **Choose-Your-Own-Adventure CLI game** built for **MLH Global Hack Week: Open Source Week**.

Race against midnight to triage a critical P0 UTF-8 bug, investigate red CI pipelines, collaborate with open-source maintainers, and ship **Starlight v1.0.0**!

## Features

- **Branching Storyline:** 13 interconnected scenes and **5 unique endings** (*Open Source Legend*, *Release Day Hero*, *Sustainable Contributor*, *Midnight Scope Creep*, and *Emergency Rollback*).
- **Stats & Inventory System:** Track your `Energy`, `Reputation`, `Build Health`, and earned artifacts (`Debug Logs`, `CI Trace`, `Test Suite`, `Maintainer Approval`) that unlock choices.
- **Zero Dependencies:** Pure Python 3 standard library with optional ANSI colors (`--no-color` supported) and an automated `--demo` playthrough mode.
- **Automated Tests:** Full graph-integrity and playthrough unit tests via Python's built-in `unittest`.

## Quick Start

```bash
# Play interactively
python3 main.py

# Run an automated demo playthrough
python3 main.py --demo

# Plain output without ANSI colors
python3 main.py --no-color
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## Project Structure

```text
open-source-odyssey/
├── main.py
├── open_source_odyssey/
│   ├── __init__.py
│   ├── cli.py       # Terminal UI, input loop, and CLI arguments
│   ├── engine.py    # Game state, stats, inventory, and scoring
│   └── story.py     # Scenes, choices, and branching narrative graph
├── tests/
│   └── test_game.py # Unit tests for graph integrity and endings
├── LICENSE
└── README.md
```

## License

MIT License — see [LICENSE](./LICENSE).
