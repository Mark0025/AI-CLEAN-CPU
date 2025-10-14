# Project Structure

Generated on: 1760417441.6936939

```
AI-CLEAN-CPU/
├── core/
│   ├── __pycache__/
│   │   ├── __init__.cpython-312.pyc (207.0 B)
│   │   ├── chat_interface.cpython-312.pyc (44.0 KB)
│   │   ├── commands.cpython-312.pyc (2.1 KB)
│   │   └── disk_analyzer.cpython-312.pyc (28.7 KB)
│   ├── __init__.py (52.0 B)
│   ├── ai_provider.py (1.8 KB)
│   ├── analyzer.py (2.4 KB)
│   ├── chat_interface.py (32.0 KB)
│   ├── commands.py (1.1 KB)
│   ├── constants.py (257.0 B)
│   ├── openrouter_client.py (4.2 KB)
│   └── runpod_client.py (11.4 KB)
├── logs/
│   ├── async_fix_20250113_223600.log (2.4 KB)
│   ├── cleanup_20251013_222103.log (6.8 KB)
│   ├── cleanup_20251013_223344.log (0.0 B)
│   ├── cleanup_20251013_223537.log (6.6 KB)
│   ├── cleanup_20251013_224320.log (0.0 B)
│   ├── cleanup_20251013_224639.log (0.0 B)
│   ├── cleanup_20251013_225133.log (14.1 KB)
│   ├── cleanup_20251013_230137.log (0.0 B)
│   ├── cleanup_20251013_230302.log (0.0 B)
│   ├── cleanup_20251013_230822.log (12.5 KB)
│   ├── cleanup_20251013_231626.log (0.0 B)
│   └── logs.txt (0.0 B)
├── scripts/
│   ├── generate_tree.py (3.9 KB)
│   └── treeperm.sh (1.7 KB)
├── src/
│   ├── core/
│   │   ├── ai/
│   │   │   └── __init__.py (0.0 B)
│   │   ├── analyzer/
│   │   │   ├── __init__.py (0.0 B)
│   │   │   ├── disk_analyzer.py (27.7 KB)
│   │   │   └── progress_analyzer.py (12.3 KB)
│   │   ├── interface/
│   │   │   ├── chat_interface/
│   │   │   ├── __init__.py (0.0 B)
│   │   │   └── cli.py (10.2 KB)
│   │   └── __init__.py (0.0 B)
│   ├── docs/
│   │   ├── architecture.md (2.6 KB)
│   │   └── index.md (2.6 KB)
│   ├── models/
│   │   ├── __init__.py (0.0 B)
│   │   └── data_models.py (3.4 KB)
│   ├── utils/
│   │   ├── async/
│   │   │   ├── __init__.py (0.0 B)
│   │   │   └── async_utils.py (5.3 KB)
│   │   ├── logging/
│   │   │   ├── __init__.py (0.0 B)
│   │   │   └── progress_logger.py (6.8 KB)
│   │   └── __init__.py (0.0 B)
│   ├── __init__.py (0.0 B)
│   └── strategies.py (767.0 B)
├── strategies/
│   ├── __init__.py (36.0 B)
│   ├── base.py (439.0 B)
│   ├── delete_strategy.py (1.6 KB)
│   └── move_strategy.py (767.0 B)
├── tests/
│   ├── testvenv/
│   │   ├── bin/
│   │   │   ├── python (broken link)
│   │   │   ├── python3 (broken link)
│   │   │   ├── python3.10 (broken link)
│   │   │   ├── Activate.ps1 (8.6 KB)
│   │   │   ├── activate (2.0 KB)
│   │   │   ├── activate.csh (948.0 B)
│   │   │   ├── activate.fish (2.2 KB)
│   │   │   ├── coverage (258.0 B)
│   │   │   ├── coverage-3.10 (258.0 B)
│   │   │   ├── coverage3 (258.0 B)
│   │   │   ├── distro (255.0 B)
│   │   │   ├── dotenv (255.0 B)
│   │   │   ├── httpx (247.0 B)
│   │   │   ├── openai (252.0 B)
│   │   │   ├── pip (264.0 B)
│   │   │   ├── pip3 (264.0 B)
│   │   │   ├── pip3.10 (264.0 B)
│   │   │   ├── py.test (264.0 B)
│   │   │   ├── pytest (264.0 B)
│   │   │   └── tqdm (250.0 B)
│   │   └── pyvenv.cfg (111.0 B)
│   ├── conftest.py (229.0 B)
│   ├── requirements.txt (142.0 B)
│   ├── test_ai_safety.py (2.1 KB)
│   ├── test_analyzer.py (3.3 KB)
│   ├── test_chat_interface.py (4.4 KB)
│   ├── test_readiness.py (1.5 KB)
│   ├── test_strategies.py (510.0 B)
│   └── tests.md (6.4 KB)
├── utils/
│   ├── __pycache__/
│   │   ├── __init__.cpython-312.pyc (193.0 B)
│   │   └── logging_utils.cpython-312.pyc (1.2 KB)
│   ├── __init__.py (37.0 B)
│   ├── ai_navigator.py (3.5 KB)
│   ├── ai_safety.py (2.5 KB)
│   ├── cache_manager.py (3.3 KB)
│   ├── enhanced_logging.py (4.8 KB)
│   ├── log_analyzer.py (4.1 KB)
│   ├── logging_utils.py (720.0 B)
│   └── progress.py (576.0 B)
├── .gitignore (739.0 B)
├── README.md (5.2 KB)
├── all_dirs.txt (17.0 B)
├── class.py (7.8 KB)
├── conftest.py (181.0 B)
├── debug_runpod.py (2.3 KB)
├── directory_structure (822.0 B)
├── disk_cleanup.py (9.0 KB)
├── explanation.MD (2.1 KB)
├── main.py (423.0 B)
├── openrouter_integration.log (3.3 KB)
├── pyproject.toml (1.9 KB)
├── pytest.ini (64.0 B)
├── requirements.txt (71.0 B)
├── run_tests.py (706.0 B)
├── setup.py (292.0 B)
├── test_ai_protection.py (6.8 KB)
├── test_app_functionality.py (5.1 KB)
├── test_disk_analyzer.py (5.9 KB)
├── test_openrouter.py (4.3 KB)
├── test_runpod.py (5.2 KB)
├── tree.md.10.13.25 (6.5 KB)
└── uv.lock (28.5 KB)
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
