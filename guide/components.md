# Molecular inputs, selections and ligand edits

Repeat `[[components.selections]]` for each source or group of models that shares a pair of selections. Entries are evaluated in array order, then in the order of the model numbers.

| Field | Type and rules |
| --- | --- |
| `file` | A required relative path to a UTF-8 PDB, mmCIF (`.cif` or `.mmcif`) or SDF (`.sd` or `.sdf`) file under the TOML directory. Use forward slashes. |
| `models` | A required array of positive integers. Model 1 is the first model or SDF record in file order. Use `[1]` for a single structure. |
| `protein_selection` | A Molar expression evaluated on each model. The default empty string selects no protein. |
| `ligand_selection` | A Molar expression on the same model. The default empty string selects no ligand. |

A nonempty expression must match atoms. The protein and ligand selections must be disjoint. Both fields can be empty for an unused model in a saved workspace. Use `"protein"` for recognized protein residues, `"protein and chain A"` to restrict the chain, or `"all"` for an already isolated component. A ligand selection such as `"resname LIG"` selects matching residues. Use `"resindex 12 19"` for specific zero-based residue indices in the model. `"index 0:3"` selects atoms by zero-based index. Parentheses and `and`, `or`, `not` combine expressions.

```toml
[[components.selections]]
file = "inputs/complex.cif"
models = [1]
protein_selection = "protein and chain A"
ligand_selection = "resname LIG"
```

For PDB and mmCIF, the builder groups ligand atoms by residue in increasing residue index order. Covalently linked residues cannot be prepared as separate ligands. For SDF, each nonempty record delimited by `$$$$` is one model. Selecting the whole record preserves its SDF annotations. Selecting a subset exports the selected atoms as CIF. Supply coordinates in a common frame for molecules to be assembled together.

## Edited ligands

Repeat `[[components.edited_ligands]]` once per replacement. Set `ligand` to the one-based position among all selected ligands, including earlier files. Provide exactly one of `file` (relative path to an edited CIF) or `cif` (the complete mmCIF text in a TOML multiline string). The replacement supplies coordinates and connectivity for parameter generation. The original selection stays in the project.

```toml
[[components.edited_ligands]]
ligand = 2
file = "edits/ligand-2.cif"
```
