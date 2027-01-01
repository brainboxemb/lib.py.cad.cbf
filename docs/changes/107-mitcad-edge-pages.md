# MitCAD edge queries return pages

**Kind:** a mistake in CBF on MitCAD 0.100.0. Complex solids can fail when choosing a chamfer or fillet.

## Example and measurements

The unchanged extended test models reproduce it: feature_chains/counterbored-flange-fresh-six,
nested-tooling-explicit and pin-fin-heatsink-fresh-four. Their expected volumes are independently
calculated in test.cad.cbf. All passed on both programs at Docker v0.3.20. On the v0.3.21 candidate
all three pass on SolidCraft 0.79.0; MitCAD refuses them before measurement.

| Example | By hand (mm³) | MitCAD 0.100.0 |
| --- | ---: | --- |
| Counterbored flange | 125864.76807342148 | TypeError |
| Nested tooling | 92279.56889998629 | TypeError |
| Pin fin heatsink | 37012.54951611023 | TypeError |

## Cause and solution

The actual geometry-enabled edges query can return a page with 40 rows, offset 0 and total 47.
The old reply was a list. CBF's edge reader iterates the object as if it were the list and reads
a key as an edge. Keep list replies working. Read all pages of the edge inventory using the same
body and geometry query, checking offsets, totals and unique row indices. Refuse an incomplete
or inconsistent result with BackendError. Do not select only the first page, change the public
API, change CAD geometry, alter edge selection or modify independent expectations.

Put the page retrieval in the MitCAD Design query layer; the edge reader continues to use the
same rows. The existing small models and former MitCAD version do not need a different API.

## Ready when

- Unit tests cover a complete list, 40+7 paginated rows, and refusal of missing or repeated rows.
- The three previously passing consumer cases pass their unchanged measurements and local checks
  on the exact new image. Recheck the previously open nested-tooling-plate case separately.
- Existing CBF checks on both old engines remain unchanged. No new limit is accepted.
