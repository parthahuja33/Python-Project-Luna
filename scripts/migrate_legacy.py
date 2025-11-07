#!/usr/bin/env python3
"""
Migration script to move legacy code to archive.

This preserves the original implementation while transitioning to Luna 2.0.
"""

import shutil
import sys
from pathlib import Path


def main() -> int:
    """Main migration function."""
    print("\n🔄 Luna Legacy Code Migration\n")
    print("=" * 60)

    project_root = Path(__file__).parent.parent

    # Files to move to legacy directory
    legacy_files = [
        "Speech_Emotion_Recognition.py",
        "Voice_Navigate_Command.py",
        "Email_Speech_Automation.py",
        "Instructions.txt",
        "Project_Names.txt",
        "pywhatkit_dbs.txt",
    ]

    # Create legacy directory
    legacy_dir = project_root / "legacy"
    legacy_dir.mkdir(exist_ok=True)

    print(f"➤ Creating legacy directory: {legacy_dir}\n")

    moved_count = 0
    for filename in legacy_files:
        source = project_root / filename
        if source.exists():
            dest = legacy_dir / filename
            print(f"  Moving: {filename}")
            shutil.move(str(source), str(dest))
            moved_count += 1
        else:
            print(f"  Skipped: {filename} (not found)")

    # Create README in legacy directory
    legacy_readme = legacy_dir / "README.md"
    legacy_readme.write_text("""# Legacy Luna Code

This directory contains the original Luna implementation (v1.x).

These files are preserved for reference but are **no longer actively maintained**.

## Original Files

- `Speech_Emotion_Recognition.py` - Main voice command loop
- `Voice_Navigate_Command.py` - File navigation via voice
- `Email_Speech_Automation.py` - Email automation with voice

## Running Legacy Code

If you need to run the old implementation:

```bash
cd legacy
python Speech_Emotion_Recognition.py
```

**Note**: The legacy code has known issues:
- Hardcoded credentials (security risk!)
- No error handling
- No modular structure
- No tests

Please use Luna 2.0 instead (`luna run`).

## Migration Guide

See [MIGRATION.md](../MIGRATION.md) in the project root for details on what changed and why.
""")

    print(f"\n✓ Moved {moved_count} files to legacy/")
    print("✓ Created legacy/README.md")
    print("\n" + "=" * 60)
    print("\n✅ Migration complete!")
    print("\nLegacy files are preserved in: legacy/")
    print("You can now safely use Luna 2.0\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())

