# Simon Says Gameboy - Implementation Specification

## File Structure and Code Organization

### Main Files to Create

1. **`src/simon_says_gameboy.py`** - Main game file
2. **`src/oled_display.py`** - OLED display management
3. **`src/led_modules.py`** - LED-sensor module management
4. **`src/pattern_generator.py`** - Pattern generation logic
5. **`src/input_handler.py`** - Input processing and debouncing
6. **`src/game_config.py`** - Configuration constants

## Detailed Implementation Specifications

### 1. Game Configuration (`src/game_config.py`)

```python
# Hardware Configuration
GAME_CONFIG = {
    "modules": [
        {"led_pin": 14, "sensor_pin": 15},  # Module 1
        {"led_pin": 16, "sensor_pin": 17},  # Module 2
        {"led_pin": 18, "sensor_pin": 19},  # Module 3
        # {"led_pin": 20, "sensor_pin": 21},  # Module 4 (optional)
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
        "debounce_delay": 50,       # ms
    },
    "colors": {
        "pattern": (255, 255, 255),     # White for patterns
        "success": (0, 255, 0),         # Green for success
        "error": (255, 0, 0),           # Red for errors
        "waiting": (0, 0, 255),         # Blue for input prompt
        "off": (0, 0, 0)                # LED off
    },
    "game": {
        "starting_length": 1,
        "max_length": 20
    }
}

# Game States
STATE_WAITING = 0
STATE_SHOWING = 1
STATE_LISTENING = 2
STATE_SUCCESS = 3
STATE_GAME_OVER = 4
STATE_ROUND_COMPLETE = 5
```

### 2. OLED Display Manager (`src/oled_display.py`)

```python
from machine import Pin, I2C
import ssd1306

class OLEDDisplay:
    def __init__(self, sda_pin=4, scl_pin=5, width=128, height=32):
        """Initialize OLED display with I2C communication"""
        # Initialize I2C
        # Initialize SSD1306 display
        # Clear display
        
    def clear(self):
        """Clear the display"""
        
    def show_welcome(self):
        """Display welcome screen"""
        # Line 0: "SIMON SAYS"
        # Line 1: "GAMEBOY"
        # Line 2: "Press any button"
        # Line 3: "to start!"
        
    def show_game_state(self, state_text, round_num=0, score=0):
        """Display current game state with round and score"""
        # Line 0: "Round: X  Score: Y"
        # Line 1: state_text (e.g., "Watch!", "Your Turn!")
        
    def show_input_progress(self, current, total, module_hint=None):
        """Show input progress and optional module hint"""
        # Line 0: "Input: X of Y"
        # Line 1: "Press Module Z" (if hint provided)
        
    def show_game_over(self, final_score, high_score=0):
        """Display game over screen with scores"""
        # Line 0: "GAME OVER"
        # Line 1: "Score: X"
        # Line 2: "Best: Y"
        # Line 3: "Press to restart"
        
    def show_error(self, error_msg):
        """Display error message"""
        
    def update(self):
        """Refresh the display"""
```

### 3. LED Module Manager (`src/led_modules.py`)

```python
from machine import Pin
import neopixel
import time

class LEDModuleManager:
    def __init__(self, module_config):
        """Initialize LED modules and sensors from configuration"""
        # Create NeoPixel objects for each LED
        # Initialize sensor pins
        # Store module configuration
        
    def validate_config(self):
        """Validate module configuration for unique pins"""
        
    def flash_module(self, module_index, color, duration):
        """Flash specific module with given color and duration"""
        
    def set_module_color(self, module_index, color):
        """Set module to specific color (persistent)"""
        
    def set_all_modules(self, color):
        """Set all modules to same color"""
        
    def flash_sequence(self, sequence, flash_duration, pause_duration):
        """Display pattern sequence across modules"""
        # For each module index in sequence:
        #   Flash module with pattern color
        #   Wait for pause duration
        
    def turn_off_all(self):
        """Turn off all LED modules"""
        
    def get_module_count(self):
        """Return number of configured modules"""
        
    def is_valid_module(self, module_index):
        """Check if module index is valid"""
```

### 4. Input Handler (`src/input_handler.py`)

```python
from machine import Pin
import time

class InputHandler:
    def __init__(self, module_config, debounce_delay=50):
        """Initialize input handler with sensor configuration"""
        # Initialize sensor pins from module config
        # Set up debouncing variables
        
    def get_pressed_module(self):
        """Return index of currently pressed module, or None"""
        # Check all sensors with debouncing
        # Return first detected press
        
    def wait_for_input(self, timeout_ms=10000):
        """Wait for any module press with timeout"""
        # Return (module_index, success) tuple
        # success=False if timeout occurred
        
    def clear_all_inputs(self):
        """Clear any pending input states"""
        
    def is_any_pressed(self):
        """Check if any sensor is currently pressed"""
```

### 5. Pattern Generator (`src/pattern_generator.py`)

