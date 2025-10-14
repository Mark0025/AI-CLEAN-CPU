# AI Cleanup Assistant

A professional disk cleanup tool with both interactive and command-line interfaces.

## Quick Start

### Installation

```bash
# Install dependencies
uv add click rich loguru pydantic mypy ruff black

# Run the application
uv run main.py
```

### Basic Usage

#### Interactive Mode (Recommended)

```bash
uv run main.py
# Choose from numbered menu (1-8)
```

#### Command Line Mode

```bash
# Scan user directories
uv run python src/core/interface/cli.py scan

# Analyze current directory
uv run python src/core/interface/cli.py analyze

# Interactive cleanup
uv run python src/core/interface/cli.py cleanup
```

## Features

- **🔍 Smart Analysis** - Finds space wasters intelligently
- **🛡️ AI File Protection** - Protects .claude, .cursor, .warp files
- **📊 Real-time Progress** - Rich progress bars and logging
- **🎯 Interactive Mode** - Step-by-step cleanup process
- **⚡ Fast & Safe** - Async operations with proper error handling

## Architecture

### Core Components

- **CLI Interface** - Click-based command-line interface
- **Chat Interface** - Interactive numbered menu system
- **Disk Analyzer** - Async file system analysis
- **Progress Logger** - Real-time progress monitoring
- **Data Models** - Pydantic type-safe data structures

### Key Files

- `src/core/interface/cli.py` - Main CLI interface
- `src/core/interface/chat_interface/` - Interactive menu system
- `src/core/analyzer/disk_analyzer.py` - Disk analysis engine
- `src/utils/logging/progress_logger.py` - Progress monitoring
- `src/models/data_models.py` - Type-safe data models

## Development

### Code Quality Tools

```bash
# Fix linting issues
ruff check . --fix

# Format code
black .

# Check types
mypy .

# Run all checks
pre-commit run --all-files
```

### File Organization

- Maximum 350 lines per file
- Modular structure in `src/`
- Clean imports and separation of concerns
- Auto-generated documentation

## Commands

| Command | Description               |
| ------- | ------------------------- |
| `1`     | Scan user directories     |
| `2`     | Interactive cleanup       |
| `3`     | Analyze current directory |
| `4`     | Find & delete empty files |
| `5`     | List directory contents   |
| `6`     | Change directory          |
| `7`     | Show help                 |
| `8`     | Exit                      |

## Safety Features

- **AI File Protection** - Never deletes AI conversation files
- **Dry Run Mode** - Preview changes before applying
- **Progress Monitoring** - Real-time feedback on operations
- **Error Handling** - Graceful handling of interruptions
- **Logging** - Comprehensive logging for debugging
