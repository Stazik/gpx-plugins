#!/usr/bin/env python3
"""Install the GamePix skills into the skill folders of AI coding agents."""
import argparse
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# (folder for --global, folder for --project): each agent reads SKILL.md folders from these places.
TARGETS = {
    "agents": (Path.home() / ".agents/skills", ".agents/skills"),  # Codex, OpenCode, other Agent Skills clients
    "claude": (Path.home() / ".claude/skills", ".claude/skills"),
    "codex": (Path.home() / ".codex/skills", ".codex/skills"),
    "opencode": (Path.home() / ".config/opencode/skills", ".opencode/skills"),
    "gemini": (Path.home() / ".gemini/skills", ".gemini/skills"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="global_scope", action="store_true", help="install for the current user")
    scope.add_argument("--project", type=lambda value: Path(value).resolve(), default=Path.cwd().resolve(),
                       help="install into this project folder only (default: the current folder)")
    parser.add_argument("--agents", default="agents,claude",
                        help=f"comma-separated targets from: {', '.join(TARGETS)} (default: agents,claude)")
    parser.add_argument("--skills", help="comma-separated skill names (default: all)")
    parser.add_argument("--copy", action="store_true", help="copy instead of a symbolic link (default on Windows)")
    parser.add_argument("--remove", action="store_true", help="remove the skills from the targets")
    args = parser.parse_args()
    available = {path.parent.name: path.parent for path in ROOT.glob("plugins/*/skills/*/SKILL.md")}
    skills = args.skills.split(",") if args.skills else available
    agents = args.agents.split(",")
    unknown = [name for name in skills if name not in available] + [name for name in agents if name not in TARGETS]
    if unknown:
        sys.exit(f"Unknown skill or agent: {', '.join(unknown)}. Skills: {', '.join(sorted(available))}")
    if not args.global_scope and (args.project == ROOT or ROOT in args.project.parents):
        sys.exit(f"{args.project} is inside this repository. Run the installer from the game project folder, "
                 "or pass --project <path> or --global.")
    copy = args.copy or os.name == "nt"
    for agent in agents:
        folder = TARGETS[agent][0] if args.global_scope else args.project / TARGETS[agent][1]
        for skill in skills:
            target = folder / skill
            if target.is_symlink() or target.is_file():
                target.unlink()
            elif target.is_dir():
                shutil.rmtree(target)
            if args.remove:
                print(f"removed {target}")
                continue
            folder.mkdir(parents=True, exist_ok=True)
            if copy:
                shutil.copytree(available[skill], target)
            else:
                target.symlink_to(available[skill], target_is_directory=True)
            print(f"{'copied' if copy else 'linked'} {target}")


if __name__ == "__main__":
    main()
