# Technology Stack

**Project:** DoomRL Python 3 Port
**Researched:** 2026-02-08
**Confidence:** MEDIUM-LOW (based on training data only; web verification unavailable)

## Recommended Stack

### Core Rendering & Engine
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|-----------|
| **python-tcod** | 16.x+ | Terminal/tile rendering, FOV, pathfinding | Industry standard for Python roguelikes. Provides both console ASCII and SDL2-based tile rendering. Includes shadowcasting FOV, A* pathfinding, Bresenham, Dijkstra maps. C++ backend for performance. | HIGH (matches project context) |
| **Python** | 3.11+ | Runtime | Modern Python with performance improvements. 3.11 has 10-25% speed boost over 3.10. 3.12+ even faster but verify tcod compatibility. | MEDIUM |

### Data & Configuration
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|-----------|
| **PyYAML** | 6.x | YAML data loading | Standard YAML parser. Use `safe_load()` for security. Clean syntax for game data. | HIGH |
| **stdlib json** | built-in | JSON data loading | Built-in, no dependencies. Fast for simple data. Use YAML for human-edited content, JSON for generated/binary-ish data. | HIGH |
| **attrs** or **dataclasses** | 23.x / built-in | Data validation & typing | Type-safe data structures for game entities. `attrs` has better features (validators, converters), `dataclasses` is stdlib. Recommend attrs for complex validation. | MEDIUM |

### Audio
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|-----------|
| **pygame** | 2.5+ | Sound/music playback | Most mature Python game audio library. Handles OGG, MP3, WAV. Mixer API for multi-channel sound. SDL2-based. tcod uses SDL2 too, so compatible. | MEDIUM-HIGH |
| **pygame.mixer** | (part of pygame) | Audio mixing | Specifically use pygame.mixer module, not full pygame. Can init mixer standalone without pygame window. | MEDIUM |

### Packaging & Distribution
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|-----------|
| **zipfile** | built-in | ZIP archive handling | Stdlib. No need for encrypted WADs—standard ZIP with optional compression. Can add passwords if needed but not necessary for open-source. | HIGH |
| **PyInstaller** | 6.x | Executable bundling | Creates standalone executables for Windows/Linux/macOS. Bundles Python interpreter + dependencies. Most popular option for game distribution. | MEDIUM |

### Development Tools
| Technology | Version | Purpose | Why | Confidence |
|------------|---------|---------|-----|-----------|
| **mypy** | 1.x | Static type checking | Catches bugs early. Python 3.11+ has better typing support. Use strict mode. | MEDIUM |
| **black** | 24.x | Code formatting | Opinionated formatter. Zero config. Consistent style. | MEDIUM |
| **pytest** | 8.x | Testing framework | Standard testing tool. Use for unit tests on game logic, data loading, entity behavior. | MEDIUM |
| **ruff** | 0.x | Fast linting | Replaces flake8, pylint, isort. Written in Rust. Much faster. | LOW (newer tool) |

## Supporting Libraries

| Library | Version | Purpose | When to Use | Confidence |
|---------|---------|---------|-------------|-----------|
| **NumPy** | 1.26+ | Fast array operations | If doing heavy map calculations (Dijkstra maps, influence maps, large FOV). tcod uses NumPy arrays internally. Optional but recommended. | MEDIUM |
| **Pillow** | 10.x | Image manipulation | If generating tilesets dynamically or modifying sprites at runtime. Not needed if using static tiles. | MEDIUM |
| **typing-extensions** | 4.x | Backported type hints | For newer typing features on older Python. Use if targeting 3.10 but want 3.11+ features. | MEDIUM |

## Alternatives Considered

