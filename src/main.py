from machine import Pin
import time
import neopixel
import random

# HARDWARE CONFIG
LED_PIN = 14
SENSOR_PIN = 15

# PATTERN TIMING CONFIG
SHORT_FLASH_DURATION = 200     # ms
LONG_FLASH_DURATION = 800      # ms
PATTERN_PAUSE = 200            # ms between flashes
SEQUENCE_PAUSE = 1000          # ms between showing and listening
INPUT_TIMEOUT = 8000           # ms to wait for input
INTER_PATTERN_DELAY = 300      # ms between patterns in sequence
LEVEL_PAUSE = 1500             # ms pause between levels
GAME_START_PAUSE = 2000        # ms pause after game start before first sequence
INPUT_PROMPT_PAUSE = 300       # ms pause before showing input prompt
INPUT_PROMPT_DURATION = 200    # ms duration for blue input prompt

# INPUT DETECTION THRESHOLDS
SHORT_PRESS_MIN = 25           # ms
SHORT_PRESS_MAX = 500          # ms
LONG_PRESS_MIN = 600           # ms
LONG_PRESS_MAX = 1500          # ms
DEBOUNCE_DELAY = 50            # ms

# GAME SETTINGS
STARTING_SEQUENCE_LENGTH = 1
MAX_SEQUENCE_LENGTH = 20       # Practical memory limit

# LED COLORS (R, G, B)
COLOR_WHITE = (255, 255, 255)      # Pattern display
COLOR_GREEN = (0, 255, 0)          # Correct sequence
COLOR_RED = (255, 0, 0)            # Wrong input/game over
COLOR_BLUE = (0, 0, 255)           # Round completion
COLOR_PURPLE = (128, 0, 128)       # Game ready/welcome
COLOR_YELLOW = (255, 255, 0)       # Waiting for input
COLOR_OFF = (0, 0, 0)              # LED off

# PATTERN TYPES
PATTERN_SHORT = 0
PATTERN_LONG = 1

# GAME STATES
STATE_WAITING = 0      # Waiting for player to start
STATE_SHOWING = 1      # Displaying pattern sequence
STATE_LISTENING = 2    # Waiting for player input
STATE_SUCCESS = 3      # Pattern completed correctly
STATE_GAME_OVER = 4    # Player made mistake
STATE_ROUND_COMPLETE = 5  # Round finished, adding new pattern

# Hardware initialization
internal_led = Pin("LED", Pin.OUT)
sensor = Pin(SENSOR_PIN, Pin.IN)
np = neopixel.NeoPixel(Pin(LED_PIN), 1)

# Game state variables
game_state = STATE_WAITING
pattern_sequence = []
player_input = []
current_pattern_index = 0
sequence_length = STARTING_SEQUENCE_LENGTH
button_pressed = False
button_press_start = 0
last_update_time = 0

def set_led(color):
    """Set LED to specified color"""
    np[0] = color
    np.write()
    if color != COLOR_OFF:
        internal_led.on()
    else:
        internal_led.off()

def flash_led(color, duration):
    """Flash LED with specified color and duration"""
    set_led(color)
    time.sleep_ms(duration)
    set_led(COLOR_OFF)

def get_current_time_ms():
    """Get current time in milliseconds"""
    return time.ticks_ms()

def time_diff_ms(start_time):
    """Calculate time difference in milliseconds"""
    return time.ticks_diff(get_current_time_ms(), start_time)

def generate_random_pattern():
    """Generate a random pattern (SHORT or LONG)"""
    return random.choice([PATTERN_SHORT, PATTERN_LONG])

def add_pattern_to_sequence():
    """Add a new random pattern to the sequence"""
    global pattern_sequence
    new_pattern = generate_random_pattern()
    pattern_sequence.append(new_pattern)
    print(f"Added pattern: {'SHORT' if new_pattern == PATTERN_SHORT else 'LONG'}")
    print(f"Sequence length: {len(pattern_sequence)}")

def show_pattern(pattern_type):
    """Display a single pattern"""
    if pattern_type == PATTERN_SHORT:
        flash_led(COLOR_WHITE, SHORT_FLASH_DURATION)
        print("Showing: SHORT")
    else:  # PATTERN_LONG
        flash_led(COLOR_WHITE, LONG_FLASH_DURATION)
        print("Showing: LONG")

def show_sequence():
    """Display the entire pattern sequence"""
    print(f"Showing sequence of {len(pattern_sequence)} patterns...")
    for i, pattern in enumerate(pattern_sequence):
        show_pattern(pattern)
        if i < len(pattern_sequence) - 1:  # Don't pause after last pattern
            time.sleep_ms(INTER_PATTERN_DELAY)
    print("Sequence complete - waiting for player input")

def classify_button_press(duration):
    """Classify button press duration into pattern type"""
    if SHORT_PRESS_MIN <= duration <= SHORT_PRESS_MAX:
        return PATTERN_SHORT
    elif LONG_PRESS_MIN <= duration <= LONG_PRESS_MAX:
        return PATTERN_LONG
    else:
        return None  # Invalid press duration

