# Motion & Animation Analysis (Stage A)

## 1. Visual Inspection Findings (Reference Thumbnails vs Baseline Renders)
Visual inspection of `maxresdefault` and `hq1..3` frames across all 5 VictoryPeak Shorts vs the baseline `akhwari-last-place`, `rudolph-leg-brace`, and `kerri-strug` contact sheets confirms **why the baseline felt like illustrated slides**:

1. **Multi-Plane Depth & Perspective Camera Moves vs Flat 2D Zooms:**
   - References place characters inside **3D-perspective scenes** (`Sktw77x2T0s` aerial chasm, `dElqN1jWfQ4_hq2` over-the-boat POV with searchlight cone and ocean surf, `baMwZD7Tink_hq3` pull-up rig framed through foreground gym beams).
   - Baseline (`engine/gfx.py:108-112`) moves a single flat JPEG at `parallax=0.6` behind a single pasted cutout.
2. **True Pose / Limb Articulation vs Affine Whole-Sprite Skew:**
   - References show continuous pose changes per beat/action (clenching fist, arm reaching for brass bell, bicycle kick stages, boxing dodge/counter, knife chipping rock).
   - Baseline (`engine/templates.py:88-137`) applies `rot = 2.2 * sin(...)`, `skew = 0.035 * sin(...)`, and `sy = 1 - 0.022 * abs(cos(...))` to **one frozen PNG**. Limbs never bend or separate.
3. **POV & Framing Variety vs Center-Pasted Cutouts:**
   - References alternate extreme close-ups (`XMWLmYrZRSA_hq1/2` 3/4 portrait, `baMwZD7Tink_hq1` tight exhaustion face), POV hands (`dElqN1jWfQ4_hq2`), and wide establishing vistas.
   - Baseline repeats centered medium-full cutouts (`akhwari_0.png` at `0.00s`, `4.53s`, `9.08s`; `akhwari_2.png` at `36.33s`, `40.87s`, `45.42s`).

## 2. Animation Technique Classification & Open-Source Reproducibility
| Technique | Visual Impact | Baseline Status | Stage B Open-Source Solution |
|---|---|---|---|
| **Multi-part segmented / mesh-warped character rigs** | Critical | Missing (`skew` only) | Separate torso/head/limb layers + OpenCV MLS/piecewise mesh deformation (`animate_object`) |
| **Multi-plane 2.5D parallax camera** | Critical | Single flat BG JPEG | `z`-ordered layer stack with independent camera parallax + depth blur (`animate_camera`) |
| **Diegetic graphic inserts & props** | High | Crude Skia stopwatch | Illustrated layered prop assets + animated needles/water/sparks/cracks |
| **Volumetric light cones & atmospheric particles** | High | Basic flat circles | Screen-blended gradient cones, layered rain/snow/dust sheets at near/far `z` |
| **Speed-line & silhouette strobe climax** | High | Basic (`impact`/`silhouette`) | Dynamic radial speed-lines + multi-pose silhouette frames |
