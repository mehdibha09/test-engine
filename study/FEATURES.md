# Proposed Engine Features Mapped to Research Findings (Stage A)

| Feature | Research Finding | Existing Implementation | Missing Capability | Proposed Implementation | Priority | Effort |
|---|---|---|---|---|---|---|
| **AI-Agent Tool Layer (MCP + CLI + Python/TS API)** | F2, F3, F6 | Procedural CLI only | Model cannot inspect, direct, or iterate granularly | Typed tool server (`analyze_*`, `generate_*`, `animate_*`, `build_timeline`, `inspect_render`) | **P0 Critical** | Medium |
| **`short.json` v2 Scene-Graph Spec** | F2, F3, F6 | 8 fixed templates | Arbitrary layered composition & keyframe curves | Schema-validated multi-layer scene graph with keyframe tracks & camera rig | **P0 Critical** | Medium |
| **Segmented Puppet + MLS Mesh-Deformation Rig** | F2 | Single-PNG `skew`/`rot` | Independent limb/torso/head articulation | `rig_character` + `animate_object` supporting part layers & OpenCV mesh skinning | **P0 Critical** | High |
| **Multi-Plane 2.5D Parallax & Lighting** | F1, F2 | Flat `draw_bg` JPEG | Foreground/midground/sky depth & volumetric cones | `z`-sorted layer stack, per-layer parallax & depth-of-field blur | **P0 Critical** | Medium |
| **Free-Time + Beat-Aware Montage & Custom Wipes** | F3 | Whole-beat lock only | Sub-beat cuts, J/L audio cuts, matte/foreground wipes | Flexible timeline engine + foreground wipe / match-cut / iris transitions | **P0 Critical** | Medium |
| **Visual Asset & Consistency Manager** | F1, F6 | 4 static cutout PNGs | Pluggable image-gen + subject ref lock + layer separation | `VisualAssetProvider` + `separate_visual_layers` + reference prompt registry | **P1 High** | Medium |
| **Channel Lock & Policy-Aware QC** | F4, F5, F6 | Wrong watermark; naive QC | Enforced `@TheyGotBackUps`, license gate, motion/variety QC | Fixed identity lock, unverified-music publish block, motion-energy & variety QC | **P0 Critical** | Low |
