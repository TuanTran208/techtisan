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
