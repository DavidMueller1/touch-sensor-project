# Simon Says Gameboy - Enhanced Multi-Module Game Plan

## Project Overview

This document outlines the architecture and implementation plan for an enhanced Simon Says game that integrates:
- **OLED Display**: Real-time game state, score, and round information
- **Multiple LED-Sensor Modules**: 2-4 configurable LED-sensor pairs
- **Position-Based Patterns**: Simplified gameplay focusing on module positions rather than timing

## Architecture Design

### System Components

```mermaid
graph TB
    A[Main Game Controller] --> B[OLED Display Manager]
    A --> C[LED Module Manager]
    A --> D[Input Handler]
    A --> E[Pattern Generator]
    A --> F[Game State Machine]
    
    C --> G[Module 1<br/>LED + Sensor]
    C --> H[Module 2<br/>LED + Sensor]
    C --> I[Module 3<br/>LED + Sensor]
    C --> J[Module 4<br/>LED + Sensor]
    
    B --> K[SSD1306 OLED<br/>128x32]
    
    F --> L[WAITING]
    F --> M[SHOWING]
    F --> N[LISTENING]
    F --> O[SUCCESS]
    F --> P[GAME_OVER]
```

### Hardware Configuration

#### Pin Assignments
```python
# OLED Display (I2C)
OLED_SDA_PIN = 4    # GP4
OLED_SCL_PIN = 5    # GP5

# LED-Sensor Modules (configurable array)
MODULES = [
    {"led_pin": 14, "sensor_pin": 15},  # Module 1
    {"led_pin": 16, "sensor_pin": 17},  # Module 2
    {"led_pin": 18, "sensor_pin": 19},  # Module 3
    {"led_pin": 20, "sensor_pin": 21},  # Module 4 (optional)
]
```

## Game Mechanics Changes

### Simplified Pattern System
- **Remove timing-based patterns** (SHORT/LONG press detection)
- **Focus on position-based patterns** (which module to press)
- **Single press type**: Standard button press with debouncing
- **Pattern sequence**: Array of module indices [0, 1, 2, 0, 1, ...]

### Game Flow
1. **Welcome Screen**: OLED shows "Simon Says" + "Press any button"
2. **Round Start**: OLED shows "Round X" + "Watch!"
3. **Pattern Display**: LEDs flash in sequence, OLED shows "Watch Pattern"
4. **Input Phase**: OLED shows "Your Turn!" + current progress
5. **Feedback**: OLED shows "Correct!" or "Wrong!" with score
6. **Game Over**: OLED shows final score and high score

## Implementation Plan

### Phase 1: Core Infrastructure
1. **OLED Display Manager Class**
   - Initialize SSD1306 display
   - Text rendering methods
   - Game state display templates
   - Error handling for I2C communication

2. **LED Module Manager Class**
   - Dynamic module initialization from config array
   - Individual module control (flash, color, off)
   - Simultaneous multi-module operations
   - NeoPixel management for each module

3. **Input Handler Class**
   - Multi-sensor monitoring
   - Debouncing for all sensors
   - Module identification from sensor input
   - Timeout handling

### Phase 2: Game Logic
4. **Pattern Generator**
   - Generate random module sequences
   - Validate patterns against available modules
   - Difficulty progression (sequence length)

5. **Game State Machine**
   - State transitions with OLED updates
   - Score tracking and display
   - Round progression
   - Game over conditions

### Phase 3: Integration & Polish
6. **Main Game Controller**
   - Coordinate all components
   - Main game loop
   - Error recovery
   - Configuration validation

## Detailed Component Specifications

### OLED Display Manager

```python
class OLEDDisplay:
    def __init__(self, sda_pin=4, scl_pin=5):
        # Initialize I2C and SSD1306
        
    def show_welcome(self):
        # "SIMON SAYS" title
        # "Press any button to start"
        
    def show_game_state(self, state, round_num=0, score=0):
        # Line 1: "Round: X  Score: Y"
        # Line 2: Current state message
        
    def show_pattern_progress(self, current, total):
        # "Pattern X of Y"
        # Progress bar visualization
        
    def show_input_progress(self, current, total):
        # "Input X of Y"
        # Show which module to press next
        
    def show_game_over(self, final_score, high_score=0):
        # "GAME OVER"
        # "Score: X  Best: Y"
```

### LED Module Manager

```python
class LEDModuleManager:
    def __init__(self, module_config):
        # Initialize NeoPixels and sensors for each module
        
    def flash_module(self, module_index, color, duration):
        # Flash specific module with color
        
    def flash_sequence(self, sequence, timing):
        # Display pattern sequence across modules
        
    def set_all_modules(self, color):
        # Set all modules to same color
        
    def get_active_sensors(self):
        # Return list of currently pressed sensors
        
    def validate_config(self):
        # Ensure all pins are valid and unique
```

