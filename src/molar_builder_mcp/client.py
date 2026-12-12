"""Submit one MolAR project and save its verified assembly archive (Python 3.11+)."""

import argparse
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sys
import tempfile
import tomllib
import urllib.error
import urllib.request
import zipfile


DEFAULT_URL = "https://molar-builder-rust-production-439771002960.europe-west1.run.app"


def references(doc):
    """Yield the molecular inputs referenced by the project."""
    components = doc.get("components", {})
    for selection in components.get("selections", []):
        yield selection["file"]
    for edit in components.get("edited_ligands", []):
        if "file" in edit:
            yield edit["file"]


def payload(project: Path) -> bytes:
    project = project.resolve(strict=True)
    if project.suffix.lower() != ".toml":
        raise ValueError("Select a TOML project.")
    text = project.read_bytes().decode("utf-8")
    doc = tomllib.loads(text)
    version = doc.get("format_version")
    if not isinstance(version, int) or version != 3:
        raise ValueError("Expected format_version = 3.")
    if not re.fullmatch(r"[a-fA-F0-9]{64}", str(doc.get("token", "")).strip()):
        raise ValueError(
            "Set the top-level token in the TOML using a token from /credits."
        )
    files = {}
    try:
        names = set(references(doc))
    except (AttributeError, KeyError, TypeError) as error:
        raise ValueError("Invalid project component or ligand entry.") from error
    for name in names:
        if (
            not isinstance(name, str)
            or "\\" in name
            or ":" in name
            or any(p in {"", ".", ".."} for p in name.split("/"))
        ):
            raise ValueError("Use relative input paths inside the project directory.")
        path = (project.parent / name).resolve(strict=True)
        if (
            not path.is_relative_to(project.parent)
            or not path.is_file()
            or path.suffix.lower() not in {".pdb", ".cif", ".mmcif", ".sdf", ".sd"}
            or path.suffix.lower() != Path(name).suffix.lower()
        ):
            raise ValueError(f"Invalid molecular input {name}.")
        files[name] = path.read_bytes().decode("utf-8")
    return json.dumps(
        {"project": project.stem, "toml": text, "files": files}, ensure_ascii=False
    ).encode()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def build(project: Path, output: Path, url: str) -> tuple[Path, list[str]]:
    """Retry with the same output path to reuse an interrupted submission."""
    if output.suffix.lower() != ".zip" or os.path.lexists(output):
        raise ValueError("Choose a new ZIP output path.")
    data = payload(project)
    pending = output.with_suffix(".zip.job")
    try:
        key = secrets.token_hex(32)
        with pending.open("x", encoding="ascii") as f:
            f.write(key)
    except FileExistsError:
        if pending.is_symlink() or not pending.is_file():
            raise ValueError("Expected a regular job file.")
        key = pending.read_text(encoding="ascii")
        if not re.fullmatch("[0-9a-f]{64}", key):
            raise ValueError("Invalid saved job key.")
    opener = urllib.request.build_opener(NoRedirect)

    def request(endpoint, body=None):
        headers = {"X-Builder-Job": key, "Content-Type": "application/json"}
        req = urllib.request.Request(
            url.rstrip("/") + "/api/" + endpoint, body, headers
        )
        try:
            return opener.open(req, timeout=1900)
        except urllib.error.HTTPError as error:
            try:
                reply = json.load(error)
            except ValueError:
                raise RuntimeError(
                    f"Builder HTTP {error.code} at {endpoint}"
                ) from error
            message = reply.get("error", str(error))
            if reply.get("credit_notice"):
                message += " " + reply["credit_notice"]
                pending.unlink(missing_ok=True)
            raise RuntimeError(message) from error

    with request("build/toml", data) as response:
        result = json.load(response)
    if result.get("expired"):
        raise RuntimeError(
            "The previous result expired. A new job requires a new output path."
        )
    if not result.get("ready"):
        raise RuntimeError("The builder did not confirm completion.")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp) / "assembly.zip"
        with request("result/assembly.zip") as response, archive.open("wb") as file:
            shutil.copyfileobj(response, file)
        with zipfile.ZipFile(archive) as check:
            if check.testzip() or not any(
                p.startswith("input/") and p.endswith(".toml") for p in check.namelist()
            ):
                raise ValueError(
                    "Incomplete assembly ZIP. Retry with the same output path."
                )
        os.link(archive, output)
    try:
        with request("result/progress") as response:
            notices = [
                label
                for _, label in json.load(response)
                if label.startswith("Minimization reached")
            ]
    except (OSError, RuntimeError, ValueError):
        notices = ["Could not retrieve minimization progress."]
    try:
        request("received", b"").close()
    except (OSError, RuntimeError):
        # The verified ZIP is already saved. A failed cleanup is not a failed build.
        pass
    pending.unlink(missing_ok=True)
    return output, notices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument(
        "--url", default=os.environ.get("MOLAR_BUILDER_URL", DEFAULT_URL)
    )
    args = parser.parse_args()
    try:
        path, notices = build(
            args.project, args.output or args.project.with_suffix(".zip"), args.url
        )
        for notice in notices:
            print(notice, file=sys.stderr)
        print(path)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
