"""Prepare a grounded prompt and format the resulting Figma morning brief."""

import argparse
import os
from datetime import datetime
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Los_Angeles")
SOURCES = {
    "Code Connect": "https://raw.githubusercontent.com/figma/code-connect/main/README.md",
    "Figma and FigJam plugin samples": "https://raw.githubusercontent.com/figma/plugin-samples/main/README.md",
    "Figma REST API": "https://raw.githubusercontent.com/figma/rest-api-spec/main/README.md",
}
STAGES = [
    "Explore three distinct opportunities. Identify the stakeholder and friction in each.",
    "Develop competing solutions. Explain the tradeoffs and choose the most promising.",
    "Challenge the leading idea. Look for a simpler alternative and a reason it might fail.",
    "Make the morning decision brief. Rank the best two solutions and choose one first step.",
]


def schedule(now):
    local = now.astimezone(PACIFIC)
    in_window = local.weekday() < 5 and 2 <= local.hour < 4
    slot = (local.hour - 2) * 2 + local.minute // 30 if in_window else 3
    return local.date().isoformat(), slot, in_window


def prepare(directory, stage):
    excerpts = []
    for name, url in SOURCES.items():
        try:
            with urlopen(url, timeout=10) as response:
                excerpt = response.read(3500).decode("utf-8", errors="ignore").strip()
        except (URLError, TimeoutError) as error:
            print(f"Could not read {name}: {error}")
            continue
        if excerpt:
            excerpts.append(f"{name}\n{url}\n{excerpt}")
    if not excerpts:
        raise SystemExit("No Figma sources could be read")

    history = directory / "latest.md"
    prior = history.read_text()[:5000] if history.exists() else "No previous brief available."
    role = os.getenv("FIGMA_FOCUS") or "Cross-functional work at Figma. The person's team and role are unknown."
    prompt = f"""Prepare a practical brief for a person working at Figma.
Work context: {role}
Current pass: {STAGES[stage]}
Use the prior brief to refine or retire ideas. On a new date try a fresh angle.
Distinguish documented capabilities from hypotheses about customers or coworkers.
Support each proposed experiment with a relevant source URL from the excerpts.
Include a concrete next step, a success measure and one uncertainty.
Write under 350 words in Markdown, leading with the decision.
Date in Pacific time: {datetime.now(PACIFIC).date()}

Earlier brief:
{prior}

Public source excerpts:
""" + "\n\n".join(excerpts)
    (directory / "prompt.txt").write_text(prompt)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["clock", "prepare", "finish"])
    parser.add_argument("--dir", type=Path, default=Path("brief-work"))
    parser.add_argument("--stage", type=int, choices=range(4), default=3)
    parser.add_argument("--response", type=Path)
    args = parser.parse_args()
    day, stage, in_window = schedule(datetime.now(PACIFIC))
    if args.command == "clock":
        manual = os.getenv("GITHUB_EVENT_NAME") == "workflow_dispatch"
        print(f"day={day}\nstage={3 if manual else stage}\nrun={str(manual or in_window).lower()}")
        return
    args.dir.mkdir(exist_ok=True, parents=True)
    if args.command == "prepare":
        prepare(args.dir, args.stage)
        return
    if not args.response or not args.response.read_text().strip():
        parser.error("finish requires a nonempty model response")
    content = f"# Figma work brief · {day}\n\n{args.response.read_text().strip()}\n"
    (args.dir / "latest.md").write_text(content)


if __name__ == "__main__":
    main()
