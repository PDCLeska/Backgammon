# Backgammon board: project context

Amir's first project on his new Makera Carvera Air (desktop CNC): a wooden backgammon board, folding case, checkers.
Same way of working as `C:\Users\leska\wave-machine` and `C:\Users\leska\nightstand`: Amir gives the specs and tests;
Claude writes, runs and verifies everything. Keep updates short and plain. Every mistake costs wood: test cuts in
cheap stock (pine / MDF) first. Start the next session from `docs/DOCUMENTATION.md` section 1.

## Machine
- Carvera Air, 3-axis work area 300 x 200 x 130 mm (retail spec sheets; Makera's own page says 360 x 240: confirm on
  the machine). Every part must fit that with the tool around its outline: `make.py check` says the margin.
- CAM: Makera CAM / Makera Studio takes STEP, STL, SVG, DXF. `make.py export` writes STEP + STL per part.

## Decisions (2026-10-28, v0 draft: all open until Amir says)
- Two halves, one solid tray each (190 x 286 x 18), field pocketed 10 deep, points V-carved + epoxy filled, butt hinges
  recessed into the inner rims (all milled from the top face), magnets in the outer rims. Open 380 x 286, closed
  190 x 286 x 36 (checkers and dice inside).
- Checkers 21 x 6 (Amir, 2026-10-28: 6 in a row on a point, 10 mm left in the middle between two full rows).
- Amir (2026-10-28): **points are inlays** in the board wood; **no storage
  pockets** (no room at this size). Inlay order and the cutting sheet: docs 2.2.
- Amir (2026-10-28): **walnut board, epoxy points** (turquoise + deep blue, V-carved pockets, sharp tips; two pours,
  faced flush with the O-flute). Look from his reference photo: turquoise rim line, rim diamonds, chamfered edges.
  Process: docs 2.2; tools: docs 2.5.
- Amir (2026-10-28): the back engraved first (one flip): sea-floor contour map, Saronic Gulf to Syros, across both
  backs, no route (`art/topo.py`). Then the face side in one clamping, blue pour first, outline last.

## CAD
- Env: `C:\Users\leska\cadenv` (build123d). `cad\board.py` = model, `cad\make.py check export`.
- **Coaster first** (Amir, 2026-10-28): the practice piece with every board technique, `cad\coaster.py check export`,
  viewer `?model=coaster`, back map `art\coaster_map.py`. Docs section 3.
- **Coaster on the epoxy blank** (Amir, 2026-11-04; was the pin-flip test plate): 150 x 101 x 10 epoxy tooling board,
  90 x 90 coaster, pins + witness windows, open-sea map on the back, V-carve only, outline with tabs.
  `cad\pintest.py check export`. Docs section 4. Amir works **2D** in Makera Studio (two DXFs, two WCS).
- **Sunflower bookmark** (Amir, next to cut): 2026-11-07 plan = his **200 x 100 x 3 mm** brass plate thinned to
  **0.9** where the bookmark goes (`face` layer, 0 -> 2.1), then outline (3.175 metal), name (single-line Hershey scriptc,
  2D Contour on line, 30 deg x 0.2 metal engraving), cut-outs (1 x 3 metal O-flute, contour inside),
  `cad\bookmark_sunflower.py check export` -> `export\bookmarks\`, viewer `?model=bookmarks`.
  **Amir, 2026-12-02: the sunflower was 1 mm** (cut from 1 mm sheet, not the thinned 3 mm plate; the code still
  holds the 0.9 / thinning plan, not updated). **Read `docs/HANDOFF.md` first** (what the desktop session did, and what's open).
- **Bottle opener** (Amir, 2026-12-02, beside the bookmark): a 160 x 40 x 3 brass speed opener (was 180; Amir: "shorten it a bit") from his picture
  ("NC TRI CATCHERS", volleyball, swooshes), alone on the 200 x 100 x 3 plate (x 10-170, y 10-50, zero
  front-left; 200 x 46 left behind it). Font Bangers (`art/fonts/`, OFL). `cad\opener.py check export` -> `export\opener\`. HANDOFF 0b.
- **Walnut opener with a steel insert** (Amir, 2026-12-03, his picture; replaces the brass bar): 170 long, head 56,
  handle 36 (end R16, Amir 2026-12-07), walnut 19. Face: name + swooshes + traced ball pocketed 1.8 for yellow epoxy (ball reversed: 2 mm wood seams, yellow panels). Back: a
  bought 40 mm stainless insert (TECARATE kit, wood screws) flush in a pocket, blind cap recess behind it. Flip on the
  L bracket. Amir, 2026-12-05: walnut 18.5; **two on his 190 x 140 blank**, nested head to tail, the second says "Cheers!" with a beer mug (3 mm line) instead of the ball, and 3 x 6x3 fridge magnets in its handle back (`opener_wood.py pair`). Insert: 39.5 measured; opening + screws traced from his scan (art/insert_scan.jpg, check picture export/opener_wood/insert_check.png), lip toward the handle; thickness still a PLACEHOLDER. `cad\opener_wood.py check
  export` -> `export\opener_wood\`.
- Back map: `art/topo.py` (GMRT data -> contours -> `art/back_map.json`, preview png, `export/bg_back_*.dxf`).
- Viewer: `review\serve.py --port=8771` -> http://localhost:8771/review/ (rebuilds on save; fold slider, Carvera bed outline).
- Run `check` before handing over any geometry change; say which files changed.
- Bought-part sizes (hinges, magnets) are placeholders until chosen / measured: docs "Missing info".
- Ask before changing things he said to hold ("let's talk first" means no edits yet).
