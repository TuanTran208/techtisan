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
---
trigger:
  - type: file_matching
    pattern: "**/*.py"
description: "Strict Python coding guidelines and PEP-8 conventions for ai-training"
---

# Python Code Style Guide

All Python code in this workspace must adhere to high-quality software engineering standards. This rule is automatically active for any Python development.

## 1. Type Hinting
*   **Mandatory**: All public functions, methods, and class attributes must have explicit type hints.
*   **Optional**: Private functions/helper methods should have type hints where it aids readability.
*   Use standard typing types or built-in generics (e.g., `list[str]`, `dict[str, int]`) for Python 3.9+.

```python
# Correct
def calculate_area(width: float, height: float) -> float:
    return width * height

# Incorrect
def calculate_area(width, height):
    return width * height
```

## 2. Docstrings and Documentation
*   Use **Google Style** docstrings for all modules, classes, and public functions.
*   Docstrings must include:
    *   A brief summary of what the function does.
    *   `Args:` section detailing each parameter and its type.
    *   `Returns:` section detailing the return value and its type.
    *   `Raises:` section if the function explicitly raises exceptions.

```python
def fetch_user_data(user_id: int) -> dict[str, str]:
    """Fetches user metadata from the local database.

    Args:
        user_id: The unique identifier of the user.

    Returns:
        A dictionary containing the user's details.

    Raises:
        ValueError: If the user_id is negative.
    """
    if user_id < 0:
        raise ValueError("User ID must be non-negative.")
    return {"id": str(user_id), "name": "Anonymous"}
```

## 3. Strict Quality Guards
*   **No Mutable Defaults**: Never use mutable objects (like lists, dicts, or sets) as default arguments in functions.
    ```python
    # Correct
    def add_item(item: str, items: list[str] | None = None) -> list[str]:
        if items is None:
            items = []
        items.append(item)
        return items

    # Incorrect
    def add_item(item: str, items: list[str] = []) -> list[str]:
        items.append(item)
        return items
    ```
*   **No Wildcard Imports**: Avoid `from module import *`. Explicitly import what you need or import the module itself.
*   **Exception Handling**: Never catch generic exceptions unless you re-raise or explicitly log them. Avoid bare `except:`. Always specify the exception type (e.g., `except ValueError:`).

---
trigger:
  - type: file_matching
    pattern: "**/config/*.{json,yaml,yml,ini} || **/scripts/**/*.{sh,py,bat}"
description: "IT security compliance, secrets protection, and automation rules for dev/pipeline scripts"
---

# IT Department: Security & Pipeline Rules

This file outlines strict configuration security guidelines and code safety rules for all automated shell scripts, pipeline packages, and server-side utilities.

## 1. Credentials & Secrets Protection
*   **No Hardcoded Secrets**: Secrets, access keys, databases passwords, and personal API tokens must **never** be written directly inside configuration files or python scripts.
*   **Environment Variables**: All pipeline keys must be fetched from standard environment variables (e.g., `os.environ.get("PIPELINE_DB_PASS")`) or resolved dynamically via a local credentials vault.

## 2. Shell Script Execution Safety
*   **Use Strict Shell Checks**: Any bash script (`.sh`) must declare `set -euo pipefail` at the top to prevent silent script execution failures.
*   **Explicit Workspaces**: Commands must never write temporary scratch assets to root systems (`/tmp`, `/etc`). Always use the system environment-provided temp folder (`$PIPELINE_TMP`) and delete files upon task completion.

## 3. Configuration Integrity
*   **JSON/YAML Schema Validation**: All configuration changes deployed to production environments (e.g., `assets_config.json`) must pass strict schema validation against their target schema definition.