| Category | Recommended | Alternative | Why Not | Confidence |
|----------|-------------|-------------|---------|-----------|
| Rendering | **python-tcod** | **bearlibterminal** | BearLibTerminal is unmaintained (last update 2018). tcod is actively developed and has better Python 3.11+ support. | MEDIUM |
| Rendering | **python-tcod** | **pygcurse** | pygcurse is outdated. tcod has better tile support and performance. | MEDIUM |
| Rendering | **python-tcod** | **curses** (stdlib) | No tile support, terminal-only. Poor Windows support. tcod wraps curses and adds tiles. | HIGH |
| Audio | **pygame.mixer** | **pydub** | pydub is for audio processing/editing, not real-time playback. pygame.mixer is designed for games. | MEDIUM |
| Audio | **pygame.mixer** | **sounddevice** | Too low-level. Would need to implement mixing, formats yourself. pygame.mixer handles this. | MEDIUM |
| Data Format | **YAML + JSON** | **TOML** | TOML is good but less common in game dev. YAML more human-friendly for nested data. JSON faster for parsing. | LOW |
| Data Format | **YAML + JSON** | **XML** | Verbose. Harder to hand-edit. No benefits for game data. | MEDIUM |
| Packaging | **PyInstaller** | **cx_Freeze** | PyInstaller has better community support and more examples for games. | LOW |
| Packaging | **PyInstaller** | **py2exe** | Windows-only. PyInstaller is cross-platform. | MEDIUM |

## Anti-Recommendations

| Technology | Why Avoid |
|------------|-----------|
| **Pygame for rendering** | Full pygame is overkill. tcod provides roguelike-specific features (FOV, pathfinding, tiles) that pygame doesn't. Use pygame.mixer for audio only. |
| **Custom C extensions** | Premature optimization. tcod already has C++ backend. Adds build complexity. Python 3.11+ is fast enough for turn-based games. |
| **ROT.js port** | ROT.js is JavaScript. No mature Python port exists. tcod provides same features natively. |
| **Encrypted archives** | Original DoomRL used IDEA encryption for WADs. Not needed for open-source port. Standard ZIP is fine. Adds complexity and key management issues. |
| **Lua embedding** | Original used Lua 5.1 for content. Python is the content language now. Embedding Lua adds dependency and dual-language complexity. Use Python for mods. |

## Installation

```bash
# Core dependencies
pip install tcod>=16.0 numpy>=1.26 PyYAML>=6.0 pygame>=2.5

# Data validation (choose one)
pip install attrs>=23.0  # Recommended: richer features
# OR use stdlib dataclasses (no install needed)

# Development tools
pip install mypy>=1.0 black>=24.0 pytest>=8.0 ruff>=0.1

# Optional
pip install Pillow>=10.0  # If doing runtime image processing
```

## Project Structure Recommendation

```
doomrl-py3/
├── doomrl/              # Main package
│   ├── __init__.py
│   ├── engine/          # Rendering, input, audio
│   ├── game/            # Game logic, entities, levels
│   ├── data/            # Data loading, blueprints
│   └── ui/              # Menus, HUD, views
├── data/                # Game content (YAML/JSON)
│   ├── beings.yaml
│   ├── items/
│   ├── levels/
│   └── sounds/
├── assets/              # Binary assets
│   ├── tiles/
│   ├── music/
│   └── fonts/
├── mods/                # Mod system (Python modules)
│   └── example_mod/
├── tests/
├── pyproject.toml       # Modern Python packaging
└── README.md
```

## Version Pinning Strategy

**Development:** Use `>=` with major version (e.g., `tcod>=16.0`) to get latest features and fixes.

**Release:** Pin exact versions in `requirements.txt` or `pyproject.toml` lock file for reproducible builds.

```toml
# pyproject.toml
[project]
dependencies = [
    "tcod>=16.0,<17.0",
    "numpy>=1.26,<2.0",
    "PyYAML>=6.0,<7.0",
    "pygame>=2.5,<3.0",
]

[project.optional-dependencies]
dev = [
    "mypy>=1.0",
    "black>=24.0",
    "pytest>=8.0",
    "ruff>=0.1",
]
```

## Python Version Target

**Minimum:** Python 3.10 (for modern type hints, structural pattern matching)
**Recommended:** Python 3.11+ (significant performance improvements)
**Maximum tested:** Python 3.12 (verify tcod compatibility)

