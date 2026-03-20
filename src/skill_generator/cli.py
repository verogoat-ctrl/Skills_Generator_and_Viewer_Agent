from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from skill_generator.export_html import write_html
from skill_generator.export_md import write_markdown
from skill_generator.export_viewer import write_viewer
from skill_generator.export_xlsx import write_xlsx
from skill_generator.generate import run_batch


def main(argv: list[str] | None = None) -> None:
    load_dotenv()
    p = argparse.ArgumentParser(
        description="Generate Dreyfus-level markers, failure modes, and questions per LDM building block."
    )
    cwd = Path.cwd()
    p.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Building blocks JSON (default: ./v2_MAIN.json)",
    )
    p.add_argument(
        "--rubric",
        type=Path,
        default=None,
        help="Progression JSON (default: ./dreyfus_progression.json)",
    )
    p.add_argument(
        "--paper",
        type=Path,
        default=None,
        help="Optional PDF for grounding (default: ./Dreyfus-skill-level.pdf if present)",
    )
    p.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output directory (default: ./output)",
    )
    p.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Process only the first N building blocks (smoke test)",
    )
    p.add_argument(
        "--mock",
        action="store_true",
        help="No API calls; write placeholder content to verify pipeline",
    )
    p.add_argument(
        "--no-paper",
        action="store_true",
        help="Do not load or send PDF text",
    )
    p.add_argument(
        "--tags",
        type=Path,
        default=None,
        help="CSV mapping with LDM Sub-Skill and Alternative LDM Skill columns "
        "(default: ./BuildingBlock_LDMSubskill_AlternativeLDM.csv if present)",
    )
    p.add_argument(
        "--resume-from",
        metavar="ID",
        default=None,
        help="Only generate from this block id onward (e.g. 2.5). Earlier blocks are loaded from "
        "output/block_*.json if present so the combined matrix stays complete.",
    )
    p.add_argument(
        "--skip-existing",
        action="store_true",
        help="If output/block_<id>.json already exists, load it instead of calling the API "
        "(for ids at or after --resume-from when set).",
    )
    args = p.parse_args(argv)

    input_path = args.input or cwd / "v2_MAIN.json"
    rubric_path = args.rubric or cwd / "dreyfus_progression.json"
    out_dir = args.out or cwd / "output"
    paper_default = cwd / "Dreyfus-skill-level.pdf"

    paper_path: Path | None = None
    paper_file = args.paper or paper_default
    if not args.no_paper and paper_file.exists():
        paper_path = paper_file

    tags_default = cwd / "BuildingBlock_LDMSubskill_AlternativeLDM.csv"
    tags_path: Path | None = args.tags or (tags_default if tags_default.exists() else None)

    client: Anthropic | None = None
    if not args.mock:
        token = os.environ.get("ANTHROPIC_AUTH_TOKEN")
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        base_url = os.environ.get("ANTHROPIC_BASE_URL")
        auth_style = os.environ.get("ANTHROPIC_AUTH_STYLE", "auto")
        if not token and not api_key:
            print(
                "Neither ANTHROPIC_AUTH_TOKEN nor ANTHROPIC_API_KEY is set. "
                "Use --mock to test without the API.",
                file=sys.stderr,
            )
            sys.exit(1)
        effective_base = base_url or "https://api.anthropic.com"
        if token:
            if auth_style == "api_key":
                client = Anthropic(api_key=token, base_url=effective_base)
            elif auth_style == "bearer":
                client = Anthropic(auth_token=token, base_url=effective_base)
            else:
                try:
                    client = Anthropic(auth_token=token, base_url=effective_base)
                    client.messages.create(
                        model=os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
                        max_tokens=10,
                        messages=[{"role": "user", "content": "hi"}],
                    )
                except Exception:
                    print("Bearer auth failed, retrying with x-api-key header...", file=sys.stderr)
                    client = Anthropic(api_key=token, base_url=effective_base)
        else:
            client = Anthropic(api_key=api_key, base_url=effective_base)

    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

    results = run_batch(
        input_path=input_path,
        rubric_path=rubric_path,
        paper_path=paper_path,
        tags_path=tags_path,
        out_dir=out_dir,
        client=client,
        model=model,
        limit=args.limit,
        mock=args.mock,
        resume_from=args.resume_from,
        skip_existing=args.skip_existing,
    )
    write_markdown(results, out_dir / "dreyfus_matrix.md")
    write_html(results, out_dir / "dreyfus_matrix.html")
    write_viewer(results, out_dir / "dreyfus_viewer.html")
    write_xlsx(results, out_dir / "dreyfus_matrix.xlsx")
    print(f"Wrote {len(results)} blocks to {out_dir}/ (.json, .md, .html, .xlsx, viewer.html)")


if __name__ == "__main__":
    main()
