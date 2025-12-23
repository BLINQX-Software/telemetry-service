#!/usr/bin/env python3
"""
Organize documentation files into docs/ folder.
Keeps README.md and CHANGELOG.md in root, moves others to docs/.
"""

import os
import shutil
from pathlib import Path

# Files to move to docs/
DOC_FILES = [
    'CONFIGURATION_EXAMPLES.md',
    'PROJECT_SUMMARY.md',
    'QUICK_START.md',
    'RATE_LIMITS.md',
    'USAGE_GUIDE.md',
]

# Files to keep in root
ROOT_FILES = [
    'README.md',
    'CHANGELOG.md',
]

def main():
    """Move documentation files to docs/ folder."""
    print("Organizing documentation files...")
    print()
    
    # Create docs directory if it doesn't exist
    docs_dir = Path('docs')
    docs_dir.mkdir(exist_ok=True)
    print(f"✓ Created/verified docs/ directory")
    
    # Move files to docs/
    moved = 0
    for file in DOC_FILES:
        if Path(file).exists():
            dest = docs_dir / file
            shutil.move(file, dest)
            print(f"✓ Moved {file} -> docs/{file}")
            moved += 1
        else:
            print(f"  Skipped {file} (not found)")
    
    print()
    print(f"Moved {moved} file(s) to docs/")
    print()
    
    # Verify root files are still there
    print("Root documentation files:")
    for file in ROOT_FILES:
        if Path(file).exists():
            print(f"✓ {file}")
        else:
            print(f"✗ {file} (missing!)")
    
    print()
    print("Documentation organization complete!")

if __name__ == '__main__':
    main()

