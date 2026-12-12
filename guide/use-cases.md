# Complete project examples

Read each template through `project_guide` using the name below or open the corresponding `molar://examples/…` resource. Replace the token placeholder, filenames and model numbers before submitting.

| Example | What the project builds |
| --- | --- |
| `examples/protein` | The builder selects protein atoms from model 1 of `protein.pdb` and solvates them in 0.15 M NaCl. Use the protein guide to retain chains or add mutations, disulfides and PTMs. |
| `examples/ligand` | The builder prepares all atoms in the first record of `ligand.sdf` and exports the dry ligand topology. Supply a chemically complete record with the intended bond orders, hydrogens, formal charges and 3D coordinates. |
| `examples/batch` | A single `batch.sdf` supplies three ligand records in one submission. Use `models = [1, 3]` to omit the second record. For several ligand residues in one PDB or CIF model, use `models = [1]` and a ligand expression such as `"resname LIG DRG"`. For separate files, repeat the selection table. |
| `examples/membrane` | The builder places POPC and cholesterol in a 6 nm bilayer with different leaflet compositions, then adds water and ions. No molecular file is required. |
| `examples/combined` | The builder combines a membrane protein, a ligand, a POPC and cholesterol bilayer, water and ions. The protein and ligand coordinates must already describe their relative pose. The service can orient the complex and enlarge the cell. |

The batch example selects all listed records in one project. To run independent solvated systems for different ligands, submit separate projects. Each submission uses a separate credit. For a combined system with a bound ligand in the protein file, replace the two example selections with the single complex selection in `guide/components`. To add a glycan, adapt the attachment site and sequence in `guide/glycans`.
