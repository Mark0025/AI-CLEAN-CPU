#!/usr/bin/env python3
"""Disk cleanup CLI tool using the async disk analyzer."""

import argparse
import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Load environment variables
load_dotenv()


async def analyze_disk_space(directory: Path, show_details: bool = False):
    """Analyze disk space and show results."""
    from core.disk_analyzer import DiskSpaceAnalyzer

    print(f"🔍 Analyzing disk space in: {directory}")
    print("=" * 60)

    analyzer = DiskSpaceAnalyzer(max_workers=8)

    # Run analysis
    categorized_items = await analyzer.analyze_directory(directory)

    # Get summary
    summary = analyzer.get_summary(categorized_items)

    print("📊 Analysis Results:")
    print(f"   Total items: {summary['total_items']}")
    print(f"   Total size: {summary['total_size_formatted']}")
    print(
        f"   Safe to delete: {summary['safe_items']} items ({summary['safe_size_formatted']})"
    )
    print(
        f"   Review needed: {summary['caution_items']} items ({summary['caution_size_formatted']})"
    )

    print("\n📁 Categories:")
    for category, info in summary["categories"].items():
        if info["count"] > 0:
            print(
                f"   {category:15} {info['count']:4d} items ({info['size_formatted']:>10})"
            )

    if show_details:
        print("\n🎯 Top Space Wasters:")
        top_culprits = analyzer.get_top_culprits(categorized_items, limit=15)
        for i, item in enumerate(top_culprits, 1):
            safety_icon = (
                "✅"
                if item.safety_level == "safe"
                else "⚠️"
                if item.safety_level == "caution"
                else "❌"
            )
            print(
                f"   {i:2d}. {safety_icon} {analyzer._format_size(item.size):>10} - {item.path.name}"
            )
            print(f"       {item.description}")
            if len(str(item.path)) > 80:
                print(f"       {str(item.path)[:77]}...")
            else:
                print(f"       {item.path}")
            print()

    return categorized_items, summary


async def analyze_system_wide(directory: Path, show_details: bool = False):
    """Analyze system-wide disk space and show results."""
    from core.disk_analyzer import DiskSpaceAnalyzer

    print(f"🌍 Analyzing system-wide disk space from: {directory}")
    print("=" * 60)

    analyzer = DiskSpaceAnalyzer(max_workers=12)

    # Run system-wide analysis
    categorized_items = await analyzer.analyze_system_wide(directory)

    # Get summary
    summary = analyzer.get_summary(categorized_items)

    print("📊 System Analysis Results:")
    print(f"   Total items: {summary['total_items']}")
    print(f"   Total size: {summary['total_size_formatted']}")
    print(
        f"   Safe to delete: {summary['safe_items']} items ({summary['safe_size_formatted']})"
    )
    print(
        f"   Review needed: {summary['caution_items']} items ({summary['caution_size_formatted']})"
    )

    print("\n📁 Categories:")
    for category, info in summary["categories"].items():
        if info["count"] > 0:
            print(
                f"   {category:15} {info['count']:4d} items ({info['size_formatted']:>10})"
            )

    if show_details:
        print("\n🎯 Top Space Wasters:")
        top_culprits = analyzer.get_top_culprits(categorized_items, limit=20)
        for i, item in enumerate(top_culprits, 1):
            safety_icon = (
                "✅"
                if item.safety_level == "safe"
                else "⚠️"
                if item.safety_level == "caution"
                else "❌"
            )
            print(
                f"   {i:2d}. {safety_icon} {analyzer._format_size(item.size):>10} - {item.path.name}"
            )
            print(f"       {item.description}")
            if len(str(item.path)) > 80:
                print(f"       {str(item.path)[:77]}...")
            else:
                print(f"       {item.path}")
            print()

    return categorized_items, summary