Rationale: 3.10 is still widely used (Ubuntu 22.04 LTS default). 3.11 has 25% speedup. Avoid 3.13+ until ecosystem catches up.

## Platform Considerations

### Windows
- tcod provides Windows binaries on PyPI
- pygame has Windows wheels
- PyInstaller works well on Windows
- Test on Windows 10+ (Windows 7 may have SDL2 issues)

### Linux
- tcod requires SDL2 dev packages: `sudo apt install libsdl2-dev`
- pygame requires SDL2: `sudo apt install libsdl2-mixer-2.0-0`
- PyInstaller creates Linux binaries
- Test on Ubuntu 22.04 LTS, Debian 12, Fedora 38+

### macOS
- tcod has macOS wheels
- pygame has macOS wheels
- PyInstaller supports macOS app bundles
- Test on macOS 12+ (Monterey and later)

## Performance Considerations

| Concern | Solution | Notes |
|---------|----------|-------|
| Map updates | Use NumPy arrays, tcod's optimized C++ backend | tcod Console objects are fast |
| FOV calculation | tcod.map.compute_fov is C++, very fast | Shadowcasting algorithm, ~1ms for 80x50 map |
| Pathfinding | tcod pathfinders are C++ | A* typically <10ms for typical roguelike paths |
| Python overhead | Use 3.11+, avoid tight loops in Python | Let tcod handle low-level operations |
| Save/load | Use JSON for binary speed, YAML for human-editable | JSON 10x faster to parse, YAML easier to debug |

## Mod System Architecture

**Recommendation:** Python plugin system, not embedded scripting language.

```python
# mods/example_mod/__init__.py
from doomrl.data import register_being, register_item

def init_mod():
    register_being({
        "id": "example_monster",
        "name": "Example Monster",
        # ... data ...
    })

# Main game discovers and loads mods
import importlib
for mod_dir in Path("mods").iterdir():
    if mod_dir.is_dir() and (mod_dir / "__init__.py").exists():
        mod = importlib.import_module(f"mods.{mod_dir.name}")
        mod.init_mod()
```

Benefits:
- Native Python, no FFI overhead
- Full access to game APIs
- Can use Python ecosystem (import numpy, etc.)
- Type checking works for mods
- Easier debugging than embedded scripting

## Confidence Assessment

| Component | Confidence | Reason |
|-----------|------------|--------|
| tcod | HIGH | Explicitly mentioned in project context. Industry standard. |
| Python 3.11+ | MEDIUM | Training data shows it's standard, but unable to verify current best practices without web access. |
| PyYAML/JSON | HIGH | Standard libraries, well-established. |
| pygame.mixer | MEDIUM | Common choice but unable to verify if newer alternatives exist in 2026. |
| PyInstaller | MEDIUM-LOW | Was standard in training data but unable to verify current status. |
| Development tools | MEDIUM-LOW | Based on 2024 knowledge. Ruff is newer and may have evolved. |

## Research Limitations

**WARNING:** This research was conducted WITHOUT access to:
- Context7 library documentation
- Official documentation websites
- Web search for 2025/2026 best practices
- PyPI current versions
- Recent release announcements

**All recommendations are based on training data (cutoff January 2025) and should be VERIFIED before implementation.**

## Verification Checklist Before Implementation

- [ ] Check python-tcod latest version and Python 3.12+ compatibility
- [ ] Verify pygame 2.x is still recommended for audio (check for alternatives)
- [ ] Confirm PyYAML has no security advisories
- [ ] Check if PyInstaller is still the best packaging option
- [ ] Verify Python 3.11 vs 3.12 performance and ecosystem support
- [ ] Look for newer roguelike libraries that emerged in 2025-2026
- [ ] Check if ruff or other new tools are now standard
- [ ] Verify NumPy 2.0 compatibility with tcod if released

## Sources

All information based on training data (cutoff January 2025). **NO external sources were accessible during research.**

- Training data: Python roguelike development patterns
- Training data: tcod library capabilities (pre-2025)
- Training data: Python packaging ecosystem (pre-2025)
- Project context: Requirement for tcod, YAML/JSON, mod system
