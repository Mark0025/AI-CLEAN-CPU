#!/bin/bash
# treeperm - Generate project tree documentation with file watching
# Add to .zshrc: alias treeperm="bash /path/to/scripts/treeperm.sh"

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TREE_FILE="$PROJECT_ROOT/src/docs/tree.md"
WATCH_DIRS="$PROJECT_ROOT/src $PROJECT_ROOT/scripts $PROJECT_ROOT/.cursor"

# Function to generate tree
generate_tree() {
    echo "🔄 Generating tree.md..."
    cd "$PROJECT_ROOT"
    python scripts/generate_tree.py
    echo "✅ tree.md updated"
}

# Function to watch for changes
watch_changes() {
    echo "👀 Watching for changes in: $WATCH_DIRS"
    echo "Press Ctrl+C to stop watching"
    
    # Use fswatch if available, otherwise use inotifywait
    if command -v fswatch &> /dev/null; then
        fswatch -o $WATCH_DIRS | while read; do
            generate_tree
        done
    elif command -v inotifywait &> /dev/null; then
        inotifywait -m -r -e modify,create,delete,move $WATCH_DIRS | while read; do
            generate_tree
        done
    else
        echo "❌ No file watcher available. Install fswatch or inotify-tools"
        echo "Generating tree once..."
        generate_tree
    fi
}

# Main function
main() {
    case "${1:-watch}" in
        "once")
            generate_tree
            ;;
        "watch")
            watch_changes
            ;;
        "help")
            echo "Usage: treeperm [once|watch|help]"
            echo "  once  - Generate tree.md once"
            echo "  watch - Watch for changes and regenerate (default)"
            echo "  help  - Show this help"
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use 'treeperm help' for usage information"
            ;;
    esac
}

main "$@"
