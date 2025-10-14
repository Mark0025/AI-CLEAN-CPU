# Pydantic at Boundaries: Performance vs Safety

## The Core Principle

**Validate at the edges, not in the hot paths.**

Pydantic is perfect for I/O boundaries but adds overhead in hot loops. Use the right tool for the job.

## Visual Architecture

```mermaid
graph TD
    A[External Input] --> B[Boundary Layer]
    B --> C[Pydantic Validation]
    C --> D[Internal Processing]
    D --> E[Hot Path Processing]
    E --> F[Dataclass/Simple Types]
    F --> G[Output]

    H[CLI Input] --> I[Pydantic Model]
    J[JSON Config] --> I
    K[API Request] --> I

    I --> L[Validated Data]
    L --> M[Business Logic]
    M --> N[Dataclass Objects]
    N --> O[Fast Processing]

    style C fill:#ff9999
    style F fill:#99ff99
    style I fill:#ff9999
    style N fill:#99ff99
```

## Runtime Performance Analysis

### Pydantic Overhead (Even v2)

```python
# What happens at runtime with Pydantic
from pydantic import BaseModel, Field
from dataclasses import dataclass

# Pydantic - Heavy but safe
class PydanticItem(BaseModel):
    path: str = Field(..., description="File path")
    size: int = Field(..., ge=0, description="Size in bytes")
    is_file: bool = Field(..., description="Is file or directory")

# Dataclass - Lightweight but fast
@dataclass(slots=True)
class DataclassItem:
    path: str
    size: int
    is_file: bool
```

**Performance Comparison:**

- **Pydantic creation**: ~2-5μs per object
- **Dataclass creation**: ~0.1-0.3μs per object
- **Memory overhead**: Pydantic ~3x larger
- **Validation cost**: Pydantic adds 10-50x overhead

## Boundary Design Pattern

### 1. Input Boundaries (Use Pydantic)

```python
# src/adapters/config_loader.py
from pydantic import BaseModel, Field
from typing import List

class CleanupConfig(BaseModel):
    """Configuration from JSON/env - validate at boundary"""
    max_workers: int = Field(default=6, ge=1, le=20)
    dry_run: bool = Field(default=True)
    exclude_patterns: List[str] = Field(default_factory=list)

    def to_internal(self) -> 'InternalConfig':
        """Convert to fast internal representation"""
        return InternalConfig(
            max_workers=self.max_workers,
            dry_run=self.dry_run,
            exclude_patterns=tuple(self.exclude_patterns)  # Immutable
        )

# src/domain/internal_models.py
@dataclass(slots=True, frozen=True)
class InternalConfig:
    """Fast internal representation - no validation overhead"""
    max_workers: int
    dry_run: bool
    exclude_patterns: tuple[str, ...]
```

### 2. Hot Path Processing (Use Dataclass)

```python
# src/core/analyzer/disk_analyzer.py
@dataclass(slots=True)
class SpaceItem:
    """Hot path object - optimized for performance"""
    path: Path
    size: int
    is_file: bool
    category: str

    @property
    def size_human(self) -> str:
        """Computed property - no validation overhead"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if self.size < 1024.0:
                return f"{self.size:.1f} {unit}"
            self.size /= 1024.0
        return f"{self.size:.1f} PB"
```

### 3. Output Boundaries (Use Pydantic)

```python
# src/adapters/response_builder.py
class AnalysisResult(BaseModel):
    """Output to CLI/API - validate at boundary"""
    total_size: int = Field(..., ge=0)
    item_count: int = Field(..., ge=0)
    categories: Dict[str, List[SpaceItem]] = Field(default_factory=dict)

    @classmethod
    def from_internal(cls, internal_data: InternalAnalysis) -> 'AnalysisResult':
        """Convert from fast internal representation"""
        return cls(
            total_size=internal_data.total_size,
            item_count=internal_data.item_count,
            categories=internal_data.categories
        )

@dataclass(slots=True)
class InternalAnalysis:
    """Fast internal representation"""
    total_size: int
    item_count: int
    categories: dict[str, list[SpaceItem]]
```

## Real-World Example from Our Codebase

### Current (Pydantic Everywhere - Slow)

```python
# In src/models/data_models.py - EVERYWHERE
class SpaceItem(BaseModel):  # ❌ Heavy in hot loops
    path: Path = Field(..., description="Path to file")
    size: int = Field(..., ge=0, description="Size in bytes")
    is_file: bool = Field(..., description="Is file or directory")
    # ... validation overhead on every creation
```

### Improved (Boundary Pattern - Fast)

```python
# src/adapters/models.py - Input/Output boundaries
class SpaceItemInput(BaseModel):  # ✅ Only at boundaries
    path: str = Field(..., description="Path to file")
    size: int = Field(..., ge=0, description="Size in bytes")
    is_file: bool = Field(..., description="Is file or directory")

    def to_internal(self) -> 'SpaceItem':
        return SpaceItem(
            path=Path(self.path),
            size=self.size,
            is_file=self.is_file
        )

# src/domain/space_item.py - Hot path processing
@dataclass(slots=True)
class SpaceItem:  # ✅ Fast internal representation
    path: Path
    size: int
    is_file: bool

    @property
    def size_human(self) -> str:
        # Fast computation without validation overhead
        pass
```

## Performance Impact

### Memory Usage

- **Pydantic everywhere**: ~3x memory overhead
- **Boundary pattern**: ~1x memory (dataclass) + minimal validation

### CPU Performance

- **Pydantic everywhere**: 10-50x slower in hot loops
- **Boundary pattern**: Fast processing + validation only at edges

### Code Clarity

- **Pydantic everywhere**: Validation noise in business logic
- **Boundary pattern**: Clear separation of concerns

## Implementation Strategy

### 1. Identify Boundaries

- CLI input parsing
- JSON configuration loading
- API request/response
- File I/O operations

### 2. Create Adapter Layer

```python
# src/adapters/
├── cli_adapter.py      # CLI input → Pydantic → Internal
├── config_adapter.py   # JSON config → Pydantic → Internal
├── file_adapter.py     # File I/O → Pydantic → Internal
└── response_adapter.py # Internal → Pydantic → CLI/API
```

### 3. Keep Domain Pure

```python
# src/domain/
├── space_item.py       # Fast dataclass objects
├── analysis.py         # Business logic
└── internal_models.py  # Internal data structures
```

## Migration Plan

1. **Phase 1**: Create adapter layer with Pydantic
2. **Phase 2**: Convert domain models to dataclass
3. **Phase 3**: Update business logic to use internal models
4. **Phase 4**: Remove Pydantic from hot paths
5. **Phase 5**: Measure performance improvements

## Key Takeaways

1. **Pydantic at boundaries** - Validate input/output
2. **Dataclass in hot paths** - Fast internal processing
3. **Adapter pattern** - Clean separation of concerns
4. **Performance matters** - 10-50x speed improvement
5. **Type safety** - Keep benefits without overhead

## Next Steps

1. Create adapter layer for our CLI
2. Convert SpaceItem to dataclass for hot paths
3. Keep Pydantic only for CLI input/output
4. Measure performance improvements
5. Update our Cursor rules to reflect this pattern
