# Simon Says Game Design Document

## Game Overview
A pattern-based Simon Says game using a single NeoPixel LED and sensor button. Players must memorize and repeat timing patterns shown by LED flashes.

## Hardware Setup
- **NeoPixel LED**: Shows patterns with different flash durations
- **Sensor Button**: Player input to repeat patterns
- **Internal LED**: Additional feedback indicator

## Game Mechanics

### Pattern Types
- **SHORT**: 200ms flash + 200ms pause
- **LONG**: 800ms flash + 200ms pause

### Input Detection
- **SHORT PRESS**: 50-500ms button hold
- **LONG PRESS**: 600-1500ms button hold

### Difficulty Progression
- **Round 1**: 1 pattern - player repeats 1 pattern
- **Round 2**: Same sequence + 1 new pattern - player repeats 2 patterns
- **Round 3**: Same sequence + 1 new pattern - player repeats 3 patterns
- **Round N**: Same sequence + 1 new pattern - player repeats N patterns
- **Game continues** until player makes a mistake on any part of the sequence

## Game Flow

```mermaid
graph TD
    A[Game Start] --> B[Show Welcome Pattern]
    B --> C[Wait for Start Button]
    C --> D[Initialize Sequence - 1 Pattern]
    D --> E[Show Full Sequence to Player]
    E --> F[Wait for Player to Repeat Full Sequence]
    F --> G{Full Sequence Correct?}
    G -->|Yes| H[Show Success Pattern]
    G -->|No| I[Show Error Pattern]
    H --> J[Add New Pattern to Sequence]
    J --> E
    I --> K[Game Over Screen]
    K --> L[Show Final Score - Sequence Length]
    L --> M[Wait for Restart]
    M --> C
```

## Game States
- **WAITING**: Waiting for player to start game
- **SHOWING**: Displaying pattern sequence
- **LISTENING**: Waiting for player input
- **VALIDATING**: Checking player input
- **SUCCESS**: Pattern completed correctly
- **GAME_OVER**: Player made mistake
- **LEVEL_UP**: Moving to next level

## Visual Feedback

### LED Colors
- **WHITE**: Default pattern display
- **GREEN**: Correct input feedback
- **RED**: Wrong input / game over
- **BLUE**: Level up celebration
- **YELLOW**: Waiting for input
- **PURPLE**: Game start/welcome

### Pattern Sequences
- **Welcome**: Purple fade in/out (3x)
- **Success**: Green flash (3x quick)
- **Error**: Red flash (5x quick)
- **Level Up**: Blue rainbow cycle
- **Game Over**: Red fade to black

## Configuration Constants

### Timing
- `SHORT_FLASH_DURATION = 200`  # ms
- `LONG_FLASH_DURATION = 800`   # ms
- `PATTERN_PAUSE = 200`         # ms between flashes
- `SEQUENCE_PAUSE = 1000`       # ms between showing and listening
- `INPUT_TIMEOUT = 3000`        # ms to wait for input

### Input Thresholds
- `SHORT_PRESS_MIN = 50`        # ms
- `SHORT_PRESS_MAX = 500`       # ms
- `LONG_PRESS_MIN = 600`        # ms
- `LONG_PRESS_MAX = 1500`       # ms

### Game Settings
- `STARTING_SEQUENCE_LENGTH = 1`
- `MAX_SEQUENCE_LENGTH = 20`  # Practical memory limit

## Core Functions

### Pattern Management
- `generate_pattern(length)`: Create random pattern sequence using SHORT/LONG
- `show_pattern(pattern)`: Display pattern to player
- `validate_input(expected, actual)`: Check if input matches pattern

### Input Handling
- `get_button_press()`: Capture and classify button press duration
- `wait_for_input(timeout)`: Wait for player input with timeout
- `classify_press_duration(duration)`: Convert duration to pattern type

### Game Logic
- `start_new_game()`: Initialize game state with sequence length 1
- `add_new_pattern()`: Add one random pattern to existing sequence
- `check_sequence_match(expected, player_input)`: Validate entire sequence
- `get_final_score()`: Return sequence length achieved

### Visual Effects
- `show_welcome()`: Display game start sequence
- `show_success()`: Celebrate correct sequence completion
- `show_error()`: Indicate wrong input - game over
- `show_round_complete()`: Brief success indicator before adding new pattern
- `show_game_over(sequence_length)`: Display final sequence length achieved

## Error Handling
- Input timeout detection
- Invalid press duration handling
- Hardware failure recovery
- Memory management for long sequences

## Future Enhancements
- High score persistence
- Multiple difficulty modes
- Custom pattern creation
- Sound effects via LED patterns
- Multiplayer support