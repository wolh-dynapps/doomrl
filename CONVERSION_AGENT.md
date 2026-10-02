# Python 3 Conversion Agent

This document describes the Python 3 conversion of the DoomRL repository, detailing the approach taken to migrate from FreePascal to Python 3 while maintaining original game functionality.

## Overview

The DoomRL game has been converted from FreePascal to Python 3 using tcod for rendering and Pydantic for data validation. This maintains compatibility with the original game's mechanics, content, and user experience while taking advantage of modern Python features.

## Architecture

### Core Game Structure
- **Game Controller**: `src/engine/game.py` - Main game loop and state management
- **Entity System**: `src/entities/` - Player, beings, items
- **Game Systems**: `src/systems/` - Combat, AI, inventory, level management
- **User Interface**: `src/ui/` - Rendering, input handling, menus
- **Data Management**: `src/data/` - Content loading and registry

### Key Technical Decisions

1. **Rendering Engine**: Replaced Pascal graphics with tcod library for cross-platform compatibility
2. **Data Validation**: Used Pydantic models for robust data validation 
3. **Configuration**: YAML-based configuration files for keybindings and settings
4. **Event Handling**: tcod's event system for input processing

### File Structure

```
src/
├── engine/          # Main game controller and core systems
├── entities/        # Game entities (being, player, item)
├── systems/         # Game logic systems
├── ui/              # User interface components
├── data/            # Data loading and registry
└── config/          # Configuration files
```

## Conversion Approach

The conversion focused on preserving the original game mechanics while adapting to Python's object-oriented patterns:

1. **Class Mapping**: Pascal classes directly mapped to Python classes with similar names and methods
2. **State Management**: Maintained original state machine approach from TDRL class
3. **Hook System**: Preserved the original hook system for event-driven behavior
4. **Lua Integration**: Preserved content loading from Lua files through data files

## Key Differences from Original Pascal Version

- Memory management handled by Python garbage collector
- Rendering via tcod instead of FreePascal graphics routines
- Event handling via tcod's event system
- Data validation using Pydantic models instead of Pascal types
- File I/O and path handling adapted for cross-platform use

## Running the Game

```bash
# Install dependencies
pip install -e .

# Run the game
python -m src.engine.game
```

## Testing

Test framework uses pytest with comprehensive test coverage:
```bash
pytest tests/
```

## Future Improvements

1. Performance optimization with profiling
2. Enhanced documentation and help system  
3. Additional content loading capabilities
4. Cross-platform packaging for distribution