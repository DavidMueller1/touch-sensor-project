"""
Simon Says Gameboy - Enhanced Multi-Module Game
===============================================

A position-based Simon Says game with OLED display and multiple LED-sensor modules.
Players must remember and repeat sequences of module positions shown by LED flashes.

Hardware Requirements:
- Raspberry Pi Pico with MicroPython
- SSD1306 OLED Display (128x32, I2C)
- 2-4 NeoPixel LED modules with corresponding sensors
- Required library: ssd1306.py

Wiring:
- OLED: SDA→GP4, SCL→GP5, VCC→3V3, GND→GND
- Modules: Configurable LED and sensor pins (see GAME_CONFIG)

Author: Enhanced from original Simon Says implementation
"""

from machine import Pin, I2C
import neopixel
import ssd1306
import time
import random

# =============================================================================
# GAME CONFIGURATION
# =============================================================================

GAME_CONFIG = {
    "modules": [
        {"led_pin": 14, "sensor_pin": 15},  # Module 1
        {"led_pin": 12, "sensor_pin": 13},  # Module 2
        # {"led_pin": 18, "sensor_pin": 19},  # Module 3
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
        "game_start_pause": 2000,   # ms pause after game start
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

# =============================================================================
# OLED DISPLAY MANAGER
# =============================================================================

class OLEDDisplay:
    def __init__(self, sda_pin=4, scl_pin=5, width=128, height=32):
        """Initialize OLED display with I2C communication"""
        try:
            self.i2c = I2C(0, sda=Pin(sda_pin), scl=Pin(scl_pin), freq=400000)
            self.display = ssd1306.SSD1306_I2C(width, height, self.i2c)
            self.width = width
            self.height = height
            self.clear()
            print("OLED display initialized successfully")
        except Exception as e:
            print(f"OLED initialization failed: {e}")
            self.display = None
    
    def clear(self):
        """Clear the display"""
        if self.display:
            self.display.fill(0)
            self.display.show()
    
    def show_welcome(self):
        """Display welcome screen"""
        if not self.display:
            return
        self.clear()
        self.display.text("SIMON SAYS", 20, 0, 1)
        self.display.text("GAMEBOY", 30, 10, 1)
        self.display.text("Press any button", 5, 20, 1)
        self.display.show()
    
    def show_game_state(self, state_text, round_num=0, score=0):
        """Display current game state with round and score"""
        if not self.display:
            return
        self.clear()
        # Line 0: Round and Score
        self.display.text(f"R:{round_num} S:{score}", 0, 0, 1)
        # Line 1: State text
        self.display.text(state_text, 0, 12, 1)
        self.display.show()
    
    def show_input_progress(self, current, total, round_num=0, score=0):
        """Show input progress"""
        if not self.display:
            return
        self.clear()
        self.display.text(f"R:{round_num} S:{score}", 0, 0, 1)
        self.display.text(f"Input: {current}/{total}", 0, 12, 1)
        self.display.text("Your turn!", 0, 22, 1)
        self.display.show()
    
    def show_game_over(self, final_score, high_score=0):
        """Display game over screen with scores"""
        if not self.display:
            return
        self.clear()
        self.display.text("GAME OVER", 25, 0, 1)
        self.display.text(f"Score: {final_score}", 0, 10, 1)
        if high_score > 0:
            self.display.text(f"Best: {high_score}", 0, 20, 1)
        else:
            self.display.text("Press to restart", 0, 20, 1)
        self.display.show()
    
    def show_error(self, error_msg):
        """Display error message"""
        if not self.display:
            return
        self.clear()
        self.display.text("ERROR:", 0, 0, 1)
        self.display.text(error_msg[:16], 0, 12, 1)
        self.display.show()

# =============================================================================
# LED MODULE MANAGER
# =============================================================================

class LEDModuleManager:
    def __init__(self, module_config):
        """Initialize LED modules and sensors from configuration"""
        self.modules = []
        self.sensors = []
        self.config = module_config
        
        try:
            for i, module in enumerate(module_config):
                # Initialize NeoPixel for each LED
                led = neopixel.NeoPixel(Pin(module["led_pin"]), 1)
                self.modules.append(led)
                
                # Initialize sensor pin
                sensor = Pin(module["sensor_pin"], Pin.IN)
                self.sensors.append(sensor)
                
                # Turn off LED initially
                led[0] = (0, 0, 0)
                led.write()
                
            print(f"Initialized {len(self.modules)} LED-sensor modules")
            self.validate_config()
            
        except Exception as e:
            print(f"LED module initialization failed: {e}")
            raise
    
    def validate_config(self):
        """Validate module configuration for unique pins"""
        used_pins = set()
        for module in self.config:
            led_pin = module["led_pin"]
            sensor_pin = module["sensor_pin"]
            
            if led_pin in used_pins or sensor_pin in used_pins:
                raise ValueError(f"Duplicate pin usage: LED={led_pin}, Sensor={sensor_pin}")
            
            used_pins.add(led_pin)
            used_pins.add(sensor_pin)
    
    def flash_module(self, module_index, color, duration):
        """Flash specific module with given color and duration"""
        if not self.is_valid_module(module_index):
            return
        
        # Turn on
        self.modules[module_index][0] = color
        self.modules[module_index].write()
        
        # Wait
        time.sleep_ms(duration)
        
        # Turn off
        self.modules[module_index][0] = (0, 0, 0)
        self.modules[module_index].write()
    
    def set_module_color(self, module_index, color):
        """Set module to specific color (persistent)"""
        if not self.is_valid_module(module_index):
            return
        
        self.modules[module_index][0] = color
        self.modules[module_index].write()
    
    def set_all_modules(self, color):
        """Set all modules to same color"""
        for module in self.modules:
            module[0] = color
            module.write()
    
    def flash_sequence(self, sequence, flash_duration, pause_duration):
        """Display pattern sequence across modules"""
        for i, module_index in enumerate(sequence):
            if self.is_valid_module(module_index):
                self.flash_module(module_index, GAME_CONFIG["colors"]["pattern"], flash_duration)
                if i < len(sequence) - 1:  # Don't pause after last flash
                    time.sleep_ms(pause_duration)
    
    def turn_off_all(self):
        """Turn off all LED modules"""
        self.set_all_modules((0, 0, 0))
    
    def get_module_count(self):
        """Return number of configured modules"""
        return len(self.modules)
    
    def is_valid_module(self, module_index):
        """Check if module index is valid"""
        return 0 <= module_index < len(self.modules)

# =============================================================================
# INPUT HANDLER
# =============================================================================

class InputHandler:
    def __init__(self, led_manager, debounce_delay=50):
        """Initialize input handler with LED manager reference"""
        self.led_manager = led_manager
        self.debounce_delay = debounce_delay
        self.last_press_time = [0] * led_manager.get_module_count()
        self.button_states = [False] * led_manager.get_module_count()
    
    def get_pressed_module(self):
        """Return index of currently pressed module, or None"""
        current_time = time.ticks_ms()
        
        for i, sensor in enumerate(self.led_manager.sensors):
            # Check for button press
            if sensor.value() == 1 and not self.button_states[i]:
                # Check debounce
                if time.ticks_diff(current_time, self.last_press_time[i]) > self.debounce_delay:
                    self.button_states[i] = True
                    self.last_press_time[i] = current_time
                    return i
            
            # Check for button release
            elif sensor.value() == 0 and self.button_states[i]:
                self.button_states[i] = False
        
        return None
    
    def wait_for_input(self, timeout_ms=10000):
        """Wait for any module press with timeout"""
        start_time = time.ticks_ms()
        
        while time.ticks_diff(time.ticks_ms(), start_time) < timeout_ms:
            pressed_module = self.get_pressed_module()
            if pressed_module is not None:
                return pressed_module, True
            time.sleep_ms(10)  # Small delay to prevent excessive CPU usage
        
        return None, False  # Timeout occurred
    
    def clear_all_inputs(self):
        """Clear any pending input states"""
        self.button_states = [False] * self.led_manager.get_module_count()
    
    def is_any_pressed(self):
        """Check if any sensor is currently pressed"""
        for sensor in self.led_manager.sensors:
            if sensor.value() == 1:
                return True
        return False

# =============================================================================
# PATTERN GENERATOR
# =============================================================================

class PatternGenerator:
    def __init__(self, num_modules):
        """Initialize pattern generator for given number of modules"""
        self.num_modules = num_modules
        if num_modules < 2:
            raise ValueError("Need at least 2 modules for patterns")
    
    def generate_random_pattern(self, length):
        """Generate random pattern sequence of given length"""
        if length <= 0:
            return []
        
        pattern = []
        
        for _ in range(length):
            next_module = random.randint(0, self.num_modules - 1)
            pattern.append(next_module)
        
        return pattern
    
    def add_to_sequence(self, current_sequence):
        """Add one random module to existing sequence"""
        new_module = random.randint(0, self.num_modules - 1)
        return current_sequence + [new_module]
    
    def validate_pattern(self, pattern):
        """Validate that pattern uses valid module indices"""
        for module_index in pattern:
            if not (0 <= module_index < self.num_modules):
                return False
        return True

# =============================================================================
# MAIN GAME CONTROLLER
# =============================================================================

class SimonSaysGameboy:
    def __init__(self, config=GAME_CONFIG):
        """Initialize the complete game system"""
        self.config = config
        
        # Initialize components
        print("Initializing Simon Says Gameboy...")
        
        try:
            # Initialize OLED display
            oled_config = config["oled"]
            self.display = OLEDDisplay(
                oled_config["sda_pin"], 
                oled_config["scl_pin"],
                oled_config["width"],
                oled_config["height"]
            )
            
            # Initialize LED modules
            self.led_manager = LEDModuleManager(config["modules"])
            
            # Initialize input handler
            self.input_handler = InputHandler(self.led_manager, config["timing"]["debounce_delay"])
            
            # Initialize pattern generator
            self.pattern_generator = PatternGenerator(self.led_manager.get_module_count())
            
            # Game state variables
            self.game_state = STATE_WAITING
            self.pattern_sequence = []
            self.current_round = 0
            self.score = 0
            self.high_score = 0
            
            print(f"Game initialized with {self.led_manager.get_module_count()} modules")
            
        except Exception as e:
            print(f"Game initialization failed: {e}")
            if hasattr(self, 'display'):
                self.display.show_error("Init failed")
            raise
    
    def start_new_game(self):
        """Initialize a new game session"""
        print("\n=== NEW GAME STARTED ===")
        
        self.game_state = STATE_SHOWING
        self.pattern_sequence = []
        self.current_round = 1
        self.score = 0
        
        # Generate first pattern
        self.pattern_sequence = self.pattern_generator.generate_random_pattern(
            self.config["game"]["starting_length"]
        )
        
        print(f"Starting with pattern: {self.pattern_sequence}")
        
        # Show game start message
        self.display.show_game_state("Get ready!", self.current_round, self.score)
        time.sleep_ms(self.config["timing"]["game_start_pause"])
    
    def show_pattern_sequence(self):
        """Display the current pattern sequence to player"""
        print(f"Showing sequence: {self.pattern_sequence}")
        
        self.display.show_game_state("Watch pattern!", self.current_round, self.score)
        time.sleep_ms(500)  # Brief pause before showing pattern
        
        # Flash the sequence
        self.led_manager.flash_sequence(
            self.pattern_sequence,
            self.config["timing"]["flash_duration"],
            self.config["timing"]["pattern_pause"]
        )
        
        # Pause before input phase
        time.sleep_ms(self.config["timing"]["sequence_pause"])
    
    def collect_player_input(self):
        """Collect complete sequence input from player"""
        player_sequence = []
        sequence_length = len(self.pattern_sequence)
        
        print("Waiting for player input...")
        self.display.show_input_progress(0, sequence_length, self.current_round, self.score)
        
        # Collect each input in the sequence
        for i in range(sequence_length):
            # Update display with current progress
            self.display.show_input_progress(i, sequence_length, self.current_round, self.score)
            
            # Wait for input with timeout
            module_pressed, success = self.input_handler.wait_for_input(
                self.config["timing"]["input_timeout"]
            )
            
            if not success:
                print("Input timeout!")
                return None  # Timeout
            
            player_sequence.append(module_pressed)
            print(f"Player pressed module {module_pressed}")
            
            # Provide immediate feedback
            self.led_manager.flash_module(
                module_pressed, 
                self.config["colors"]["waiting"], 
                200
            )
            
            time.sleep_ms(200)  # Brief pause between inputs
        
        return player_sequence
    
    def validate_input(self, player_sequence):
        """Check if player input matches pattern sequence"""
        if player_sequence is None:
            return False
        
        if len(player_sequence) != len(self.pattern_sequence):
            return False
        
        for i in range(len(self.pattern_sequence)):
            if player_sequence[i] != self.pattern_sequence[i]:
                print(f"Mismatch at position {i}: expected {self.pattern_sequence[i]}, got {player_sequence[i]}")
                return False
        
        return True
    
    def handle_success(self):
        """Handle successful pattern completion"""
        print("Sequence correct!")
        
        # Update score
        self.score += len(self.pattern_sequence)
        
        # Show success feedback
        self.display.show_game_state("Correct!", self.current_round, self.score)
        
        # Flash all modules green
        self.led_manager.set_all_modules(self.config["colors"]["success"])
        time.sleep_ms(500)
        self.led_manager.turn_off_all()
        
        time.sleep_ms(self.config["timing"]["success_display"])
    
    def handle_game_over(self):
        """Handle game over state"""
        print(f"Game Over! Final score: {self.score}")
        
        # Update high score
        if self.score > self.high_score:
            self.high_score = self.score
            print(f"New high score: {self.high_score}")
        
        # Show error feedback
        self.led_manager.set_all_modules(self.config["colors"]["error"])
        time.sleep_ms(1000)
        self.led_manager.turn_off_all()
        
        # Show game over screen
        self.display.show_game_over(self.score, self.high_score)
        
        # Wait for restart
        print("Press any button to play again...")
    
    def advance_to_next_round(self):
        """Advance to the next round with longer sequence"""
        self.current_round += 1
        
        # Add new pattern to sequence
        self.pattern_sequence = self.pattern_generator.add_to_sequence(self.pattern_sequence)
        
        print(f"Round {self.current_round}: New sequence length = {len(self.pattern_sequence)}")
        
        # Check if we've reached maximum length
        if len(self.pattern_sequence) > self.config["game"]["max_length"]:
            print("Maximum sequence length reached - You win!")
            self.handle_game_over()
            return False
        
        return True
    
    def run_game_loop(self):
        """Main game loop"""
        print("Starting Simon Says Gameboy...")
        
        # Show welcome screen
        self.display.show_welcome()
        
        while True:
            try:
                if self.game_state == STATE_WAITING:
                    # Wait for button press to start game
                    module_pressed, success = self.input_handler.wait_for_input(30000)  # 30 second timeout
                    if success:
                        self.start_new_game()
                
                elif self.game_state == STATE_SHOWING:
                    # Show the pattern sequence
                    self.show_pattern_sequence()
                    self.game_state = STATE_LISTENING
                
                elif self.game_state == STATE_LISTENING:
                    # Wait for player to repeat the sequence
                    player_input = self.collect_player_input()
                    
                    if self.validate_input(player_input):
                        self.game_state = STATE_SUCCESS
                    else:
                        self.game_state = STATE_GAME_OVER
                
                elif self.game_state == STATE_SUCCESS:
                    # Player got the sequence right
                    self.handle_success()
                    self.game_state = STATE_ROUND_COMPLETE
                
                elif self.game_state == STATE_ROUND_COMPLETE:
                    # Add new pattern and continue
                    if self.advance_to_next_round():
                        self.game_state = STATE_SHOWING
                    else:
                        self.game_state = STATE_WAITING
                
                elif self.game_state == STATE_GAME_OVER:
                    # Game over - show score and wait for restart
                    self.handle_game_over()
                    self.game_state = STATE_WAITING
                
                # Small delay to prevent excessive CPU usage
                time.sleep_ms(10)
                
            except KeyboardInterrupt:
                print("\nGame interrupted by user")
                break
            except Exception as e:
                print(f"Game error: {e}")
                self.display.show_error("Game error")
                time.sleep_ms(2000)
                self.game_state = STATE_WAITING
    
    def cleanup(self):
        """Clean up resources"""
        print("Cleaning up...")
        self.led_manager.turn_off_all()
        if self.display.display:
            self.display.clear()

# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    """Main function to run the game"""
    game = None
    try:
        print("=== SIMON SAYS GAMEBOY ===")
        print("Enhanced Multi-Module Game")
        print("==========================")
        
        game = SimonSaysGameboy()
        game.run_game_loop()
        
    except KeyboardInterrupt:
        print("\nGame interrupted by user")
    except Exception as e:
        print(f"Fatal error: {e}")
    finally:
        if game:
            game.cleanup()
        print("Game ended.")

# Run the game if this file is executed directly
if __name__ == "__main__":
    main()