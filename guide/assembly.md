# Solvation, salt and exported files

Every service project needs an `[assembly]` table. For a dry system, set only `add_solvent = false`. For a hydrated bilayer, use a table like this one.

```toml
[assembly]
add_solvent = true
waters_per_lipid = 50.0
water_clearance_nm = 1.0
salt = "NaCl"
concentration_molar = 0.15
neutralize = true
```

| Field | Type, units and behavior |
| --- | --- |
| `add_solvent` | This boolean defaults to true. False disables water and ion placement and ignores the remaining solvent settings. |
| `waters_per_lipid` | A hydrated membrane requires a finite positive target number of water molecules per lipid. The builder may add more to satisfy clearance. Without a membrane the value defaults to zero and has no effect on sizing. |
| `water_clearance_nm` | Solvation requires a finite nonnegative number in nm. In a membrane it sets the minimum water clearance beyond the solute along Z. For soluble systems it expands the solute bounding sphere to size a rhombic dodecahedral box. |
| `salt` | Solvation requires one of the case-sensitive strings `"NaCl"`, `"KCl"`, `"CaCl2"` or `"MgCl2"`. |
| `concentration_molar` | Solvation requires a finite, nonnegative salt concentration in mol/L. Use 0.0 for no added salt. |
| `neutralize` | Solvation requires this boolean. True requests counterions to neutralize the net charge, including at zero salt concentration. |

The service prepares the molecular components, constructs any membrane, generates a topology and applies the requested solvation. Ordinary builds perform restrained minimization and export `system.gro`, `topol.top`, topology includes, preparation inputs and applicable GROMACS MDP files. The force field is available separately from `/api/assembly/force-field.zip`.

Dry ligand-only jobs run GROMACS preprocessing and skip minimization and equilibration. Their ZIP contains ligand topology includes in `top/` and the replay inputs. Identical ligands can share a topology. To obtain a solvated system topology and coordinates, enable solvent and provide all required solvent settings.
