# Gotham Night Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Replace the flat SVG profile with looping cinematic Gotham scenes and a matching avatar.

**Architecture:** Each scene is a GLSL fragment shader plus an HTML/SVG text layer, on one page driven by `window.at(phase)`. `render.mjs` films it in headless Chrome and `webpmux` packs the frames. `live.py` keeps generating the data SVGs.

**Tech Stack:** WebGL2, puppeteer-core, cwebp/webpmux, Python 3 + fonttools (existing).

**Spec:** `docs/superpowers/specs/2026-12-31-gotham-night-design.md`

## Global Constraints

- Colours: `#050507`, `#16161b`, `#ff1a35`, `#7a0614`, smoke white text. No other accent.
- Scenes 1200 px wide; at most 2 MB each, 14 MB for the page.
- Motion is periodic in the loop phase `uP` (0..1); non-periodic noise is crossfaded over the loop.
- Every scene has a still, used through `<picture>` for reduced motion, and alt text.
- The daily Action keeps running only `scripts/live.py` with `requirements.txt`.
- Work on branch `gotham-night`. No push without the owner's word.

## Review Focus

- Loop seam: last frame to first frame differs no more than ordinary neighbouring frames.
- Phone width (~360 px): scene titles stay readable.
- Light GitHub theme: scenes have clean edges on white.
- A day or a year with no contributions: `live.py` still renders.
- Avatar at 40 px in a circle: ears and eyes are still recognisable.

---

### Task 1: Studio, scene 1 and avatar

**Files:** Create `scripts/gotham/{studio.html,studio.js,render.mjs,check.py,package.json}`, `scripts/gotham/glsl/{common,batman,hero,avatar}.glsl`; output `images/gotham/hero.webp`, `hero-still.webp`, `avatar.jpg`; move old avatar to `avatar-stone.jpg`.

**Interfaces:** Produces `node render.mjs [--preview] [scene...]`; GLSL `float sdBatman(vec3 p)`, `float sdHead(vec3 p)`; uniforms `uR` (resolution), `uP` (phase), `uL` (loop seconds); `python check.py [scene...]`.

- [x] Write `check.py`: asserts size limit, dimensions, still present, and seam difference at most 1.5x the largest neighbouring difference (lightning excluded by using the median of the ten frames around the seam). Run it: fails, files missing.
- [x] Build the studio, shared noise, Batman SDF, hero shader and text layer. Preview at several phases and correct by eye.
- [x] Render the avatar from the same head; view at 460, 200 and 40 px in a circle.
- [x] Render the hero; `check.py hero` passes. Commit.
- [ ] **Stop: owner approves the look of Batman, scene 1 and the avatar.**

### Task 2: Story scenes `signal`, `dive`, `chase`, `dawn`

**Files:** Create one GLSL file per scene; add entries to the scene table in `studio.js`.

- [ ] For each scene: preview at four phases, correct, render, `check.py <scene>` passes, commit.

### Task 3: Project scenes `delebanana`, `bflow`, `bint` and `stack`

**Files:** As Task 2. Copy and the 16 technologies come from `scripts/art.py`; icons from `scripts/assets/icons.json`.

- [ ] Same cycle per scene. Credits to qxbao stay visible in `bflow` and `bint`.

### Task 4: Live SVGs and buttons

**Files:** Modify `scripts/live.py`, `scripts/art.py`; create `scripts/test_live.py`.

- [ ] Test `stats(user)` and `city(user)` with an all-zero year and a normal year: both write valid XML.
- [ ] Add rain, fog and the signal to `city`; restyle the buttons; tests pass. Commit.

### Task 5: README and clean-up

- [ ] Assemble README in spec order; delete the generators and images it no longer uses.
- [ ] View the page at 900 and 360 px on light and dark; check every link and the total weight. Commit.
- [ ] Show the owner; push only when told to.
