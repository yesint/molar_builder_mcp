# Protein preparation, mutations, disulfides and PTMs

Select an atomistic protein in `components.selections`. The builder merges the selected protein atoms and assigns new zero-based residue indices. All residue references below use this merged protein before the chain filter. PDB residue labels and the original model's residue indices may differ. If chains from separate inputs share an ID, the builder assigns a free ID to the later chain.

| Field in `[protein]` | Type and behavior |
| --- | --- |
| `chains` | If present, this nonempty array of one-character strings retains the named chains. Omission retains all selected protein chains. |
| `orient` | This boolean defaults to false in a submitted TOML. True requests automatic membrane orientation when a membrane is present. Use false for a preoriented complex. |
| `ss_bonds` | This array of two-integer arrays specifies disulfides between retained cysteines. The default is empty. Each pair identifies the two residue indices. |
| `mutations` | This array of tables defaults to empty. Each entry requires an integer `residue` and a string `target`. The builder applies one mutation per site before PTMs. |
| `ptms` | This array of tables defaults to empty. Each entry specifies one modification on one retained residue. |

```toml
[protein]
chains = ["A", "B"]
orient = true
ss_bonds = [[4, 28], [52, 89]]

[[protein.mutations]]
residue = 8
target = "SER"

[[protein.ptms]]
residue = 8
type = "phosphorylation"
charge = -1

[[protein.ptms]]
residue = 35
type = "palmitoylation"
```

Replace the example indices with sites in the selected protein. The supported mutation targets are ALA, ARG, ASN, ASP, CYS, GLN, GLU, GLY, HIS, ILE, LEU, LYS, MET, PHE, PRO, SER, THR, TRP, TYR and VAL.

## Modification fields

Each `[[protein.ptms]]` requires `residue` as a nonnegative integer. The `type` string defaults to `"phosphorylation"`. Specify it explicitly for portability. Use integer `charge` only for phosphorylation. Use the strings `iupac` and `root_anomer` only for glycosylation. A cysteine used for a disulfide cannot also carry a lipid.

| Exact type | Site and options |
| --- | --- |
| `phosphorylation` | SER, THR or TYR accepts a phosphate with `charge = -2` (default) or `-1`. |
| `palmitoylation` | CYS SG receives a palmitoyl group (CYSP). |
| `glycine_myristoylation` | N-terminal GLY N receives a myristoyl group (GLYM). |
| `lysine_myristoylation` | LYS NZ receives a myristoyl group (LYSM). |
| `farnesylation` | CYS SG receives a farnesyl group (CYSF). |
| `geranylgeranylation` | CYS SG receives a geranylgeranyl group (CYSG). |
| `triacylation` | N-terminal CYS uses N and SG (CYSL). |
| `glycosylation` | ASN ND2, SER OG or THR OG1 accepts a glycan. See `guide/glycans`. |
