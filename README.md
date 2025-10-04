# Simon Says Game - MicroPython

A classic Simon Says memory game implemented for MicroPython with NeoPixel LED and button input.

## Hardware Requirements

- **NeoPixel LED**: Connected to pin 14
- **Button/Sensor**: Connected to pin 15
- **MicroPython board**: (Raspberry Pi Pico, ESP32, etc.)

## Game Rules

1. **Start**: Press the button when you see the purple welcome flashes
2. **Watch**: The LED will show a sequence of SHORT (200ms) and LONG (800ms) white flashes
3. **Repeat**: Use the button to repeat the exact sequence:
   - **Short press** (50-500ms): Matches SHORT flash
   - **Long press** (600-1500ms): Matches LONG flash
4. **Progress**: Each round adds one more pattern to remember
5. **Game Over**: Make any mistake and see your final score
6. **Restart**: Press button after game over to play again

## Visual Feedback

- **Purple flashes**: Game ready/welcome
- **White flashes**: Pattern sequence display
- **Yellow steady**: Waiting for your input
- **Green flashes**: Correct sequence completed
- **Blue flash**: Round completed, new pattern added
- **Red flashes**: Wrong input - game over
- **Yellow score flashes**: Final score display

## Game Features

- **Progressive difficulty**: Starts with 1 pattern, grows indefinitely
- **Input validation**: Precise timing detection for short/long presses
- **Timeout protection**: 3-second limit per input sequence
- **Score tracking**: Shows final sequence length achieved
- **Visual feedback**: Clear LED indicators for all game states
- **Instant restart**: Press button after game over to play again

## Files

- `src/main.py`: Simon Says game implementation
- `src/main_led_controller.py`: Original LED controller (backup)
- `simon_says_design.md`: Detailed game design documentation

## Configuration

Key timing parameters can be adjusted in the configuration section:

```python
# Pattern timing
SHORT_FLASH_DURATION = 200     # ms
LONG_FLASH_DURATION = 800      # ms

# Input detection
SHORT_PRESS_MIN = 50           # ms
SHORT_PRESS_MAX = 500          # ms
LONG_PRESS_MIN = 600           # ms
LONG_PRESS_MAX = 1500          # ms

# Game settings
INPUT_TIMEOUT = 3000           # ms
MAX_SEQUENCE_LENGTH = 20       # patterns
```

## How to Play

1. Upload `src/main.py` to your MicroPython device
2. Connect NeoPixel to pin 14 and button to pin 15
3. Run the program
4. Watch for purple welcome flashes
5. Press button to start
6. Memorize the white flash sequence
7. Repeat with precise button timing
8. See how long a sequence you can remember!

Enjoy the challenge! 🎮