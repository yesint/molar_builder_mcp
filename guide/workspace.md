# Browser workspace fields

The browser stores optional editor state in `[workspace]`. These fields have no effect on the headless build.

* `page` records `load`, `proteins`, `ligands`, `membrane`, `solvent` or `submit`. `confirmed` contains six booleans in that order. `retained_protein` is a boolean that defaults to false. `active_ligand` is the current zero-based editor index.
* Each `[[workspace.files]]` records `file`, the `extra` flag and two `active_model` indices for the protein and ligand controls. Each nested `[[workspace.files.models]]` records the selected item keys in `selected`, saved expressions in `custom` and unsaved text in `draft`. Each field has a protein entry and a ligand entry.
* `workspace.disabled_membrane` preserves `rows` (id, lower and upper), `per_leaflet`, `size_nm`, `margin_nm` and optional `balancing_lipid`. `workspace.disabled_solvent` preserves `waters_per_lipid`, `clearance_nm`, `salt`, `concentration` and `neutralize`. Use the active project tables to enable those settings.
