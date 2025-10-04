# OLED Display Setup Guide for Raspberry Pi Pico

## Overview
This guide provides complete instructions for setting up and testing an SSD1306 OLED display with your Raspberry Pi Pico using MicroPython.

## Hardware Requirements

### OLED Display
- **Recommended**: SSD1306 128x64 I2C OLED Display
- **Alternative**: SSD1306 128x32 I2C OLED Display
- **Interface**: I2C (4 pins: VCC, GND, SDA, SCL)

### Wiring Instructions

#### Raspberry Pi Pico to SSD1306 OLED Display

| OLED Pin | Pico Pin | Pico GPIO | Description |
|----------|----------|-----------|-------------|
| VCC      | 3V3(OUT) | -         | 3.3V Power Supply |
| GND      | GND      | -         | Ground |
| SDA      | Pin 6    | GP4       | I2C Data Line |
| SCL      | Pin 7    | GP5       | I2C Clock Line |

#### Detailed Pin Locations
```
Raspberry Pi Pico Pinout (relevant pins):
┌─────────────────────────────────┐
│  1  2  3  4  5  6  7  8  9 10   │
│ ●  ●  ●  ●  ●  ●  ●  ●  ●  ●    │
│                                 │
│ Pin 6 (GP4) → SDA               │
│ Pin 7 (GP5) → SCL               │
│ 3V3(OUT)    → VCC               │
│ GND         → GND               │
└─────────────────────────────────┘
```

## Software Requirements

### Required MicroPython Libraries
1. **ssd1306.py** - OLED driver library
2. **Built-in libraries**: `machine`, `time`

### Installing the SSD1306 Library

#### Method 1: Manual Installation
1. Download `ssd1306.py` from the MicroPython library repository
2. Upload it to your Pico's root directory using Thonny or similar IDE

#### Method 2: Using mpremote (if available)
```bash
mpremote mip install ssd1306
```

## Test Script Features

The `src/oled_test.py` script will include:

### Basic Functionality
- **I2C initialization** with proper pin configuration
- **Display initialization** with error handling
- **Hello World display** with clear text
- **Screen clearing** functionality
- **Text positioning** examples

### Test Sequence
1. Initialize I2C communication
2. Initialize OLED display
3. Clear the screen
4. Display "Hello World!" message
5. Show additional text at different positions
6. Demonstrate screen refresh capabilities

### Error Handling
- I2C communication errors
- Display initialization failures
- Clear error messages for troubleshooting

## Pin Configuration Details

### I2C Configuration
- **SDA Pin**: GP4 (Pin 6)
- **SCL Pin**: GP5 (Pin 7)
- **Frequency**: 400kHz (standard I2C speed)
- **Pull-up resistors**: Usually built into OLED module

### Alternative Pin Options
If GP4/GP5 are already used in your project, you can use:
- **Alternative 1**: GP0 (Pin 1) for SDA, GP1 (Pin 2) for SCL
- **Alternative 2**: GP2 (Pin 4) for SDA, GP3 (Pin 5) for SCL
- **Alternative 3**: GP6 (Pin 9) for SDA, GP7 (Pin 10) for SCL

## Integration with Existing Project

### Current Pin Usage (from your Simon Says game)
- **Pin 14 (GP14)**: NeoPixel LED
- **Pin 15 (GP15)**: Button/Sensor

### Available Pins for OLED
The recommended GP4/GP5 pins are free and won't conflict with your existing Simon Says game setup.

## Troubleshooting

### Common Issues
1. **"OSError: [Errno 19] ENODEV"**
   - Check wiring connections
   - Verify I2C address (usually 0x3C or 0x3D)
   - Ensure proper power supply (3.3V)

2. **Import Error for ssd1306**
   - Verify ssd1306.py is uploaded to Pico
   - Check file name spelling

3. **Display Not Showing Text**
   - Call `display.show()` after writing text
   - Check display contrast settings

### Testing I2C Connection
```python
from machine import I2C, Pin
i2c = I2C(0, sda=Pin(4), scl=Pin(5))
print(i2c.scan())  # Should show [60] for 0x3C address
```

## Next Steps

After reviewing this plan, I'll switch to Code mode to:
1. Create the actual `src/oled_test.py` script
2. Implement all the features outlined above
3. Include comprehensive comments and error handling
4. Test the code structure for common issues

## Display Specifications

### SSD1306 128x64 Display
- **Resolution**: 128 pixels wide × 64 pixels tall
- **Colors**: Monochrome (white pixels on black background)
- **Interface**: I2C
- **Voltage**: 3.3V - 5V compatible
- **Current**: ~20mA typical

### Text Display Capabilities
- **Character size**: 8×8 pixels (default font)
- **Text lines**: 8 lines of text (64 ÷ 8)
- **Characters per line**: 16 characters (128 ÷ 8)