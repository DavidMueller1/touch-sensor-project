# Simon Says Gameboy - Usage Guide

## Overview

The Simon Says Gameboy is an enhanced version of the classic Simon Says game featuring:
- **OLED Display**: Real-time game state, score, and round information
- **Multiple LED-Sensor Modules**: 2-4 configurable LED-sensor pairs
- **Position-Based Gameplay**: Remember which modules to press in sequence
- **Progressive Difficulty**: Sequences get longer with each successful round

## Hardware Requirements

### Essential Components
- **Raspberry Pi Pico** with MicroPython installed
- **SSD1306 OLED Display** (128x32 pixels, I2C interface)
- **2-4 NeoPixel LED modules** (WS2812B or compatible)
- **2-4 Button/Touch sensors** (one per LED module)
- **Jumper wires** and **breadboard** for connections

### Required Library
- **`ssd1306.py`** - OLED display driver for MicroPython

## Wiring Diagram

### OLED Display (I2C)
```
OLED Pin  →  Pico Pin
VCC       →  3V3(OUT)
GND       →  GND
SDA       →  GP4 (Pin 6)
SCL       →  GP5 (Pin 7)
```

### LED-Sensor Modules (Default Configuration)
```
Module 1:  LED → GP14 (Pin 19), Sensor → GP15 (Pin 20)
Module 2:  LED → GP16 (Pin 21), Sensor → GP17 (Pin 22)
Module 3:  LED → GP18 (Pin 24), Sensor → GP19 (Pin 25)
Module 4:  LED → GP20 (Pin 26), Sensor → GP21 (Pin 27) [Optional]
```

### Complete Wiring Example (3 Modules)
```
┌─────────────────────────────────────┐
│           Raspberry Pi Pico         │
│                                     │
│  GP4 (SDA) ──────────── OLED SDA   │
│  GP5 (SCL) ──────────── OLED SCL   │
│  3V3       ──────────── OLED VCC   │
│  GND       ──────────── OLED GND   │
│                                     │
│  GP14 ─────────────── LED Module 1 │
│  GP15 ─────────────── Sensor 1     │
│  GP16 ─────────────── LED Module 2 │
│  GP17 ─────────────── Sensor 2     │
│  GP18 ─────────────── LED Module 3 │
│  GP19 ─────────────── Sensor 3     │
│                                     │
│  3V3  ─────────────── LED Power    │
│  GND  ─────────────── Common GND   │
└─────────────────────────────────────┘
```

## Installation

### 1. Install MicroPython on Pico
1. Download the latest MicroPython firmware for Pico
2. Hold BOOTSEL button while connecting Pico to computer
3. Copy the `.uf2` file to the RPI-RP2 drive

### 2. Install Required Library
Download `ssd1306.py` and upload it to your Pico:
```python
# Using Thonny IDE or similar:
# 1. Download ssd1306.py from micropython-lib
# 2. Save it to your Pico's root directory
```

### 3. Upload Game File
Upload `simon_says_gameboy.py` to your Pico's `/src/` directory or root directory.

## Configuration

### Hardware Configuration
Edit the `GAME_CONFIG` dictionary in the code to match your hardware setup:

```python
GAME_CONFIG = {
    "modules": [
        {"led_pin": 14, "sensor_pin": 15},  # Module 1
        {"led_pin": 16, "sensor_pin": 17},  # Module 2
        {"led_pin": 18, "sensor_pin": 19},  # Module 3
        # Add more modules as needed (up to 4 total)
    ],
    "oled": {
        "sda_pin": 4,    # I2C SDA pin
        "scl_pin": 5,    # I2C SCL pin
        "width": 128,    # Display width
        "height": 32     # Display height
    },
    # ... other settings
}
```

### Timing Configuration
Adjust game timing to your preference:

```python
"timing": {
    "flash_duration": 500,      # LED flash duration (ms)
    "pattern_pause": 300,       # Pause between pattern flashes (ms)
    "sequence_pause": 1000,     # Pause before input phase (ms)
    "input_timeout": 10000,     # Time limit for complete sequence (ms)
    "success_display": 1500,    # Success message duration (ms)
    "debounce_delay": 50,       # Button debounce delay (ms)
}
```

### Color Configuration
Customize LED colors:

```python
"colors": {
    "pattern": (255, 255, 255),     # White - pattern display
    "success": (0, 255, 0),         # Green - correct sequence
    "error": (255, 0, 0),           # Red - wrong input/game over
    "waiting": (0, 0, 255),         # Blue - input prompt
    "off": (0, 0, 0)                # LED off
}
```

## How to Play

### Game Start
1. Power on your Pico
2. The OLED will show "SIMON SAYS GAMEBOY"
3. Press any button to start a new game

### Gameplay
1. **Watch Phase**: LEDs will flash in a sequence - memorize the order
2. **Input Phase**: Press the buttons in the same order you saw
3. **Success**: All LEDs flash green, sequence gets longer
4. **Mistake**: LEDs flash red, game over with final score

