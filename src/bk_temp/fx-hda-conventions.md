---
trigger:
  - type: file_matching
    pattern: "**/fx/**/*.{hda,otl,hip,hipnc}"
description: "Rules for FX simulation files and Houdini Digital Assets (HDAs)"
---

# FX Department: Houdini & Sim Rules

These rules enforce clean setup, efficient cache management, and standardized user interfaces inside SideFX Houdini for all FX and simulation artists.

## 1. HDA Interface & Naming
*   **HDA Suffix**: All Houdini Digital Assets (HDAs) must be named in PascalCase with a `_HDA` suffix: `FX_<FXType>_<Name>_HDA` (e.g., `FX_Pyro_Campfire_HDA`).
*   **Parameter Color Coding**:
    *   **User inputs** (e.g., density, velocity scale): Standard background.
    *   **Internal knobs / System diagnostics**: Muted gray/disabled.
*   **Clean Network Layout**: Overlapping node wires or cluttered subnets are unacceptable. Use network box tags and color coding (green for generators, blue for shaders, purple for solvers).

## 2. Hard Disk Cache Restrictions
*   **Never Cache to Network Storage**: Never write frame simulation caches directly to shared network mount drives (e.g., `/mnt/pipeline/`). It slows down network bandwidth for the entire studio.
*   **Local High-Speed Cache**: Always set your file cache paths to point to your workstation's high-speed local NVMe scratch disk:
    *   **Path syntax**: `$LOCALSCRATCH/hcache/$HIPNAME/$OS.$F4.bgeo.sc`
*   **Production compression**: Always use `.bgeo.sc` (Blosc compressed) rather than uncompressed `.bgeo` files to save disk allocation.

## 3. Simulator Optimization
*   **Voxel Sizes**: Never kick off a farm simulation with a voxel grid spacing lower than `0.02` without supervisor approval. Keep prototyping grids between `0.08` and `0.15`.