def get_button_press():
    """Get and classify a button press, returns pattern type or None"""
    global button_pressed, button_press_start
    
    current_time = get_current_time_ms()
    
    # Detect button press start
    if sensor.value() == 1 and not button_pressed:
        button_pressed = True
        button_press_start = current_time
        set_led(COLOR_YELLOW)  # Show yellow feedback when pressed
        return None
    
    # Detect button release and measure duration
    elif sensor.value() == 0 and button_pressed:
        button_pressed = False
        set_led(COLOR_OFF)  # Turn off yellow feedback when released
        press_duration = time_diff_ms(button_press_start)
        pattern = classify_button_press(press_duration)
        
        if pattern is not None:
            print(f"Button press: {press_duration}ms -> {'SHORT' if pattern == PATTERN_SHORT else 'LONG'}")
        else:
            print(f"Invalid button press: {press_duration}ms")
        
        return pattern
    
    return None

def validate_sequence():
    """Check if player input matches the pattern sequence"""
    if len(player_input) != len(pattern_sequence):
        return False
    
    for i in range(len(pattern_sequence)):
        if player_input[i] != pattern_sequence[i]:
            print(f"Mismatch at position {i}: expected {'SHORT' if pattern_sequence[i] == PATTERN_SHORT else 'LONG'}, got {'SHORT' if player_input[i] == PATTERN_SHORT else 'LONG'}")
            return False
    
    return True

def show_welcome():
    """Display welcome sequence"""
    print("=== SIMON SAYS GAME ===")
    print("Press button to start!")
    for _ in range(3):
        flash_led(COLOR_PURPLE, 300)
        time.sleep_ms(200)

def show_success():
    """Show success feedback"""
    print("Correct sequence!")
    for _ in range(3):
        flash_led(COLOR_GREEN, 150)
        time.sleep_ms(100)

def show_input_prompt():
    """Show blue light to indicate awaiting user input"""
    time.sleep_ms(INPUT_PROMPT_PAUSE)  # Pause before prompt
    print("Your turn!")
    flash_led(COLOR_BLUE, INPUT_PROMPT_DURATION)
    time.sleep_ms(INPUT_PROMPT_PAUSE)  # Pause after prompt

def show_round_complete():
    """Show round completion feedback"""
    print("Round complete!")
    time.sleep_ms(LEVEL_PAUSE)  # Pause between levels
    print("Get ready for next level...")

def show_error():
    """Show error feedback"""
    print("Wrong sequence - Game Over!")
    for _ in range(5):
        flash_led(COLOR_RED, 200)
        time.sleep_ms(150)

def show_game_over(final_score):
    """Display game over sequence with score"""
    print(f"=== GAME OVER ===")
    print(f"Final Score: {final_score} patterns")
    
    # Flash score number of times
    time.sleep_ms(500)
    for i in range(final_score):
        flash_led(COLOR_YELLOW, 200)
        time.sleep_ms(300)
    
    time.sleep_ms(1000)
    print("Press button to play again!")

def start_new_game():
    """Initialize a new game"""
    global game_state, pattern_sequence, player_input, current_pattern_index, sequence_length
    
    print("\n=== NEW GAME STARTED ===")
    print("Get ready...")
    time.sleep_ms(GAME_START_PAUSE)  # Pause before starting first sequence
    print("Here we go!")
    
    game_state = STATE_SHOWING
    pattern_sequence = []
    player_input = []
    current_pattern_index = 0
    sequence_length = STARTING_SEQUENCE_LENGTH
    
    # Generate first pattern
    add_pattern_to_sequence()

def reset_input_state():
    """Reset input collection state"""
    global player_input, current_pattern_index
    player_input = []
    current_pattern_index = 0

# Initialize game
print("Simon Says Game Starting...")
show_welcome()
game_state = STATE_WAITING

# Main game loop
while True:
    current_time = get_current_time_ms()
    
    if game_state == STATE_WAITING:
        # Wait for button press to start game
        button_input = get_button_press()
        if button_input is not None:
            start_new_game()
    
    elif game_state == STATE_SHOWING:
        # Show the pattern sequence
        show_sequence()
        reset_input_state()
        # Show blue input prompt after sequence
        show_input_prompt()
        game_state = STATE_LISTENING
        set_led(COLOR_OFF)  # Turn off LED, yellow will show on button press
        last_update_time = current_time
    
    elif game_state == STATE_LISTENING:
        # Wait for player to repeat the sequence
        button_input = get_button_press()
        
        if button_input is not None:
            player_input.append(button_input)
            current_pattern_index += 1
            
            # Check if we have all inputs
            if len(player_input) == len(pattern_sequence):
                set_led(COLOR_OFF)
                if validate_sequence():
                    game_state = STATE_SUCCESS
                else:
                    game_state = STATE_GAME_OVER
            
            # Don't reset timeout - let player complete entire sequence within timeout
        
        # Check for timeout only if no input received at all
        elif len(player_input) == 0 and time_diff_ms(last_update_time) > INPUT_TIMEOUT:
            print("Input timeout - no input received!")
            set_led(COLOR_OFF)
            game_state = STATE_GAME_OVER
    
    elif game_state == STATE_SUCCESS:
        # Player got the sequence right
        show_success()
        game_state = STATE_ROUND_COMPLETE
    
    elif game_state == STATE_ROUND_COMPLETE:
        # Add new pattern and continue
        show_round_complete()
        add_pattern_to_sequence()
        game_state = STATE_SHOWING
    
    elif game_state == STATE_GAME_OVER:
        # Game over - show score and wait for restart
        final_score = len(pattern_sequence)
        show_error()
        show_game_over(final_score)
        game_state = STATE_WAITING
    
    # Small delay to prevent excessive CPU usage
    time.sleep_ms(10)