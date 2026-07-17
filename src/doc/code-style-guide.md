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