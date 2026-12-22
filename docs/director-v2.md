
### Story order (Dec 22)
- `tools/check_rest.mjs` also checks what lies inside what (`CUTS`) and that every object goes through its states in recipe order (`ORDER`). Add a line to `ORDER` for a new object with states.
- Greens go on after the sauce: `plate` syncs `scallion_cut` with `plater` per bowl. The ladle's portion and what lies in the wok between two states (raw egg, scallion whites) are drawn by the director from the schedule (`LOAD`, `INWOK`), not listed in the JSON.
- Places with a `ref` or `node` use `offset`; their `at` is only the fallback. Moving such a place means editing `offset`.
- The cycle restarts behind a short dip to dark (`renderFrame` in `main.js`): props and one cook are not where they started.
