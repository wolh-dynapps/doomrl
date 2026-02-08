# Technology Stack

**Analysis Date:** 2026-02-08

## Languages

**Primary:**
- FreePascal (Object Pascal) - Core game engine and application logic
- Lua 5.1 - Game scripting, level generation, item/being definitions, rules

**Secondary:**
- Pascal - Legacy code components dating back to 2002

## Runtime

**Environment:**
- FreePascal Compiler (FPC) 3.2.2+ - Compiles Pascal source to machine code
- Lazarus IDE 64-bit - Development and build environment
- Lua 5.1.5 - Scripting runtime (specifically v5.1 required, v5.2+ incompatible)

**Package Manager:**
- FPC Package Manager (built-in to Lazarus)
- Lockfile: Not used (static dependency management via project files)

## Frameworks

**Core:**
- FPC Valkyrie 0.10.0 - Low-level game engine managing core game world functions
  - Location: Separate repository at same level as DRL source (`../fpcvalkyrie/`)
  - Provides: Entity system, rendering backend, file I/O, UI framework

**Graphics/Rendering:**
- OpenGL 3 (vgl3library) - 3D graphics rendering
- SDL3 - Graphics library for texture management and image loading
  - `SDL3.dll` (Windows)
  - `SDL3_image.dll` (Windows)

**Audio:**
- FMOD 6 (Windows default) - Professional audio engine
  - `fmod64.dll` (Windows)
- SDL Audio/SDL_mixer (Linux/macOS, fallback on Windows)
  - Configurable via `SoundEngine` setting in config.lua

**Build/Dev:**
- Lua 5.1 (makefile.lua) - Build system scripts
- Visual Studio Code - IDE option with OmniPascal extension
- Lazarus IDE - Primary IDE for compilation and debugging
- Make/build automation - Via Lua-based build scripts

## Key Dependencies

**Critical:**
- FPC Valkyrie - Foundational game engine library
  - Provides: vluastate, vlualibrary, vluasystem, vvision, vnode, vtextures
  - Required Version: 0.10.0 (must match DRL version)

- Lua 5.1 - Scripting engine for game rules and content
  - Binary: lua5.1.dll (Windows) / lua5.1 (system binary)
  - Must be version 5.1 specifically (sophisticated Lua tricks incompatible with newer versions)

**Graphics:**
- vgl3library (from Valkyrie) - OpenGL 3 rendering wrapper
- vbitmapfont - Font rendering for game text
- viotypes - Type definitions for graphics

**Audio:**
- FMOD Library - Professional audio playback

**Infrastructure:**
- SysUtils, Classes - FreePascal standard library
- vgenerics - Generics for collections
- vdf - Data file handling for WAD format
- vuid - Unique ID system for entities

## Configuration

**Environment:**
- Platform-specific: Windows (x86_64), Linux, macOS
- Graphics mode: Console (ASCII) or Tiles (graphical)
- Sound engine: FMOD (Windows), SDL (Linux), configurable via config.lua
- Command-line parameters: `-god` (debug), `-graphics`, `-console`, `-publish`

**Build:**
- `drl.lpi` - Lazarus project file (main game executable)
- `makewad.lpi` - WAD file creation tool project
- `drlwad.lpi` - WAD format handling project
- `makefile.lua` - Build orchestration script
- `config.lua` - Game configuration file (user-editable)
- Compiler options in drl.lpi:
  - MODE OBJFPC: Object-oriented Pascal mode
  - INTERFACES CORBA: COM/interface support
  - Optimizations vary by platform (Linux: stackframe/peephole/CSE, Windows: full)
  - Math library linked on non-Windows: `{$LINKLIB m}`

## Platform Requirements

**Development:**
- Lazarus 64-bit (includes FPC 3.2.2)
- Lua 5.1 (e.g., 5.1.5)
- Visual Studio Code (optional) with OmniPascal extension
- Native Debug extension (for VS Code)
- Perl (for utility scripts like danger_report.pl, item_report.pl)
- GDB debugger (integrated via Native Debug)

**Production:**
- Windows: lua5.1.dll, SDL3.dll, SDL3_image.dll, fmod64.dll
- Linux: System Lua 5.1, SDL3 libraries, optional FMOD
- macOS: SDL.framework, SDL_image.framework, SDL_mixer.framework
- DPI awareness built-in (prevents resolution issues on modern displays)

**Optional:**
- Steam API (for Jupiter Hell Classic distribution): steam_api64.dll
- Build system: Perl scripts for asset generation

---

*Stack analysis: 2026-02-08*
