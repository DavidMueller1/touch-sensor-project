from machine import Pin
import time
import neopixel

# CONFIG
LED_COLOR = (255, 0, 10)
LED_PIN = 14
SENSOR_PIN = 15
LONG_PRESS_THRESHOLD = 1500  # milliseconds
RAINBOW_FADE_SPEED = 80      # milliseconds between fade steps
FADE_STEPS = 20               # number of steps to fade between colors

# Rainbow color sequence (R, G, B)
RAINBOW_COLORS = [
    (255, 0, 0),    # Red
    (255, 127, 0),  # Orange
    (255, 255, 0),  # Yellow
    (0, 255, 0),    # Green
    (0, 0, 255),    # Blue
    (127, 0, 255),  # Purple
]

# Operating modes
MODE_NORMAL = 0
MODE_RAINBOW = 1


internalLed = Pin("LED", Pin.OUT)
sensor = Pin(SENSOR_PIN,Pin.IN)
np = neopixel.NeoPixel(Pin(LED_PIN), 1)
npLed = np[0]

# State variables
ledOn = False
updated = False
current_mode = MODE_NORMAL
press_start_time = 0
rainbow_color_index = 0
rainbow_fade_step = 0
last_rainbow_update = 0
long_press_triggered = False


def setLED(on, color=None):
    """Set LED state with optional custom color"""
    if on:
        if color is not None:
            np[0] = color
        else:
            np[0] = LED_COLOR
        internalLed.on()
    else:
        np[0] = (0, 0, 0)
        internalLed.off()
    np.write()

def interpolate_color(color1, color2, step, total_steps):
    """Interpolate between two RGB colors"""
    r1, g1, b1 = color1
    r2, g2, b2 = color2
    
    # Calculate interpolation factor (0.0 to 1.0)
    factor = step / total_steps
    
    # Interpolate each color component
    r = int(r1 + (r2 - r1) * factor)
    g = int(g1 + (g2 - g1) * factor)
    b = int(b1 + (b2 - b1) * factor)
    
    return (r, g, b)

def update_rainbow():
    """Update rainbow color cycling with smooth fading"""
    global rainbow_color_index, rainbow_fade_step, last_rainbow_update
    
    current_time = time.time_ns() // 1000000  # Convert nanoseconds to milliseconds
    if current_time - last_rainbow_update >= RAINBOW_FADE_SPEED:
        # Get current and next colors
        current_color = RAINBOW_COLORS[rainbow_color_index]
        next_color = RAINBOW_COLORS[(rainbow_color_index + 1) % len(RAINBOW_COLORS)]
        
        # Interpolate between colors
        faded_color = interpolate_color(current_color, next_color, rainbow_fade_step, FADE_STEPS)
        setLED(True, faded_color)
        
        # Advance fade step
        rainbow_fade_step += 1
        if rainbow_fade_step >= FADE_STEPS:
            rainbow_fade_step = 0
            rainbow_color_index = (rainbow_color_index + 1) % len(RAINBOW_COLORS)
        
        last_rainbow_update = current_time

def enter_rainbow_mode():
    """Enter rainbow mode"""
    global current_mode, rainbow_color_index, rainbow_fade_step, last_rainbow_update
    current_mode = MODE_RAINBOW
    rainbow_color_index = 0
    rainbow_fade_step = 0
    last_rainbow_update = time.time_ns() // 1000000  # Convert nanoseconds to milliseconds
    print("Rainbow mode activated!")

def exit_rainbow_mode():
    """Exit rainbow mode and return to normal toggle mode"""
    global current_mode
    current_mode = MODE_NORMAL
    # Restore previous LED state
    setLED(ledOn)
    print("Rainbow mode deactivated!")

setLED(False)
time.sleep(0.25)
setLED(True)
time.sleep(0.25)
setLED(False)
time.sleep(0.25)
setLED(True)
time.sleep(0.25)
setLED(False)

while True:
    current_time = time.time_ns() // 1000000  # Convert nanoseconds to milliseconds
    
    # Handle rainbow mode
    if current_mode == MODE_RAINBOW:
        update_rainbow()
        
        # Simple exit logic: any press exits rainbow mode
        if sensor.value() == 1 and not updated:
            updated = True
            exit_rainbow_mode()
        elif sensor.value() == 0 and updated:
            updated = False
    
    # Handle normal mode
    elif current_mode == MODE_NORMAL:
        if sensor.value() == 1 and not updated:
            # Sensor just pressed - start timing
            press_start_time = current_time
            updated = True
            long_press_triggered = False
            print("Sensor pressed - timing...")
            
        elif sensor.value() == 1 and updated and not long_press_triggered:
            # Sensor still pressed - check for long press (only if not already triggered)
            press_duration = current_time - press_start_time
            if press_duration >= LONG_PRESS_THRESHOLD:
                enter_rainbow_mode()
                long_press_triggered = True  # Prevent retriggering
                
        elif sensor.value() == 0 and updated:
            # Sensor released
            if not long_press_triggered:
                # It was a short press - toggle LED
                if ledOn:
                    print("Off")
                    ledOn = False
                    setLED(False)
                else:
                    print("On")
                    ledOn = True
                    setLED(True)
            # Reset state
            updated = False
            long_press_triggered = False
    
    # Small delay to prevent excessive CPU usage
    time.sleep(0.01)