### Display Information
The OLED shows:
- **Round number** and **current score**
- **Game state**: "Watch pattern!", "Your turn!", "Correct!", etc.
- **Input progress**: "Input: 2/5" during your turn
- **Final score** and **high score** on game over

### Scoring
- **+1 point** for each correct button press in a sequence
- **Round 1**: 1 button = 1 point
- **Round 2**: 2 buttons = 2 points
- **Round 3**: 3 buttons = 3 points
- And so on...

## Running the Game

### Method 1: Direct Execution
```python
# In Thonny or similar IDE:
# Open simon_says_gameboy.py and click Run
```

### Method 2: Auto-start on Boot
Rename the file to `main.py` to auto-start when Pico powers on:
```bash
# Rename simon_says_gameboy.py to main.py
# Upload to Pico root directory
```

### Method 3: Import and Run
```python
# In REPL or another script:
from simon_says_gameboy import main
main()
```

## Troubleshooting

### Common Issues

#### "Import ssd1306 could not be resolved"
- **Solution**: Download and install `ssd1306.py` library on your Pico
- **Check**: Verify the file is in the root directory or `/lib/` folder

#### "OLED initialization failed"
- **Check wiring**: Verify SDA/SCL connections
- **Check power**: Ensure OLED has 3.3V power
- **Test I2C**: Run I2C scan to detect device
```python
from machine import I2C, Pin
i2c = I2C(0, sda=Pin(4), scl=Pin(5))
print(i2c.scan())  # Should show [60] for 0x3C address
```

#### "LED module initialization failed"
- **Check pins**: Verify LED pin numbers in configuration
- **Check power**: Ensure NeoPixels have adequate power supply
- **Check connections**: Verify data line connections

#### "No button response"
- **Check sensor wiring**: Verify sensor pin connections
- **Check pull-up/pull-down**: Sensors may need external resistors
- **Test sensors**: Use simple input test to verify sensor functionality

#### Game freezes or crashes
- **Memory issue**: Reduce `max_length` in configuration
- **Timing issue**: Increase debounce delay
- **Hardware issue**: Check all connections

### Testing Individual Components

#### Test OLED Display
```python
from machine import Pin, I2C
import ssd1306

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400000)
display = ssd1306.SSD1306_I2C(128, 32, i2c)
display.text("Test", 0, 0, 1)
display.show()
```

#### Test LED Modules
```python
from machine import Pin
import neopixel

led = neopixel.NeoPixel(Pin(14), 1)
led[0] = (255, 0, 0)  # Red
led.write()
```

#### Test Sensors
```python
from machine import Pin

sensor = Pin(15, Pin.IN)
while True:
    print(sensor.value())
    time.sleep(0.1)
```

## Customization

### Adding More Modules
1. Add hardware (LED + sensor)
2. Update `GAME_CONFIG["modules"]` with new pin assignments
3. Ensure unique pin numbers for each module

### Changing Difficulty
```python
"game": {
    "starting_length": 2,    # Start with 2-button sequences
    "max_length": 15         # Maximum sequence length
}
```

### Custom Colors
```python
"colors": {
    "pattern": (128, 0, 128),   # Purple patterns
    "success": (0, 255, 255),   # Cyan success
    "error": (255, 128, 0),     # Orange errors
    "waiting": (255, 255, 0),   # Yellow waiting
}
```

## Performance Tips

### Memory Optimization
- Keep `max_length` reasonable (≤20)
- Use shorter variable names in modifications
- Avoid creating large temporary objects

### Power Optimization
- LEDs turn off automatically when not needed
- OLED updates only when necessary
- Use appropriate sleep delays

### Responsiveness
- Debounce delay affects button sensitivity
- Flash duration affects pattern visibility
- Input timeout affects game pace

## Advanced Features

### High Score Persistence
The current implementation stores high scores in memory (lost on restart). To add persistence:
1. Use Pico's flash memory
2. Store scores in a file
3. Load on startup

### Sound Effects
Add a buzzer for audio feedback:
1. Connect buzzer to available GPIO pin
2. Add sound functions to game events
3. Configure sound patterns for different states

### Wireless Features
With additional hardware (WiFi module):
1. Online leaderboards
2. Multiplayer competitions
3. Remote configuration

## Support

### Getting Help
1. Check wiring against diagrams
2. Verify library installation
3. Test components individually
4. Check configuration settings

### Common Modifications
- **2-Module Setup**: Remove modules 3+ from configuration
- **Different Pins**: Update pin numbers in `GAME_CONFIG`
- **Faster/Slower Game**: Adjust timing values
- **Different Colors**: Modify color values (RGB 0-255)

## License and Credits

Based on the original Simon Says implementation, enhanced with:
- Multi-module support
- OLED display integration
- Position-based gameplay
- Improved error handling
- Modular architecture

Enjoy your Simon Says Gameboy experience!