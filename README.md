# MolAR Builder MCP

<!-- mcp-name: io.github.yesint/molar-builder-mcp -->

[PyPI](https://pypi.org/project/molar-builder-mcp/) · [Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.yesint%2Fmolar-builder-mcp/versions/latest)

Prepare molecular dynamics systems for GROMACS from an AI assistant or the command line. MolAR Builder supports proteins, small molecules, lipid bilayers, post-translational modifications, glycans, water and ions. You can also use it to generate ligand topologies from a multi-record SDF.

[Install in your editor](https://molar-builder-rust-production-439771002960.europe-west1.run.app/mcp) · [Open MolAR Builder](https://molar-builder-rust-production-439771002960.europe-west1.run.app/) · [Get credits](https://molar-builder-rust-production-439771002960.europe-west1.run.app/credits) · [Project examples](https://github.com/yesint/molar_builder_mcp/tree/main/examples)

The Model Context Protocol (MCP) server runs locally. Searching the 730-entry lipid catalog, reading the guides and drafting TOML projects are free and work offline after installation. When you request a build, the client uploads your TOML and the molecular files it references. The hosted service performs the calculations and the client saves a verified ZIP beside the TOML. You do not need a local installation of Rust or GROMACS.

## Installation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run the command for your assistant. The `uvx` command manages Python and the package dependencies.

### Codex

```sh
codex mcp add molar-builder -- uvx molar-builder-mcp
```

### Claude Code

```sh
claude mcp add molar-builder -- uvx molar-builder-mcp
```

### VS Code and Cursor

Use the [installation buttons](https://molar-builder-rust-production-439771002960.europe-west1.run.app/mcp) or configure a local stdio server with the command `uvx molar-builder-mcp`.

### Other MCP clients

Use the following configuration in clients that support `mcpServers`. Replace the project directory with an absolute path on your machine. By default the MCP process uses its working directory. Allow up to 30 minutes per build in the tool timeout settings. In Codex, set `tool_timeout_sec = 1900` under `[mcp_servers.molar-builder]` in `~/.codex/config.toml`.

```json
{
  "mcpServers": {
    "molar-builder": {
      "command": "uvx",
      "args": ["molar-builder-mcp"],
      "env": {
        "MOLAR_PROJECT_ROOT": "/data/study"
      }
    }
  }
}
```

If you prefer pip, use Python 3.11 or later and run `python -m pip install molar-builder-mcp` in a virtual environment. Configure your client to run the installed `molar-builder-mcp` executable directly.

## Try a free query

Restart your assistant if needed and ask it to use MolAR Builder.

> Compare POPC and POPE. Show me their tails and areas per molecule, then draft a 6 nm bilayer project with equal amounts of both lipids. Do not submit the build.

## Submit a build

1. Save a version 3 project from the browser or start with an example below. Keep the referenced files under the TOML directory.
2. [Buy a token separately](https://molar-builder-rust-production-439771002960.europe-west1.run.app/credits). Set `token = "YOUR_PURCHASED_TOKEN"` at the top of the TOML before any tables.
3. Ask the assistant to submit the project.

> Use MolAR Builder to submit study.toml. Tell me where you saved the ZIP and report any minimization warning.

Each accepted job uses one credit (USD 0.50). The service refunds failed computations. During the public beta, submitted data is used for debugging and may also be used to train AI models. Review the [builder’s terms](https://molar-builder-rust-production-439771002960.europe-west1.run.app/#submit) before submitting. Generated systems are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Force field files have their own licenses.

## Command line

```sh
uvx --from molar-builder-mcp molar-builder study.toml
```

After a pip installation, run `molar-builder study.toml`. This creates `study.zip`. Use `--output run.zip` to choose another filename. The client refuses to overwrite an existing ZIP. Check any minimization notice before using the coordinates.

If the connection drops, run the same command with unchanged inputs and the same output path. The adjacent `.zip.job` file lets the client reuse the submission. After download, the client validates the archive, saves it, acknowledges receipt and removes the job file.

The client defaults to the production service. Developers can select another service with `MOLAR_BUILDER_URL` or the CLI option `--url`. See the [HTTP API](https://github.com/yesint/molar_builder_mcp/blob/main/API.md) to submit requests directly.

## Tools and resources

| Tool | Example arguments | Result |
| --- | --- | --- |
| `project_guide` | `{}` or `{"section":"guide/glycans"}` | The tool lists guide and example names or returns one as text. |
| `search_lipids` | `{"query":"18:1","offset":0,"limit":25}` | The tool returns the total and one page of records. The maximum page size is 100. |
| `build_project` | `{"project":"study.toml"}` | The tool submits a paid build, waits for completion and returns the relative ZIP path and any minimization warning. |

The server exposes `molar://guide/<name>`, `molar://examples/<name>` and the complete CSV at `molar://catalog/lipids`.

### Reference

[Project format](https://github.com/yesint/molar_builder_mcp/blob/main/guide/project.md) · [Components and ligand edits](https://github.com/yesint/molar_builder_mcp/blob/main/guide/components.md) · [Protein and PTMs](https://github.com/yesint/molar_builder_mcp/blob/main/guide/protein.md) · [Glycans](https://github.com/yesint/molar_builder_mcp/blob/main/guide/glycans.md) · [Membrane](https://github.com/yesint/molar_builder_mcp/blob/main/guide/membrane.md) · [Lipid catalog](https://github.com/yesint/molar_builder_mcp/blob/main/data/lipids.csv) · [Assembly](https://github.com/yesint/molar_builder_mcp/blob/main/guide/assembly.md) · [Browser workspace](https://github.com/yesint/molar_builder_mcp/blob/main/guide/workspace.md)

### Example projects

[Use cases](https://github.com/yesint/molar_builder_mcp/blob/main/guide/use-cases.md) · [Protein](https://github.com/yesint/molar_builder_mcp/blob/main/examples/protein.toml) · [One ligand](https://github.com/yesint/molar_builder_mcp/blob/main/examples/ligand.toml) · [Multiple ligands](https://github.com/yesint/molar_builder_mcp/blob/main/examples/batch.toml) · [Membrane](https://github.com/yesint/molar_builder_mcp/blob/main/examples/membrane.toml) · [Combined system](https://github.com/yesint/molar_builder_mcp/blob/main/examples/combined.toml)

## Development

From this repository, install the package in a virtual environment and run the tests.

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

The optional integration test requires a local builder checkout, the compiled server and GROMACS. Set `BUILDER_TEST_SERVER`, `BUILDER_TEST_BINARY` and `GMX` to their respective absolute paths.
