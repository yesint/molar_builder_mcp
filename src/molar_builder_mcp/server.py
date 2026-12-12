"""MolAR Builder MCP server over standard input and output."""

import argparse
import asyncio
import csv
import io
import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.resources import TextResource

from .client import DEFAULT_URL, build


HERE = Path(__file__).resolve().parent
if not (HERE / "data/lipids.csv").is_file():
    # An editable install uses the repository layout.
    HERE = HERE.parents[1]
ROOT = (
    Path(os.environ.get("MOLAR_PROJECT_ROOT") or ".").expanduser().resolve(strict=True)
)
URL = os.environ.get("MOLAR_BUILDER_URL", DEFAULT_URL)
server = FastMCP(
    "MolAR Builder",
    instructions="Read the project guide and examples before building. Each accepted "
    "build uses a credit from a separately purchased token in the TOML.",
)
sections = {}
for path in sorted([*HERE.glob("guide/*.md"), *HERE.glob("examples/*.toml")]):
    name = f"{path.parent.name}/{path.stem}"
    sections[name] = path.read_text(encoding="utf-8")
    server.add_resource(
        TextResource(
            uri=f"molar://{name}",
            name=name,
            text=sections[name],
            description=sections[name].splitlines()[0].lstrip("# ")
            if path.suffix == ".md"
            else f"Complete {path.stem} project template",
            mime_type="text/markdown" if path.suffix == ".md" else "application/toml",
        )
    )


@server.tool()
def project_guide(section: str = "") -> str:
    """List TOML guides and example names, or read one by name, e.g. guide/protein or examples/batch."""
    if not section:
        return "\n".join(sections)
    if section not in sections:
        raise ValueError("Choose one of " + ", ".join(sections))
    return sections[section]


catalog = (HERE / "data/lipids.csv").read_text(encoding="utf-8")
lipids = [
    {**row, "area_nm2": float(row["area_nm2"])}
    for row in csv.DictReader(io.StringIO(catalog))
]


@server.resource("molar://catalog/lipids", mime_type="text/csv")
def lipid_catalog() -> str:
    """All available lipids, including the TOML ID, classification, tails and molecular area in nm²."""
    return catalog


@server.tool()
def search_lipids(
    query: str = "", offset: int = 0, limit: int = 25
) -> dict[str, object]:
    """Search IDs, names, families, groups and tails. An empty query pages through all lipids."""
    if offset < 0 or not 1 <= limit <= 100:
        raise ValueError("Use offset >= 0 and limit from 1 to 100.")
    term = query.strip().casefold()
    rows = [
        r
        for r in lipids
        if any(
            term in value.casefold() for value in r.values() if isinstance(value, str)
        )
    ]
    rows.sort(key=lambda r: (r["id"].casefold() != term, r["id"]))
    return {
        "total": len(rows),
        "offset": offset,
        "lipids": rows[offset : offset + limit],
    }


@server.tool()
async def build_project(project: str) -> str:
    """Spend one credit to build a relative TOML path under MOLAR_PROJECT_ROOT.
    The TOML must include a separately purchased token. Wait for computation and
    save the ZIP beside the TOML. Retry the same path after a network interruption.
    """
    path = (ROOT / project).resolve(strict=True)
    if Path(project).is_absolute() or not path.is_relative_to(ROOT):
        raise ValueError("Choose a relative project path inside MOLAR_PROJECT_ROOT.")
    output, notices = await asyncio.to_thread(
        build, path, path.with_suffix(".zip"), URL
    )
    return "\n".join([str(output.relative_to(ROOT)), *notices])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