```python
import random

class PatternGenerator:
    def __init__(self, num_modules):
        """Initialize pattern generator for given number of modules"""
        
    def generate_random_pattern(self, length):
        """Generate random pattern sequence of given length"""
        # Return list of module indices
        # Ensure good distribution across modules
        
    def add_to_sequence(self, current_sequence):
        """Add one random module to existing sequence"""
        # Avoid immediate repeats for better gameplay
        
    def validate_pattern(self, pattern):
        """Validate that pattern uses valid module indices"""
        
    def get_pattern_difficulty(self, pattern):
        """Calculate pattern difficulty based on length and complexity"""
```

### 6. Main Game Controller (`src/simon_says_gameboy.py`)

```python
from machine import Pin
import time
import random
from game_config import GAME_CONFIG, STATE_WAITING, STATE_SHOWING, STATE_LISTENING, STATE_SUCCESS, STATE_GAME_OVER, STATE_ROUND_COMPLETE
from oled_display import OLEDDisplay
from led_modules import LEDModuleManager
from input_handler import InputHandler
from pattern_generator import PatternGenerator

class SimonSaysGameboy:
    def __init__(self, config=GAME_CONFIG):
        """Initialize the complete game system"""
        # Initialize all components
        # Validate configuration
        # Set initial game state
        
    def start_new_game(self):
        """Initialize a new game session"""
        
    def show_pattern_sequence(self):
        """Display the current pattern sequence to player"""
        
    def collect_player_input(self):
        """Collect complete sequence input from player"""
        
    def validate_input(self, player_sequence):
        """Check if player input matches pattern sequence"""
        
    def handle_success(self):
        """Handle successful pattern completion"""
        
    def handle_game_over(self):
        """Handle game over state"""
        
    def run_game_loop(self):
        """Main game loop"""
        # State machine implementation
        # Handle all game states
        # Update display accordingly
        
    def cleanup(self):
        """Clean up resources"""

# Main execution
if __name__ == "__main__":
    try:
        game = SimonSaysGameboy()
        game.run_game_loop()
    except KeyboardInterrupt:
        print("Game interrupted by user")
    except Exception as e:
        print(f"Game error: {e}")
    finally:
        # Cleanup code
        pass
```

## Implementation Guidelines

### Error Handling Strategy

1. **Hardware Initialization Errors**
   - OLED I2C communication failures
   - Invalid pin configurations
   - NeoPixel initialization issues

2. **Runtime Errors**
   - Sensor debouncing issues
   - Memory constraints for long sequences
   - Display update failures

3. **User Input Validation**
   - Invalid module presses
   - Timeout handling
   - Sequence validation

### Performance Considerations

1. **Memory Management**
   - Limit maximum sequence length
   - Efficient pattern storage
   - Display buffer management

2. **Timing Optimization**
   - Non-blocking input detection
   - Smooth LED animations
   - Responsive display updates

3. **Power Efficiency**
   - Turn off LEDs when not needed
   - Optimize display refresh rate
   - Sleep modes during waiting states

### Testing Strategy

1. **Component Testing**
   - Individual module LED/sensor testing
   - OLED display functionality
   - Pattern generation validation

2. **Integration Testing**
   - Complete game flow testing
   - Multi-module coordination
   - Display synchronization

3. **User Experience Testing**
   - Pattern visibility and timing
   - Input responsiveness
   - Display readability

## Migration from Original Code

### Reusable Elements from `src/main.py`

1. **LED Control Functions**
   - `set_led()` → adapt for multiple modules
   - `flash_led()` → extend for module-specific flashing
   - Color definitions → reuse existing color scheme

2. **Timing Functions**
   - `get_current_time_ms()` → reuse for timing operations
   - `time_diff_ms()` → reuse for timeout handling

3. **Game State Logic**
   - State machine structure → extend with OLED integration
   - Game flow logic → adapt for position-based patterns

4. **Input Handling Concepts**
   - Debouncing logic → adapt for multiple sensors
   - Button press detection → simplify to position-only

### Major Architectural Changes

1. **From Single to Multiple Modules**
   - Replace single NeoPixel with module array
   - Replace single sensor with sensor array
   - Add module index tracking

2. **From Timing to Position Patterns**
   - Remove SHORT/LONG press classification
   - Replace with module position sequences
   - Simplify input validation

3. **Add Display Integration**
   - Real-time game state display
   - Score and round tracking
   - Visual feedback enhancement

## Configuration Examples

### 2-Module Setup
```python
MODULES = [
    {"led_pin": 14, "sensor_pin": 15},  # Module 1
    {"led_pin": 16, "sensor_pin": 17},  # Module 2
]
```

### 4-Module Setup
```python
MODULES = [
    {"led_pin": 14, "sensor_pin": 15},  # Module 1
    {"led_pin": 16, "sensor_pin": 17},  # Module 2
    {"led_pin": 18, "sensor_pin": 19},  # Module 3
    {"led_pin": 20, "sensor_pin": 21},  # Module 4
]
```

## Next Steps

This specification provides the complete blueprint for implementing the enhanced Simon Says game. The next phase should involve:

1. **Switch to Code mode** to implement the actual Python files
2. **Create each component** following the specifications above
3. **Test individual components** before integration
4. **Integrate and test** the complete system
5. **Optimize and polish** based on testing results

The implementation should follow the modular design to ensure maintainability and extensibility for future enhancements.