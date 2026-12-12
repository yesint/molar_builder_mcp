# Membrane composition, cell dimensions and lipid catalog

Omit `[membrane]` to build a soluble or dry system without a bilayer. Include it without molecular selections for a membrane-only project.

```toml
[membrane]
size_nm = 7.0
xy_margin_nm = 1.0
normalization = "leaflet"
balancing_lipid = "POPC"
lipid_weights = [
    { id = "POPC", lower = 45.0, upper = 70.0 },
    { id = "POPE", lower = 35.0, upper = 10.0 },
    { id = "CHL1", lower = 20.0, upper = 20.0 },
]
```

| Field | Type, units and constraints |
| --- | --- |
| `size_nm` | This required finite number gives the hexagonal cell side length in nm. The minimum is 3.0 and the maximum for a membrane alone is 12.0. With molecular components the builder can enlarge the cell to fit the complex. |
| `xy_margin_nm` | This finite, nonnegative lateral clearance in nm defaults to 0.0. With a complex, the required width includes its XY diameter and twice the margin. |
| `normalization` | Use `"leaflet"` for independent inner and outer percentages or `"total"` for a single distribution across both leaflets. This string is required. |
| `lipid_weights` | Supply an array of tables. Each row requires a unique, case-sensitive catalog `id` and two finite, nonnegative numbers, `lower` (inner) and `upper` (outer). |
| `balancing_lipid` | This optional string specifies a lipid retained in the composition. The builder adjusts its integer count to reduce the area difference between leaflets, including protein cross sections. It removes copies from the larger leaflet if feasible, otherwise it adds copies to the smaller one. |

Weights are relative amounts. Each leaflet must have positive weight before and after rounding. With leaflet normalization, a 3 to 1 ratio gives 75% and 25% within that leaflet. With total normalization, changing one leaflet's weights changes its share of the entire membrane. The service rounds normalized percentages to 0.001 percentage points and uses molecular areas and available space to calculate integer counts. A zero in one leaflet is valid. Rows with zero weight on both sides drop out.

Read `molar://catalog/lipids` for the complete CSV or call `search_lipids` with an ID, family, group or tail fragment. Each row gives the TOML ID, name, family, subfamily, group, tail description and area per molecule in nm². For POPC, `16:0 / 18:1` describes two tails with 16 and 18 carbons and zero and one double bonds, respectively. A blank tail field means the catalog supplies no tail description. Use the ID in the project, for example `CHL1` for cholesterol.