async def cleanup_safe_items(categorized_items: dict, dry_run: bool = True):
    """Clean up safe items."""
    from core.disk_analyzer import DiskSpaceAnalyzer

    analyzer = DiskSpaceAnalyzer()

    # Get safe items
    safe_items = [
        item
        for items in categorized_items.values()
        for item in items
        if item.safety_level == "safe"
    ]

    if not safe_items:
        print("No safe items to clean up.")
        return

    print(f"\n🧹 {'Dry run' if dry_run else 'Cleaning up'} safe items...")
    print(f"   Found {len(safe_items)} safe items")

    # Show what will be deleted
    total_size = sum(item.size for item in safe_items)
    print(f"   Total size: {analyzer._format_size(total_size)}")

    if dry_run:
        print("\n   Top items that would be deleted:")
        for item in safe_items[:10]:
            print(f"     - {analyzer._format_size(item.size):>10} - {item.path.name}")

        if len(safe_items) > 10:
            print(f"     ... and {len(safe_items) - 10} more items")
    else:
        # Actually clean up
        results = await analyzer.cleanup_safe_items(safe_items, dry_run=False)

        print("\n✅ Cleanup complete!")
        print(f"   Deleted: {len(results['deleted_items'])} items")
        print(f"   Space freed: {results['total_size_freed_formatted']}")

        if results["failed_items"]:
            print(f"   Failed: {len(results['failed_items'])} items")
            for item in results["failed_items"][:5]:
                print(f"     - {item['path']}: {item['error']}")


async def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(description="Disk space analyzer and cleaner")
    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory to analyze (default: current directory)",
    )
    parser.add_argument(
        "--system",
        "-s",
        action="store_true",
        help="Analyze entire system (Mac root directory)",
    )
    parser.add_argument(
        "--user", "-u", action="store_true", help="Analyze user home directory only"
    )
    parser.add_argument(
        "--details",
        "-d",
        action="store_true",
        help="Show detailed information about space wasters",
    )
    parser.add_argument(
        "--cleanup",
        "-c",
        action="store_true",
        help="Clean up safe items (dry run by default)",
    )
    parser.add_argument(
        "--force",
        "-f",
        action="store_true",
        help="Actually delete files (use with --cleanup)",
    )
    parser.add_argument(
        "--workers",
        "-w",
        type=int,
        default=8,
        help="Number of worker threads (default: 8)",
    )
    parser.add_argument(
        "--max-depth",
        type=int,
        default=None,
        help="Maximum directory depth to scan (default: unlimited)",
    )

    args = parser.parse_args()

    # Determine target directory
    if args.system:
        directory = Path("/")
        print("🌍 Analyzing entire Mac system...")
        print("⚠️  This may take a while and requires appropriate permissions.")
    elif args.user:
        directory = Path.home()
        print(f"👤 Analyzing user home directory: {directory}")
    else:
        directory = Path(args.directory).resolve()
        print(f"📁 Analyzing directory: {directory}")

    if not directory.exists():
        print(f"❌ Directory does not exist: {directory}")
        sys.exit(1)

    if not directory.is_dir():
        print(f"❌ Path is not a directory: {directory}")
        sys.exit(1)

    try:
        # Analyze disk space
        if args.system:
            categorized_items, summary = await analyze_system_wide(
                directory, args.details
            )
        else:
            categorized_items, summary = await analyze_disk_space(
                directory, args.details
            )

        # Clean up if requested
        if args.cleanup:
            dry_run = not args.force
            if dry_run:
                print(
                    "\n⚠️  Running in DRY RUN mode. Use --force to actually delete files."
                )
            else:
                print("\n⚠️  WARNING: This will actually delete files!")
                response = input("Are you sure? (yes/no): ")
                if response.lower() != "yes":
                    print("Cancelled.")
                    return

            await cleanup_safe_items(categorized_items, dry_run=dry_run)

        # Show potential savings
        if summary["safe_size"] > 0:
            print(
                f"\n💡 Potential savings: {summary['safe_size_formatted']} by cleaning safe items"
            )

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
