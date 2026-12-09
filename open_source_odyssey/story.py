"""Branching narrative graph for Open Source Odyssey."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Choice:
    label: str
    target: str
    energy_delta: int = 0
    reputation_delta: int = 0
    build_delta: int = 0
    add_item: Optional[str] = None
    requires_item: Optional[str] = None
    outcome_note: str = ""


@dataclass(frozen=True)
class Scene:
    id: str
    title: str
    location: str
    narrative: str
    choices: List[Choice] = field(default_factory=list)
    ending_rank: Optional[str] = None


SCENES: Dict[str, Scene] = {
    "start": Scene(
        id="start",
        title="Midnight Issue Triage",
        location="GitHub Notifications • 21:00",
        narrative=(
            "Global Hack Week: Open Source Week is reaching its final night. "
            "Your favorite open-source CLI project, Starlight, is three hours away "
            "from tagging v1.0.0—when Issue #404 lands with a P0 label:\n\n"
            '  "Crash on UTF-8 config files during fresh installs. Blocking release!"\n\n'
            "Maintainers are scattered across time zones, and CI just turned red. "
            "How do you jump in?"
        ),
        choices=[
            Choice(
                label="Clone the repo, reproduce the crash locally, and capture debug logs",
                target="reproduce_bug",
                energy_delta=-10,
                reputation_delta=15,
                add_item="Debug Logs",
                outcome_note="You capture a minimal reproduction and crisp stack trace.",
            ),
            Choice(
                label="Inspect the failing GitHub Actions CI workflow first",
                target="ci_investigation",
                energy_delta=-10,
                build_delta=10,
                add_item="CI Trace",
                outcome_note="You isolate the exact runner step where encoding broke.",
            ),
            Choice(
                label="Open a quick speculative PR without reproducing locally",
                target="rush_pr",
                energy_delta=-5,
                reputation_delta=-10,
                build_delta=-15,
                outcome_note="You push a hurried patch, hoping CI stays green.",
            ),
        ],
    ),
    "reproduce_bug": Scene(
        id="reproduce_bug",
        title="Down the Stack Trace",
        location="Local Terminal • 21:35",
        narrative=(
            "Your local reproduction nails it: `config_loader.py` opens user files "
            "without explicitly specifying `encoding='utf-8'`, triggering failures on "
            "mixed-locale environments. Even better, you notice an unhandled fallback "
            "when the config file is empty.\n\n"
            "You have a clean diagnosis. What's your next move?"
        ),
        choices=[
            Choice(
                label="Write a focused fix plus parameterized unit tests for UTF-8 and empty configs",
                target="pr_review",
                energy_delta=-20,
                reputation_delta=20,
                build_delta=25,
                add_item="Test Suite",
                outcome_note="All 42 unit tests—including 4 new edge-case tests—pass locally!",
            ),
            Choice(
                label="Ask in the project Discord/Discussions whether anyone else is working on #404",
                target="community_sync",
                energy_delta=-10,
                reputation_delta=25,
                build_delta=10,
                add_item="Maintainer Context",
                outcome_note="A core maintainer shares an upstream spec note that saves hours.",
            ),
        ],
    ),
    "ci_investigation": Scene(
        id="ci_investigation",
        title="Red Lights in Actions",
        location="GitHub Actions • 21:40",
        narrative=(
            "Digging into the workflow logs reveals two surprises:\n"
            "  1. The Windows matrix runner defaults to a legacy code page, exposing the UTF-8 bug.\n"
            "  2. A pinned linter action was deprecated today, breaking the style-check job.\n\n"
            "Fixing both could unblock the entire release pipeline, or you can split the work."
        ),
        choices=[
            Choice(
                label="Split into two clean PRs: one for the UTF-8 fix and one for the CI linter",
                target="pr_review",
                energy_delta=-20,
                reputation_delta=25,
                build_delta=25,
                add_item="Test Suite",
                outcome_note="Maintainers love atomic PRs—both diffs are crystal clear.",
            ),
            Choice(
                label="Bundle everything into one giant PR to save time",
                target="merge_conflict",
                energy_delta=-15,
                reputation_delta=-5,
                build_delta=5,
                outcome_note="Your mega-PR collides with another contributor's branch.",
            ),
        ],
    ),
    "rush_pr": Scene(
        id="rush_pr",
        title="Review Pushback",
        location="Pull Request #412 • 21:50",
        narrative=(
            "Five minutes after you open the PR, CI fails on three platforms and a "
            "maintainer gently comments:\n\n"
            '  "Thanks for jumping in! Could you add a reproduction test and check the empty-file path?"\n\n'
            "It's a humbling moment, but there's still plenty of time to turn it around."
        ),
        choices=[
            Choice(
                label="Thank the reviewer, reproduce locally, and push clean regression tests",
                target="pr_review",
                energy_delta=-20,
                reputation_delta=20,
                build_delta=25,
                add_item="Test Suite",
                outcome_note="Graceful response! The reviewer reacts with a rocket emoji.",
            ),
            Choice(
                label="Disable the failing test temporarily to force a green check",
                target="ending_rollback",
                energy_delta=-5,
                reputation_delta=-30,
                build_delta=-40,
                outcome_note="The skipped test hides a real crash that blows up in staging.",
            ),
        ],
    ),
    "community_sync": Scene(
        id="community_sync",
        title="Async Pair Debugging",
        location="MLH Community Channel • 22:10",
        narrative=(
            "Two fellow Global Hack Week contributors hop into the thread. Together "
            "you discover that the CLI also parses BOM-prefixed UTF-8 files from "
            "Windows editors. One contributor volunteers to update the docs while "
            "you implement `encoding='utf-8-sig'` with full test coverage."
        ),
        choices=[
            Choice(
                label="Co-author the commit with your teammate and open a well-documented PR",
                target="pr_review",
                energy_delta=-15,
                reputation_delta=30,
                build_delta=25,
                add_item="Test Suite",
                outcome_note="You include `Co-authored-by` trailers and crisp before/after logs.",
            ),
            Choice(
                label="Also build an interactive CLI smoke-test script for release verification",
                target="release_gate",
                energy_delta=-25,
                reputation_delta=35,
                build_delta=30,
                add_item="Maintainer Approval",
                outcome_note="Core maintainers immediately approve your thorough release check!",
            ),
        ],
    ),
    "merge_conflict": Scene(
        id="merge_conflict",
        title="Rebase Under Pressure",
        location="Git Interactive Rebase • 22:25",
        narrative=(
            "Main just moved forward with a dependency bump, and your bundled PR now "
            "has conflicts in `pyproject.toml` and `config_loader.py`. The clock reads 22:25."
        ),
        choices=[
            Choice(
                label="Carefully rebase onto `main`, drop unrelated changes, and re-run tests",
                target="pr_review",
                energy_delta=-20,
                reputation_delta=15,
                build_delta=20,
                add_item="Test Suite",
                outcome_note="Clean linear history restored—zero stray diffs.",
            ),
            Choice(
                label="Force-push blindly without re-running the test suite",
                target="ending_rollback",
                energy_delta=-5,
                reputation_delta=-25,
                build_delta=-35,
                outcome_note="A broken import slips into `main` right before tagging.",
            ),
        ],
    ),
    "pr_review": Scene(
        id="pr_review",
        title="Final Code Review",
        location="Pull Request #415 • 22:55",
        narrative=(
            "Your PR is spotless: clear summary, linked issue `Fixes #404`, and a green "
            "CI matrix across Linux, macOS, and Windows. The lead maintainer leaves "
            "one final nitpick asking for a changelog bullet under `Fixed`."
        ),
        choices=[
            Choice(
                label="Add the changelog note and verify the release build end-to-end",
                target="release_gate",
                energy_delta=-10,
                reputation_delta=20,
                build_delta=15,
                add_item="Maintainer Approval",
                outcome_note="Approved and merged to `main` with a glowing thank-you!",
            ),
            Choice(
                label="Call it a night right after merging—skip the release verification party",
                target="ending_solid_ship",
                energy_delta=15,
                reputation_delta=10,
                build_delta=5,
                outcome_note="Smart pacing—you protect your energy and ship clean code.",
            ),
        ],
    ),
    "release_gate": Scene(
        id="release_gate",
        title="The v1.0.0 Release Button",
        location="Release Checklist • 23:40",
        narrative=(
            "Twenty minutes to midnight! Every CI badge is green, your fix is merged, "
            "and the release candidate tarball is built. The maintainer pings you:\n\n"
            '  "Want to run the final smoke check on the v1.0.0 release candidate before we tag?"'
        ),
        choices=[
            Choice(
                label="Run the full UTF-8 smoke test on the RC package and publish release notes",
                target="ending_legendary",
                energy_delta=-10,
                reputation_delta=30,
                build_delta=20,
                requires_item="Maintainer Approval",
                outcome_note="v1.0.0 ships flawlessly on schedule—and you're credited in the notes!",
            ),
            Choice(
                label="Spot a tiny docs typo in the README and fix it right before tagging",
                target="ending_hotfix_hero",
                energy_delta=-10,
                reputation_delta=20,
                build_delta=10,
                outcome_note="Docs and code both shine for launch day!",
            ),
            Choice(
                label="Push through without a break to refactor an unrelated module too",
                target="ending_burnout",
                energy_delta=-40,
                reputation_delta=5,
                build_delta=-10,
                outcome_note="Scope creep strikes at 23:55—you're exhausted and miss the tag window.",
            ),
        ],
    ),
    "ending_legendary": Scene(
        id="ending_legendary",
        title="Ending: Open Source Legend",
        location="Starlight v1.0.0 Released • 23:58",
        narrative=(
            "Confetti fills the community channel! Starlight v1.0.0 goes live with zero "
            "regressions, your UTF-8 regression suite protects thousands of developers, "
            "and the maintainers invite you to join the triage team. What a Global Hack Week!"
        ),
        ending_rank="S-RANK • OPEN SOURCE LEGEND",
    ),
    "ending_hotfix_hero": Scene(
        id="ending_hotfix_hero",
        title="Ending: Release Day Hero",
        location="Starlight v1.0.0 Released • 23:59",
        narrative=(
            "With seconds to spare, the release tag lands—code tested, CI green, and "
            "README polished so newcomers won't trip on setup. Your PR becomes a model "
            "example for first-time contributors."
        ),
        ending_rank="A-RANK • RELEASE DAY HERO",
    ),
    "ending_solid_ship": Scene(
        id="ending_solid_ship",
        title="Ending: Sustainable Contributor",
        location="Merged to Main • 23:15",
        narrative=(
            "Your well-tested PR is merged, CI is green, and you log off before midnight "
            "with energy to spare. Great open-source work is a marathon, not a sprint—and "
            "you nailed both code quality and healthy boundaries."
        ),
        ending_rank="A-RANK • SUSTAINABLE CONTRIBUTOR",
    ),
    "ending_burnout": Scene(
        id="ending_burnout",
        title="Ending: Midnight Scope Creep",
        location="00:15 • Next Day",
        narrative=(
            "Your core fix was already great, but chasing an unrelated refactor at 23:55 "
            "drained your energy and delayed the tag until tomorrow morning. Lesson learned: "
            "keep release PRs focused and save refactors for v1.1!"
        ),
        ending_rank="B-RANK • LESSON IN SCOPE",
    ),
    "ending_rollback": Scene(
        id="ending_rollback",
        title="Ending: Emergency Rollback",
        location="Staging Alert • 22:45",
        narrative=(
            "Shortcuts caught up fast—staging crashed on startup, forcing an emergency "
            "`git revert` before the release could continue. Even so, every open-source "
            "developer learns the value of local reproductions and honest tests the hard way. "
            "Ready to try another run?"
        ),
        ending_rank="C-RANK • ROLLBACK RECOVERY",
    ),
}