### Pattern System

```python
class PatternGenerator:
    def __init__(self, num_modules):
        self.num_modules = num_modules
        
    def generate_pattern(self, length):
        # Return array of module indices
        # e.g., [0, 2, 1, 0] for 4-step pattern
        
    def add_to_sequence(self, current_sequence):
        # Add one random module to existing sequence
        
    def validate_pattern(self, pattern):
        # Ensure all indices are within module range
```

### Game Configuration

```python
# Game Settings
GAME_CONFIG = {
    "modules": [
        {"led_pin": 14, "sensor_pin": 15},
        {"led_pin": 16, "sensor_pin": 17},
        {"led_pin": 18, "sensor_pin": 19},
        # Add more modules as needed
    ],
    "oled": {
        "sda_pin": 4,
        "scl_pin": 5,
        "width": 128,
        "height": 32
    },
    "timing": {
        "flash_duration": 500,      # ms
        "pattern_pause": 300,       # ms between flashes
        "sequence_pause": 1000,     # ms before input phase
        "input_timeout": 10000,     # ms for complete sequence
        "success_display": 1500,    # ms to show success
    },
    "colors": {
        "pattern": (255, 255, 255),     # White for patterns
        "success": (0, 255, 0),         # Green for success
        "error": (255, 0, 0),           # Red for errors
        "waiting": (0, 0, 255),         # Blue for input prompt
        "off": (0, 0, 0)                # LED off
    }
}
```

## OLED Display Layout

### 128x32 Display Layout (4 lines of 16 characters each)
```
┌────────────────┐
│Simon Says Game │  Line 0: Title/State
│Round: 3  Sc: 12│  Line 1: Round and Score
│   Watch!       │  Line 2: Current Action
│                │  Line 3: Additional Info
└────────────────┘
```

### Display States
- **Welcome**: Title + "Press to start"
- **Round Start**: "Round X" + "Get Ready!"
- **Showing**: "Round X Sc: Y" + "Watch Pattern"
- **Input**: "Round X Sc: Y" + "Your Turn! X/Y"
- **Success**: "Round X Sc: Y" + "Correct!"
- **Game Over**: "GAME OVER" + "Score: X Best: Y"

## Error Handling & Validation

### Hardware Validation
- Check I2C communication with OLED
- Validate all LED/sensor pins are unique
- Test NeoPixel initialization for each module
- Verify sensor responsiveness

### Runtime Error Handling
- I2C communication failures
- Sensor debouncing issues
- Memory constraints for long sequences
- Invalid module configurations

### User Feedback
- Clear error messages on OLED
- LED feedback for hardware issues
- Graceful degradation (fewer modules if some fail)

## Testing Strategy

### Unit Testing
1. **OLED Display**: Text rendering, state transitions
2. **LED Modules**: Individual control, sequence display
3. **Input Handler**: Sensor detection, debouncing
4. **Pattern Generator**: Valid sequences, difficulty progression

### Integration Testing
1. **Hardware Integration**: All components working together
2. **Game Flow**: Complete game cycles
3. **Error Recovery**: Handling component failures
4. **Performance**: Response times, memory usage

### User Testing
1. **Gameplay**: Pattern difficulty, input responsiveness
2. **Display Clarity**: OLED readability, information layout
3. **Hardware Reliability**: Long-term operation, wear testing

## File Structure

```
src/
├── simon_says_gameboy.py      # Main game file
├── oled_display.py            # OLED display management
├── led_modules.py             # LED-sensor module management
├── pattern_generator.py       # Pattern generation logic
├── input_handler.py           # Input processing and debouncing
├── game_config.py             # Configuration constants
└── utils.py                   # Utility functions
```

## Migration from Original Game

### Reusable Components
- **LED Control Logic**: Adapt for multiple NeoPixels
- **Game State Machine**: Extend with OLED integration
- **Timing Constants**: Adjust for position-based gameplay
- **Color Definitions**: Maintain existing color scheme

### Major Changes
- **Remove timing-based input detection**
- **Add OLED display integration**
- **Implement multi-module support**
- **Simplify to position-based patterns**
- **Add configuration validation**

## Future Enhancements

### Immediate Improvements
- High score persistence using flash memory
- Configurable difficulty levels
- Sound effects via buzzer integration

### Advanced Features
- Wireless multiplayer support
- Custom pattern creation mode
- Tournament mode with multiple players
- Integration with mobile app for statistics

## Implementation Priority

1. **High Priority**: OLED integration, multi-module support
2. **Medium Priority**: Error handling, configuration validation
3. **Low Priority**: Advanced features, optimizations

This plan provides a comprehensive roadmap for creating an enhanced Simon Says game that maintains the core gameplay while adding significant improvements through the OLED display and multi-module support.