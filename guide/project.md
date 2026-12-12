# Project format and build workflow

Use a MolAR Builder service project. The browser's Save Project action writes this format. The standalone bilayer-builder CLI uses a different schema. Use the complete examples in `examples/` as starting points. The browser can also import standalone lipid count declarations. Save the imported composition as a service project before submission.

| Root key | Type and meaning |
| --- | --- |
| `format_version` | Set this required integer to 3. |
| `token` | The headless API requires the 64 hexadecimal characters of a credit token as a quoted string. Buy it separately on the service's `/credits` page and put it before any table. |
| `components` | This optional table selects molecules and supplies ligand edits. See `guide/components`. |
| `protein` | This optional table controls chain retention, orientation, mutations, disulfides and PTMs. See `guide/protein` and `guide/glycans`. |
| `membrane` | This optional table adds a hexagonal bilayer. See `guide/membrane` and `molar://catalog/lipids`. |
| `assembly` | This required table controls solvation and ion placement. See `guide/assembly`. |
| `workspace` | The browser saves editor state here. The service ignores this table during computation. See `guide/workspace`. |

Select at least one molecular component or define a membrane. Save the project as a UTF-8 TOML file. The client uses its filename stem as the project name. Use 1–120 ASCII characters, starting with a letter or digit. The remaining characters can also include spaces, periods, underscores and hyphens.

Call `build_project` with the relative TOML path. The client sends the referenced molecular files with the project, waits for computation, verifies the ZIP and saves it alongside the TOML. For example, `study/run.toml` produces `study/run.zip`. Each accepted build costs one credit. The service refunds a failed computation. If the connection breaks, retry the same unmodified project with the same output path. The client reuses its saved job key. Use a new output name for a different build.

The ZIP contains a replayable project and inputs under `input/`. Add the token again before a new submission. For a list of example projects and how to adapt them, read `guide/use-cases`.
