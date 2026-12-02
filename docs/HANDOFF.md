# Handoff: from the desktop session to the laptop at the Carvera (2026-11-06)

For the Claude session on Amir's laptop. Read this first, then `CLAUDE.md` and `docs/DOCUMENTATION.md` section 1.
It covers what the desktop session did since 2026-10-28 that the laptop doesn't know, and what is open.

Both computers' work is merged on GitHub (`main`, merge commit `1ba6ec2`): the laptop's pin-flip coaster work
(docs section 4) and the desktop's bookmarks. Before working: `git pull`. After: commit and `git push`.

---

## 0. Update from the cloud session (2026-11-07)
- **Plate now 200 x 100 x 3 mm brass**, long side along X (Amir: "rotate 90"). `T = 3.0`, `PLATE = (200, 100)`, `ROT = -90`: bookmark lying along X, tab to the right, name reading upright along the back. It is in the plate's
  **front-left corner**, 6 mm from both edges (x 6.0-125.8, y 6.0-46.1).
- **String hole 6 mm** (Amir's leather cord is 2.6 mm: 6 takes it doubled, as a loop), 3 mm of brass round it, 2.5 mm
  above the cut-outs under it; the tab moved up, the bookmark is now **40.1 x 119.8** (`retab()`: `HOLE_D`, `RING`,
  `NECK`; needs `shapely`, now in requirements.txt).
- **DXF now closed shapes** (`sunflower_on_plate.dxf`): `outline` 1 closed polyline, `cut` 47 closed polylines (one per
  cut-out), `engrave` 18 closed letter outlines, `plate` reference. (Was 2,410 loose lines + 377 splines.)
- **The name without the font:** `art/sunflower_name.json` holds the letter outlines (Edwardian Script, from the
  desktop's export; overlaps resolved even-odd). `name_loops()` uses the font when installed (and refreshes the json),
  else the json. All letters valid; STEP valid.
- **Amir's plan (2026-11-07): thin the plate first, then cut a 0.9 mm bookmark** (Amir: 0.9). `STOCK_T = 3.0`, `T = 0.9`,
  `FACE_D = 2.1`. The DXF has a `face` layer: the bookmark's outline grown by `FACE_OFF` 2.5 mm (room for the 1 mm bit
  and its step), pocketed 0 -> 2.1 with the 3.175 x 12 metal end mill (shortest = stiffest). Then everything starts on that floor:
  `engrave` 2.1 -> 2.3, `cut` (contour inside) and `outline` (contour outside, tabs) 2.1 -> 3.0 with the **1 mm** end mill
  (its ~3 mm flute reaches). The design stays as drawn (no roughing / rounded tips). `MARGIN` now 6 (the pocket is
  3.5 mm in from the plate's edges: bit and collet clear of the L bracket). Time: thinning ~1-1.5 h (~11 cm3 of
  brass), cuts ~30-40 min. Full-area painter's tape + CA under the bookmark area (slugs stay put).
- **Paths (Amir's bits, 2026-11-07):** 1 `face` 2D Pocket, O-flute metal 3.175 x 12, 0 -> 2.1, step 0.3; 2 `outline`
  2D Contour outside, 4 tabs, same bit, 2.1 -> 3.0, step 0.3; 3 `engrave` **2D Contour on line**: the name is now **single-line strokes** (Amir: Hershey
  **scriptc**, `NAME_FONT`; 35 open polylines, 50 mm long), engraving for metal 30 deg x 0.2, 2.1 -> 2.25 (line ~0.28); 4 `cut` 2D Contour
  inside, O-flute metal 1 x 3, 2.1 -> 3.0, step 0.1 (a 2 mm bit leaves 28 uncut bridges). Full-area tape + CA.
- Finish: sand the bottom burrs on 400/600 on glass, polish (Brasso / Flitz), alcohol, then Incralac / clear lacquer or
  Renaissance Wax; optional black paint in the name before polishing.

## 0b. The bottle opener (cloud session, 2026-12-02)
- Amir's picture (`art/opener.png`): a gold bar opener, "NC TRI CATCHERS" in a bold comic italic, a volleyball at the
  right end with speed swooshes. Amir: "around 4 by 18", 3 mm brass; then "shorten it a bit": **160 x 40 x 3**,
  corners R14, ~150 g.
- **The opening as the picture** (Amir: "do the opening area right"): nearly the bar's height (31 across, 4.5 of brass
  each side), straight on the end side (x 16, corners R4). The lip (the edge toward the handle, it hooks under the cap's
  crimp) **bulges into the opening** at the bottom face (x 31 in the middle, 34 at the corners) and is **bevelled** up to
  a straight top edge at x 35.5. The bevel is milled as **4 terraces** (2D pockets 0.6 / 1.2 / 1.8 / 2.4 deep, 1 mm
  end mill), then filed smooth by hand (Studio has no 3D / chamfer path that works here).
- **The ball traced from the picture** (Amir: "do the ball right"): its dark grooves (rim + three groups of curved
  seams) -> outlines, 27 mm across, grooves ~1.2-1.5 wide (`ball()`, `BALL_PX`, `BALL_DARK`). Name in **Bangers**
  (free, OFL, `art/fonts/`), 10 mm letters, rising 6 deg; three tapering swooshes.
- **The 3 mm plate to itself** (Amir: "Sunflower was 1mm"): along the front edge, x 10-170, y 10-50, zero = the
  plate's front-left corner; 200 x 46 left behind it. `check`: ALL OK.
- Files (`export/opener/`): `opener_on_plate.dxf` (layers `engrave`, `bevel_0.6` .. `bevel_2.4`, `hole`, `outline`;
  `plate` for reference only), `opener_on_plate.png`, `opener_detail.png` (close-ups), `opener.step / .stl`.
- **Paths (Makera Studio 2D, plan, not tried).** Feeds from Makera's Carvera Air brass table (2026-12-02 research):
  2-2.5 mm end mills 12000 RPM, feed 300 mm/min, plunge 100, **depth per pass 0.1**; 1 mm end mill 0.05 per pass.
  (The 3.175 isn't in the table: start at the same 300 / 100 / 0.1. The 0.3 per pass written here before was too deep.)
  1 `engrave` 2D Pocket, 1 mm, 0 -> 0.3, step 0.05; 2-5 `bevel_*` 2D Pocket, 1 mm, step 0.05; 6 `hole` 2D Contour
  inside, 3.175, 0 -> 3.1, step 0.1; 7 `outline` 2D Contour outside, 4 tabs, 3.175, 0 -> 3.1, step 0.1.
  Time ~2 h (the cuts: ~0.5 m x 31 passes at 300 mm/min ~ 55 min).
- Research (2026-12-02): flat openers with no bend are sold in 1/8" (3.2 mm) stainless, so a flat 2D lip works.
  Brass is soft: brass openers often have a steel face on the lip; ours will wear slowly (keep the lip's bottom edge
  square). C360 is leaded brass (free-machining): lacquer it, not for food contact (an opener is fine).
- Finish: cut the tabs; file the bevel's steps into one smooth slope (top edge -> the bulge); file / sand the edges
  round; optional black paint in the engraving; polish; lacquer / wax.
- Open: Amir to confirm the look (`opener_detail.png`).

## 1. Where things stand

| Thing | State |
|---|---|
| **Sunflower bookmark** | **Next to cut** (Amir). Designed, all checks pass, placed on his brass plate. No toolpaths yet. Section 2. |
| Olive bookmark (`cad/bookmark.py`) | A first capability test with our own olive branch. Works, checks pass, not wanted for cutting. |
| Olive bookmark from Amir's picture | **Dropped** (Amir: "sunflower only"). The picture (`art/olive.png`) has 0.3-1 mm slits: too fine for a 1 mm end mill; a clean redraw was started and abandoned. |
| Hydrangea bookmark (a picture Amir showed, not saved) | Not started. Assessed only: the flowers are a 3D relief (impossible in 0.8 mm brass); a flat version (cut-outs + engraved petal lines) would be no harder than the sunflower. |
| Board, coaster, back map | Unchanged by the desktop session since 2026-10-28, except the wood-buying notes (docs 1, "Wood to buy"). |
| GitHub repo | **Public** (Amir chose to push it public, 2026-11-06). It holds the seller's two bookmark pictures and the teacher's name. Amir may make it private later. |

---

## 2. The sunflower bookmark

### What it is
- Traced from Amir's picture `art/sunflower.png`: a bought brass bookmark (round ends, ring tab on top, a blank name
  band down the left, sunflowers and flowers cut through). **The design is the seller's: for Amir himself (a gift for
  his son's teacher), not for sale.**
- **40.1 x 115.3 x 0.8 mm**, brass. One piece (nothing falls out when cut).
- Inner lines thinned from the picture's ~2.0 mm to **~1.5 mm** (Amir: "a bit thinner"); the outer frame (~3 mm) and
  the name band keep their full width. Every gap is wide enough for a **1 mm end mill**.
- Name: **"Mrs. Poirier"** (Amir's son's teacher), **Edwardian Script** (`C:/Windows/Fonts/ITCEDSCR.TTF`, the closest
  installed font to the script Amir showed), sized to fill the blank band with 1.5 mm round it (font size 9.2, 37 mm
  long), centred on the band, **engraved 0.2 deep**. Its hairlines are very thin: they may engrave faint. A bolder
  script (e.g. the free Google font Great Vibes, closer to Amir's sample) is an option; not downloaded.
- **On Amir's plate, 100 x 150 (x 0.8 assumed)**: the bookmark along the 150 side, **3 mm from the left edge**, centred
  along the length (x 3.0-43.1, y 17.4-132.6). The right **56 x 150** is left for a second try (Amir: "if we fail we
  try" again). Amir also said "try 1mm": read as the second try; if he meant a 1 mm thick plate, change `T`.

### Files (`export/bookmarks/`)
| File | What |
|---|---|
| `sunflower_on_plate.dxf` | **For Makera Studio.** Origin (0,0) = the plate's **front-left corner**. Layers: `plate` (the plate's edge, reference, not cut), `outline` (bookmark outer edge), `cut` (47 cut-outs), `engrave` (the name, filled letter outlines). |
| `sunflower_on_plate.png` | The layout picture. |
| `bookmark_sunflower.dxf` / `.step` / `.stl` | The bookmark alone, centred on 0,0 (STEP / STL with the name engraved). |

### The code
- `cad/bookmark_sunflower.py check export` (run with `C:/Users/leska/cadenv/Scripts/python`, from the repo root).
- How it works: the picture -> a gold / white mask (saturation > 0.35 or dark = brass; the name band rectangle
  `BAND_PX` filled solid so the picture's name is gone) -> clean-up (specks < 0.3 mm2 dropped) -> thinning (`THIN`
  0.25 mm a side, frame and band kept) -> contours (smoothed, simplified to 0.02 mm) -> build123d face -> extrude `T`,
  name cut `TEXT_D` deep. Scale: the picture's width = 40 mm.
- Parameters to change: `T` (plate thickness), `PLATE`, `MARGIN`, `THIN`, `NAME`, `FONT_FILE`, `NAME_MARGIN`, `TEXT_D`.
- The checks (`bookmark.check`, shared with `cad/bookmark.py`): fits the bed; one piece; gaps narrower than the end
  mill (`TOOL_D` 1.0) that would stay uncut; brass thinner than `MIN_W` 1.0 over more than 2.5 mm; plus on the plate:
  inside with the tool's room, and room for another. Last run: **ALL OK**. (Small round leftovers in sharp inside
  corners, under ~1.2 mm2, are fine: the tool's radius.)
- Total path length: cut-outs ~1.22 m, outline ~0.28 m, name ~0.32 m.
- Viewer: `review/serve.py --port=8771`, then http://localhost:8771/review/?model=bookmarks (the bookmark on the
  plate). `?model=bookmark` = the olive capability test.

### Cutting it (a plan, not tried yet)
Before brass: **run the same file in MDF or wood first** (the laptop's coaster notes apply).

**Check first**
1. **Is there a 1 mm (or smaller) flat end mill?** The design needs one: the laptop notes list the set's 1/8"
   (3.175) end mill, which is **far too big** for the bookmark's gaps. Look in the 26-bit Essential set; if it has
   no 1 mm, buy one (single or two flute, for non-ferrous / brass). If only bigger bits: the design would have to be
   scaled up or laser-cut in thin wood instead.
2. **Measure the plate** (thickness: 0.8 assumed; and 100 x 150).
3. Are the bits fine for brass? Makera sells metal (aluminium / brass) bits separately; a wood bit will cut brass slowly
   but dulls faster.

**Holding** (from the laptop's notes): 2 mm MDF spoil board flat on the bed; the plate on **3-4 short strips** of
double-sided tape (tape over the whole bottom held far too hard), or painter's tape + CA. Thin brass must not lift or
buzz: press it flat; keep auto leveling on (the laptop found 0.22 mm out of level over 137 x 91).

**Zero:** XY = the plate's front-left corner (the DXF origin), Z on top of the plate.

**Toolpaths in Makera Studio (2D), in this order:**
| # | Layer | Path | Bit | Depth |
|---|---|---|---|---|
| 1 | `engrave` | 2D Pocket (or engrave along the outline) | engraving bit (fine V) | 0.2 |
| 2 | `cut` | 2D Contour, **inside** | 1 mm flat end mill | 0.8 + ~0.1 into the spoil board |
| 3 | `outline` | 2D Contour, **outside**, with **3-4 tabs** (short, ~0.3 high) | 1 mm flat end mill | 0.8 + ~0.1 |
| - | `plate` | none (reference only) | | |

Brass starting points (no test yet: try in the spare area first): step-down ~0.1 mm (8 passes), slow feed
(~150-250 mm/min), slow plunge, a drop of lubricant (WD-40 / cutting oil), clear chips. Time: about 1.5 m of cutting x
8 passes = ~12 m: **roughly 45-60 min**, plus a few minutes for the name.

**Known Makera Studio issues (from the laptop):** the 2D Chamfer path wrote G-code with no feed ("Alarm: Undefined feed
rate"); Studio has no V-carve path. Neither is used here.

**After:** cut the tabs, file / sand the burrs, polish.

---

## 3. Other things from the desktop session

- **Wood buying** (Amir is in **Cary, NC**, has **no saw**): the cut list and shops are in docs section 1 ("Wood to
  buy"). Local: Capitol City Lumber (Raleigh, 919-832-6492, cuts to size), Woodcraft Raleigh (919-781-1911), Anchor
  Hardwoods, The Hardwood Store of NC (Gibsonville). Online: MakerStock (3/4 walnut only 4-1/2 wide, min 12" = 305 mm:
  too long for a 300 mm bed without a saw), Woodworkers Source (Arizona, ships; custom cuts by quote). Amir was writing
  to Capitol City; nothing confirmed bought. Board halves: 4/4 walnut S2S, **7-3/4 x 11-5/8, no bigger** (300 x 200
  bed).
- **Inlay vs epoxy:** Amir asked about the YouTube method (one plug per colour, hammered in). It is a V-carve inlay;
  explained, epoxy kept (the turquoise look; more forgiving). No change to the board.
- **Epoxy for hot mugs:** most tabletop epoxy softens at 50-60 C; a heat-resistant epoxy for a coaster.
- **Amir writes in English and sometimes asks for Hebrew** (he asked for one explanation in Hebrew).
- `review/serve.py` now serves: `board` (default), `coaster`, `bookmark`, `bookmarks`.
- `requirements.txt` + README "On another computer" section: how to set up the Python env on the laptop.

## 4. Open questions for Amir
1. A 1 mm end mill: does he have one? (Blocks the bookmark.)
2. The plate: 0.8 thick? And did "try 1mm" mean a 1 mm plate?
3. Keep Edwardian Script, or download a bolder script (Great Vibes)?
4. Make the GitHub repo private?
