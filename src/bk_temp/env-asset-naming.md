---
trigger:
  - type: file_matching
    pattern: "**/env/**/*.{fbx,obj,ma,mb}"
description: "Asset validation and modeling rules for the Environment Art department"
---

# Environment Department: Asset Rules

This file defines the strict production rules for environment artists, level designers, and modelers. All environment assets must comply before being published to the production pipeline.

## 1. Naming & Directory Convention
All environment asset files must reside under `assets/env/` and follow strict suffix naming conventions:
*   **Static Meshes**: `SM_<AssetName>_<LOD>.fbx` (e.g., `SM_CliffRock_A_LOD0.fbx`)
*   **Materials**: `M_<MaterialName>` (e.g., `M_GraniteMoss`)
*   **Textures**: `T_<TextureName>_<MapType>.<ext>` (e.g., `T_CliffRock_A_BC.tga`)
    *   `BC` = Base Color / Albedo
    *   `N` = Normal Map
    *   `ORM` = Occlusion-Roughness-Metallic (Packed Channel Map)

## 2. Technical Modeling Budgets
*   **Vertex Budget (LOD0)**: 
    *   Hero assets (e.g., main temple gates, large rock towers): Max **50,000** triangles.
    *   Props / Scatter assets (e.g., barrels, small rocks): Max **5,000** triangles.
*   **UV Coordinates**:
    *   **UV Channel 0**: Dedicated to texture coordinates (no overlaps, efficient shell packing).
    *   **UV Channel 1**: Dedicated to lightmaps (no overlaps, strictly 0-1 space, sufficient spacing for bleed prevention).

## 3. Scale and Origin
*   **Scale**: The scene scale must be set to **Centimeters** (1 unit = 1cm).
*   **Pivot Point / Origin**:
    *   For tileable environment structures (walls, pillars): Pivot must sit perfectly on the grid corner or snap points.
    *   For props/scatter: Pivot must be centered at the base of the mesh (`Z = 0`) to allow quick snapping to terrain.
