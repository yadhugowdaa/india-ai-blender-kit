# Advertising Short: shared kit + hand-off rules (read before building any scene)

Plan: ../visual-plan-v1.md. Voice 56.7 s. VERTICAL 1080x1920, 30 fps, Cycles, motion blur on.
Look bar = Dhruv "2027" 3D scenes, better than yesterday's ~80% match. No subtitles. Text ONLY where the plan has it
($1.3 TRILLION on the coin, the notice, 1841 clock, 25% wedge, V. B. PALMER sign), inside title-safe (inner 90%), readable size.

## Files (copy all into one folder on the render computer)
- kit30.py: setup (CPU; set env GPU=OPTIX or CUDA on the laptop), streak_grass, sky, halo, look_at, smooth, resumable render.
- human_kit.py: make_person (tiny figures). adkit.py: vertical setup, GLOBAL frame map, Planet, coin_sun, sky presets NIGHT/DAWN, sun_lights, finish (haze + glow + barrel + render).
- scene01_02.py: example scene (shots 1+2). Test frame: scene01-test-frame.jpg.

## Blender version (1 Jan 13:45 UTC): ALL computers use Blender 5.3.0 (same as the laptop)
Cloud install: curl -sSL https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz | tar xJ -C /home/user
Cloud run (needs Vulkan via lavapipe, else it dies on libEGL):  sh b5.sh sceneXX.py   (see b5.sh)
adkit.finish() supports 5.x node-group compositing. Shader MixRGB still works in 5.3 shaders; in the COMPOSITOR use ShaderNodeMath / ShaderNodeMix.

## Look rules after luffy's "Claudish" note (1 Jan 13:32 UTC) - apply to EVERY scene
- ONE mood per scene: deep blue night + warm gold (or the scene's one colour). No rainbow, no full-saturation icons. Ad posters: HueSat 0.5, warm tint.
- Real stuff, not primitives: rooftops with parapets, water tanks, wires, window rows, streets, frames + supports on hoardings.
- Depth: foreground / middle / far layers, haze grows with distance (adkit.HAZE_DUSK, haze ~0.85), softer contrast far away.
- Scale: tiny silhouetted people against the light.
- Coin-sun: adkit.coin_sun(..., worn=0.45) = patina, scratches, bead ring, slightly uneven stamp.
- Film grain: added at the JOIN step (ffmpeg noise=alls=6:allf=t), not in Blender.

## Render rule (this is what lets every computer work at once)
Each scene script is deterministic (random.seed) and renders GLOBAL frame numbers, so any computer renders any range:
  FA=200 FB=260 RES=100 SPP=16 OUT=frames/ blender -b -P scene03_05.py      (laptop: add GPU=OPTIX)
Frames: JPEG q92 named NNNN.jpg. Keep frames OFF project storage (9.4/10 GB). Resumable: existing frames are skipped.
Speed measured 1 Jan: cloud 4 CPU ~40 s/frame; LAPTOP RTX 3050 OPTIX 12.7 s/frame (Blender 5.3, 1.4 GB VRAM), 1080x1920 16 spp.

## Shared rules
- Camera: 1080x1920, sensor_fit HORIZONTAL, lens 20-26 mm, barrel 0.06 in finish(). Slow continuous moves, ease in/out, >=2.5 s readable hold on each main object.
- Light: key SUN from BEHIND the subject (from the sun toward camera) + weak cool fill from camera side. Figures = silhouettes (silhouette_mat) when backlit.
- Sky: navy depth + stars, warm only near the sun (adkit NIGHT/DAWN, key between presets to relight inside one shot).
- The coin-sun: adkit.coin_sun(). Same object everywhere the sun appears (Egypt dawn sun, 25% coin, ending).
- Haze: finish() mist over ground only, never over the sky. Post glow tiny (silhouettes must stay black).
- Toy scale is fine: only the picture matters. Planet R 150 default.

## Joins (frame numbers are GLOBAL; scene A's LAST frame must equal scene B's FIRST frame on screen)
| Join | Frame | What both sides must show |
|---|---|---|
| 02 -> 03 | 186/187 | Amber dawn, coin-sun centred, ~18% of frame width, centre at ~40% from top; sand planet curve at ~52% from top; no screens left. 03 starts here and descends into the Egypt street. |
| 03 -> 04 | 450/451 | Papyrus notice fills ~80% of frame width, centred, gold coin resting on it lower right. |
| 04 -> 05 | 621/622 | Wide of the street from ~12 m up, weaver shop warm-lit, others dim, red cloth down the street. |
| 05 -> 06 | 750/751 | Gold threads from readers converge on the shop door; camera looking down ~35 deg. |
| 06 -> 07 | 867/868 | Film-burn flash (2D, in the join): ~3 frames near-white. 07 starts on night sky with stars settling. |
| 07 -> 08 | 1104/1105 | Camera ~3 m above the giant newspaper page, columns running away to the horizon, thousands of tiny readers. |
| 08 -> 09 | 1416/1417 | Street of the page at dusk, Palmer's office door centred, window warm. |
| 09 -> 10 | 1503/1504 | Same framing, camera starts rising. 10 must end on the opening composition of 01 (coin-sun + screen planet). |

## Sun, coin and sky upgrade (1 Jan 13:55 UTC) - use in every scene with a sun or sky
- A.molten_sun(loc, r): giant sun sphere, big smeared cream/rust molten blotches (like his sun), darker limb, halo, strength 1.05 (no white clipping), no haze (pass_index 1).
- A.coin_sun(..., worn=0.45): same molten flow on the face, CALMED behind the lettering (inner disc blends to smooth gold) so $1.3 TRILLION stays the clearest text; darker stamped letters.
- A.cloud_deck(z, size, sun_loc, density, scale, stretch, lit_pow, center): camera-only emissive cloud layers lit warm toward the sun, navy elsewhere. Stack 2-3 for depth, e.g. cloud_deck(160, 2400, sun, density=0.5, scale=5, stretch=3.5) + cloud_deck(70, 1400, sun, density=0.45, scale=9, stretch=4, lit_pow=9, center=(0, 250)). When you use decks, pass clouds=0 to A.sky.
- kit30.sky: horizon->mid->top blend is now SMOOTHERSTEP over a wider range (no hard band where navy meets the warm horizon).
- Example + still: suntest.py, sun-coin-clouds-test.jpg.
