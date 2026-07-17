---
trigger:
  - type: file_matching
    pattern: "**/anim/**/*.{ma,mb,fbx}"
description: "Rigging standards, hierarchy conventions, and transform rules for Animation/Layout"
---

# Animation Department: Rigging & Transform Rules

This document specifies joint structure, naming conventions, and animator-facing rig requirements to ensure asset compatibility with the retargeting and layout pipelines.

## 1. Joint Naming & Suffix Conventions
All joint/bone nodes in a character or prop rig must follow strict naming structures:
*   **Prefixes**: Use prefix modifiers to define lateral placement in 3D space:
    *   `L_` for Left side (e.g., `L_Shoulder_Jnt`)
    *   `R_` for Right side (e.g., `R_Knee_Jnt`)
    *   `C_` or no prefix for center line nodes (e.g., `C_Spine_01_Jnt`)
*   **Suffixes**: Always tag nodes with their appropriate type:
    *   `_Jnt` = Rig Bind Joint
    *   `_Ctrl` = Animator Control Curve
    *   `_Loc` = Rig Space Locator

## 2. Zeroed Transforms and Scale
*   **Controls Rest Pose**: All `_Ctrl` nodes must have translations, rotations, and scales set exactly to default values in their rest pose:
    *   `Translate X, Y, Z` = `0.0, 0.0, 0.0`
    *   `Rotate X, Y, Z` = `0.0, 0.0, 0.0`
    *   `Scale X, Y, Z` = `1.0, 1.0, 1.0`
*   **No Scale Compensation**: Joint nodes must never use Segment Scale Compensate, as this breaks FBX skeletal exports to Unreal Engine and Unity.

## 3. Reference Namespace Protection
*   All referenced character and asset rigs must reside inside their individual referenced namespaces (e.g., `CH_Hero:`). Animation keyframes should strictly live on control objects inside this namespace.
