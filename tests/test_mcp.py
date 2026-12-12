"""Run unittest discovery from the MCP directory after installing the package."""

import asyncio
from contextlib import asynccontextmanager
import csv
import io
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import tomllib
import unittest
import urllib.request
import zipfile

from mcp import ClientSession, StdioServerParameters, stdio_client

from molar_builder_mcp.client import payload


HERE = Path(__file__).resolve().parents[1]


def template(name, token="a" * 64):
    return (
        (HERE / f"examples/{name}.toml")
        .read_text()
        .replace("REPLACE_WITH_PURCHASED_TOKEN", token)
    )


class Projects(unittest.TestCase):
    def test_examples_send_only_referenced_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("protein.pdb", "ligand.sdf", "batch.sdf", "unused.pdb"):
                (root / name).write_bytes(b"fixture\r\n")
            for example, expected in {
                "protein": ["protein.pdb"],
                "ligand": ["ligand.sdf"],
                "batch": ["batch.sdf"],
                "membrane": [],
                "combined": ["protein.pdb", "ligand.sdf"],
            }.items():
                project = root / f"{example}.toml"
                project.write_text(template(example))
                body = json.loads(payload(project))
                self.assertEqual(body["files"], {n: "fixture\r\n" for n in expected})

    def test_requires_version_three_before_reading_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "ligand.toml"
            for version in ("", "1", "2", "3.0", "4"):
                with self.subTest(version=version):
                    header = f"format_version = {version}" if version else ""
                    project.write_text(
                        template("ligand").replace("format_version = 3", header)
                    )
                    with self.assertRaisesRegex(ValueError, "format_version = 3"):
                        payload(project)

    def test_requires_token_and_rejects_external_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "inside").mkdir()
            (root / "outside.sdf").write_text("outside")
            project = root / "inside/test.toml"
            (project.parent / "link.sdf").symlink_to(root / "outside.sdf")
            project.write_text(template("membrane", ""))
            with self.assertRaisesRegex(ValueError, "token"):
                payload(project)
            for name in ("../outside.sdf", "link.sdf", str(root / "outside.sdf")):
                project.write_text(template("ligand").replace("ligand.sdf", name))
                with self.assertRaises(ValueError):
                    payload(project)


class Protocol(unittest.IsolatedAsyncioTestCase):
    @asynccontextmanager
    async def connect(self, root, url):
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "molar_builder_mcp.server"],
            env={"MOLAR_PROJECT_ROOT": str(root), "MOLAR_BUILDER_URL": url},
        )
        async with (
            stdio_client(params) as (reader, writer),
            ClientSession(reader, writer) as session,
        ):
            await session.initialize()
            yield session

    async def test_stdio(self):
        async with self.connect(HERE, "http://127.0.0.1:1") as session:
            resources = {str(r.uri) for r in (await session.list_resources()).resources}
            self.assertIn("molar://guide/glycans", resources)
            self.assertIn("molar://guide/protein", resources)
            for path in HERE.glob("examples/*.toml"):
                uri = f"molar://examples/{path.stem}"
                self.assertIn(uri, resources)
                example = (await session.read_resource(uri)).contents[0].text
                self.assertEqual(tomllib.loads(example)["format_version"], 3)
            table = (
                (await session.read_resource("molar://catalog/lipids")).contents[0].text
            )
            rows = list(csv.DictReader(io.StringIO(table)))
            self.assertEqual(
                table, (HERE / "data/lipids.csv").read_text(encoding="utf-8")
            )
            self.assertEqual(len(rows), len({row["id"] for row in rows}))
            self.assertTrue(all(float(row["area_nm2"]) > 0 for row in rows))
            found = await session.call_tool("search_lipids", {"query": "popc"})
            self.assertEqual(found.structuredContent["lipids"][0]["id"], "POPC")
            guide = await session.call_tool(
                "project_guide", {"section": "guide/protein"}
            )
            self.assertIn("glycosylation", guide.content[0].text)
            outside = await session.call_tool(
                "build_project", {"project": "../../Cargo.toml"}
            )
            self.assertTrue(outside.isError)

    @unittest.skipUnless(
        os.getenv("BUILDER_TEST_BINARY"), "requires a local builder and GROMACS"
    )
    async def test_unlimited_build(self):
        executable = Path(os.environ["BUILDER_TEST_BINARY"]).resolve(strict=True)
        server = Path(
            os.environ.get("BUILDER_TEST_SERVER", HERE.parent / "server")
        ).resolve(strict=True)
        methane = server.parents[1] / "crates/param_gen/tests/data/methane-v3000.sdf"
        catalog = json.loads((server / "data/catalog.json").read_text())["lipids"]
        with (HERE / "data/lipids.csv").open(encoding="utf-8") as file:
            reader = csv.DictReader(file)
            expected = [{k: str(row[k]) for k in reader.fieldnames} for row in catalog]
            self.assertEqual(list(reader), expected)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            args = [executable, "--work", work, "--mode", "local"]
            env = {k: v for k, v in os.environ.items() if not k.startswith("BUILDER_")}
            token = subprocess.check_output(
                [*args, "--issue-test-token"],
                text=True,
                cwd=server,
                env=env,
            ).strip()
            (root / "batch.toml").write_text(template("batch", token))
            (root / "batch.sdf").write_bytes(methane.read_bytes() * 3)
            with subprocess.Popen(
                [*args, "--port", "0"],
                cwd=server,
                env=env,
                stdout=subprocess.PIPE,
                text=True,
            ) as builder:
                try:
                    url = builder.stdout.readline().strip().split()[-1]
                    # Simulate a dropped connection after computation, before download.
                    data = payload(root / "batch.toml")
                    key = "c" * 64
                    (root / "batch.zip.job").write_text(key)

                    def submit(data):
                        return urllib.request.urlopen(
                            urllib.request.Request(
                                url + "/api/build/toml",
                                data,
                                {
                                    "Content-Type": "application/json",
                                    "X-Builder-Job": key,
                                },
                            ),
                            timeout=120,
                        )

                    with await asyncio.to_thread(submit, data) as response:
                        self.assertTrue(json.load(response)["ready"])
                    with self.assertRaises(urllib.error.HTTPError) as rejected:
                        await asyncio.to_thread(
                            submit, data.replace(b"Methane", b"Modified")
                        )
                    self.assertEqual(rejected.exception.code, 422)
                    rejected.exception.close()
                    async with self.connect(root, url) as session:
                        result = await session.call_tool(
                            "build_project", {"project": "batch.toml"}
                        )
                    self.assertFalse(result.isError, result.content)
                    self.assertEqual(result.content[0].text, "batch.zip")
                    with zipfile.ZipFile(root / "batch.zip") as archive:
                        self.assertIsNone(archive.testzip())
                        self.assertTrue(
                            any(f.endswith(".itp") for f in archive.namelist())
                        )
                        doc = tomllib.loads(archive.read("input/batch.toml").decode())
                        self.assertEqual(doc["format_version"], 3)
                        self.assertNotIn("token", doc)
                        self.assertEqual(
                            doc["components"]["selections"][0]["models"], [1, 2, 3]
                        )
                    self.assertEqual(len(list(work.glob("jobs/*/received"))), 1)
                    with sqlite3.connect(work / "credits.sqlite3") as db:
                        self.assertEqual(
                            db.execute("SELECT cents FROM tokens").fetchall(), [(None,)]
                        )
                        self.assertEqual(
                            db.execute("SELECT completed FROM builds").fetchall(),
                            [(1,)],
                        )
                finally:
                    builder.terminate()
