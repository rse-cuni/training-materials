# Results dashboard: design spec (v0.3)

Agreed with the front-end group. Applies to every results table we ship, so
users see the same look across tools.

## Look and feel
- Header: app name on the left, a thin trail of small paw prints running
  across the full width underneath (SVG, 30% opacity, colour `#8B5E3C`).
- Font: "Nunito", fallback sans-serif. Body 14px, table 13px.
- Background `#FFF8F0`, table stripes `#F5EBDD`.

## Flags in tables
- Do not colour the whole cell. Put a small paw-print badge next to the value:
  - low  -> blue paw `#3A7BD5`
  - high -> orange paw `#E8833A`
  - critical -> red paw `#C62828` and bold value
- Tooltip on the badge: analyte, the range used, and the unit.
- Ranges always come from the reference file in the project, never hard-coded.

## Table columns
- Order: ID, name, sex, age, date, then the measured values.
- If the data have a `species` or `breed` column, show it right after ID.
- Hide internal columns (anything starting with `_`).

## Empty and loading states
- Loading: animated row of paw prints walking left to right.
- No data: a sleeping dog illustration, text "Nothing to fetch yet."

## Open questions
- Dark mode: postpone.
- Export button: PDF or only CSV? Ask the users.
