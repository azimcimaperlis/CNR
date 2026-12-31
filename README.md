# CNR proposal: 2D plan, 3D model and land issue

Interactive pages for reading CNR's topography and drainage report for the CIMA Bukit Keteri plant, Perlis.

- 2D plan: https://azimcimaperlis.github.io/CNR/
- 3D model: https://azimcimaperlis.github.io/CNR/3d/
- Land issue: https://azimcimaperlis.github.io/CNR/land/

To run locally, serve the folder (`python3 -m http.server`). Opening `index.html` directly as a file does not work, because the page loads `plan-data.json` and the images beside it.

## What is shown

- A simplified base plan redrawn from the survey, with buildings, existing drains, ponds and the river. The original survey can be switched on.
- CNR's proposed works, version 09.12.2026 (sheets 05 to 10/17), as a selectable layer: two sedimentation ponds, cut-off drain, discharge drain, concrete road, transfer drain and others.
- A ground level map built from 1,469 levels read from the survey, with 14 named zones from low to high.
- A plain-language summary, a 9-step guided tour, a glossary, changes since version 14.10.2026 and questions for CNR.
- A price list (BQ) check in `bq/` (built by `tools/bq-page.py`): CNR's quantities against its drawings, its report and its own arithmetic. Unit rates are left out.
- Optional satellite imagery, loaded live from Esri World Imagery. No satellite image is stored in this repo.
- A land issue page: the four strips CNR suspects are outside the lot boundary (drawing 17/17), subject to a certified survey.

## Drain colours

Black: new drain carrying coal water. Blue: new drain carrying rain or settled water. Grey: existing drain.

## Files

- `index.html`: 2D page. `3d/index.html`: 3D page, with its data embedded. It falls back to a CPU renderer when WebGL is not available. `land/index.html`: land issue page.
- `plan-data.json`: lines of the proposed works, zones and flow arrows.
- `base-clean.webp`, `base.webp`, `prop.webp`: simplified plan, original survey and CNR's drawing.
- `aras.png`, `aras-grid.png`: ground level colour map and 1 m level grid.
- `data/`: survey levels (z, E, N; `il` = drain invert), lot boundary and zones.
- `tools/`: working scripts. They depend on intermediate files that are not stored here.

## Limits

- CNR's Northing labels differ by 50 m between the north and south sheets. The sheets are joined by matching buildings, using the south sheet's labels.
- Levels between survey points are estimated in a straight line. There are no survey points inside buildings.
- Zones and numbered points were placed by hand. The orifice position follows the report text, because it is not marked on the drawings.
- Building heights in the 3D model are satellite estimates, not survey heights. The two silos west of the packing plant (roof 55 m), the largest silo (wall 45 m, cone to 52.3 m) and the pre-heater steel frame (FL+65 800) follow CIMA's as-built drawings. The other silos, the top of the pre-heater, the line 2 pre-heater tower (not outlined in CNR's drawing) and the eastern coal store were measured from shadow length and roof offset in the 0.34 m satellite image of 25 February 2026, to about 5 m. The towers' outlines are approximate. The other buildings use Google Open Buildings 2.5D Temporal (CC BY 4.0), median of 2019, 2021, 2022 and 2023 inside each CNR outline, and can be out by several metres. Values: `tools/building-heights.json`.
- Heights of the old wall, the tank and the toilet in the 3D model are estimates.
- The two existing coal stores in the north are shown half see-through after completion, because CNR does not say whether they are kept.
- This is a summary for reference, not a construction drawing.

Source: CNR final report CNR/NCSI/3392/2026/001 and drawings CNR/CIMA/3392/01–17/17 (09.12.2026). Survey by Prismatic Survey.
