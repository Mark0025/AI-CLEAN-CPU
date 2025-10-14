#!/usr/bin/env python3
"""
Generate tree.md documentation from project structure.
"""

from pathlib import Path


def generate_tree_md(root_path: Path, output_file: Path, max_depth: int = 3):
    """Generate tree.md file from project structure."""

    def tree_structure(path: Path, prefix: str = "", depth: int = 0):
        """Generate tree structure recursively."""
        if depth > max_depth:
            return ""

        lines = []
        items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))

        for i, item in enumerate(items):
            if item.name.startswith(".") and item.name != ".gitignore":
                continue

            is_last = i == len(items) - 1
            current_prefix = "└── " if is_last else "├── "
            next_prefix = "    " if is_last else "│   "

            if item.is_dir():
                lines.append(f"{prefix}{current_prefix}{item.name}/")
                if depth < max_depth:
                    lines.append(tree_structure(item, prefix + next_prefix, depth + 1))
            else:
                try:
                    size = item.stat().st_size
                    size_str = format_size(size)
                    lines.append(f"{prefix}{current_prefix}{item.name} ({size_str})")
                except (FileNotFoundError, OSError):
                    # Handle broken symlinks or inaccessible files
                    lines.append(f"{prefix}{current_prefix}{item.name} (broken link)")

        return "\n".join(lines)

    def format_size(size_bytes: int) -> str:
        """Format file size in human readable format."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

    # Generate tree content
    tree_content = f"""# Project Structure

Generated on: {Path(__file__).stat().st_mtime}

```
{root_path.name}/
{tree_structure(root_path)}
```

## Key Directories

- **`src/core/`** - Core application logic
- **`src/utils/`** - Utility functions and helpers
- **`src/models/`** - Data models and validation
- **`src/docs/`** - Documentation and guides
- **`scripts/`** - Development and build scripts
- **`.cursor/rules/`** - Cursor AI rules and guidelines

## File Organization

- Maximum 350 lines per file
- Modular structure in `src/`
- Clean imports and separation of concerns
- Auto-generated documentation

## Development

To regenerate this file:
```bash
python scripts/generate_tree.py
```
"""

    # Write to file
    with output_file.open("w") as f:
        f.write(tree_content)

    print(f"Tree structure written to {output_file}")


if __name__ == "__main__":
    import subprocess

    project_root = Path(__file__).parent.parent

    # Try to use treeperm alias first
    try:
        print("🔄 Running treeperm...")
        result = subprocess.run(
            ["treeperm", "once"],
            cwd=project_root,
            capture_output=True,
            text=True,
            shell=True,
        )
        if result.returncode == 0:
            print("✅ treeperm completed successfully")
            print(result.stdout)
        else:
            print("❌ treeperm failed, falling back to Python generation")
            print(result.stderr)
            # Fallback to Python generation
            output_file = project_root / "src" / "docs" / "tree.md"
            generate_tree_md(project_root, output_file)
    except Exception as e:
        print(f"❌ Error running treeperm: {e}")
        print("🔄 Falling back to Python generation...")
        # Fallback to Python generation
        output_file = project_root / "src" / "docs" / "tree.md"
        generate_tree_md(project_root, output_file)
