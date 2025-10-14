# Architecture Overview

## System Design

The AI Cleanup Assistant follows a modular, type-safe architecture with clear separation of concerns.

## Core Principles

1. **Type Safety First** - Pydantic models for all data validation
2. **Clean Imports** - Abstract JSON loading behind module functions
3. **Proper Async** - Handle cancellation and use proper error handling
4. **User Experience** - Rich formatting, progress bars, clear error messages
5. **Code Quality** - Ruff, Black, MyPy for automatic quality checks

## Architecture Diagram

```mermaid
graph TD
    A[User Input] --> B{Interface Type}
    B -->|Interactive| C[Chat Interface]
    B -->|CLI| D[Click CLI]

    C --> E[Command Handler]
    D --> E

    E --> F[Business Logic]
    F --> G[Disk Analyzer]
    F --> H[Progress Logger]

    G --> I[File System]
    H --> J[Logs]

    F --> K[Response Builder]
    K --> L[User Output]
```

## Module Structure

### Core Modules

- **`src/core/interface/`** - User interfaces (CLI, Chat)
- **`src/core/analyzer/`** - Disk analysis and file processing
- **`src/core/ai/`** - AI-related functionality (future)

### Utility Modules

- **`src/utils/logging/`** - Logging and progress monitoring
- **`src/utils/async/`** - Async utilities and error handling

### Data Models

- **`src/models/`** - Pydantic data models and validation

## Data Flow

1. **User Input** → Interface (CLI or Chat)
2. **Command Processing** → Command Handler
3. **Business Logic** → Core functionality
4. **File Analysis** → Disk Analyzer
5. **Progress Updates** → Progress Logger
6. **Response Building** → User-friendly output

## Key Patterns

### Async Error Handling

```python
try:
    results = await asyncio.gather(*tasks, return_exceptions=True)
except KeyboardInterrupt:
    logger.info("Operation cancelled by user")
    # Cancel all tasks
    for task in tasks:
        if hasattr(task, 'cancel'):
            task.cancel()
    raise
```

### Type Safety

```python
from src.models.data_models import SpaceItem, AnalysisResult

def analyze_directory(path: Path) -> AnalysisResult:
    # Type-safe analysis
    pass
```

### Clean Imports

```python
from src.core.commands import get_numbered_commands
from src.utils.logging.progress_logger import ProgressLogger
```

## File Organization Rules

- **Maximum 350 lines per file**
- **Modular structure in `src/`**
- **Clean imports and separation of concerns**
- **Auto-generated documentation**

## Development Workflow

1. **Code Quality** - Run linters before changes
2. **Type Safety** - Use Pydantic models
3. **Async Patterns** - Proper error handling
4. **Documentation** - Keep docs updated
5. **Testing** - Test both interfaces
