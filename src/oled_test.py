"""
Simple OLED Test - Hello World (0.91" SSD1306 128x32)

Wiring:
- OLED VCC → Pico 3V3(OUT)
- OLED GND → Pico GND  
- OLED SDA → Pico GP4 (Pin 6)
- OLED SCL → Pico GP5 (Pin 7)

Required: ssd1306.py library
"""

from machine import Pin, I2C
import ssd1306

# Setup I2C and display (128x32 for 0.91" OLED)
i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400000)
display = ssd1306.SSD1306_I2C(128, 32, i2c)

# Clear screen
display.fill(0)

# Display "Hello World!" - one simple text call
display.text("Philipp ist doof", 0, 12, 1)

# Show on display
display.show()

print("Hello World displayed on OLED!")