
# Rock-Paper-Scissors-Plus AI Game Referee

A minimal AI-powered game referee chatbot built with Google ADK that runs Rock-Paper-Scissors with a special "bomb" move.

## below are the  Installation

# Prerequisites
- Python 3.8+
- pip
which are satisfied 

### Setup

1. Clone the repository
```bash
git clone https://github.com/manojay08/rps-plus-game.git
cd rps-plus-game
```

2.Install Google Generative AI
```bash
pip install google-generativeai
```

3.Set up API Key
- Get your API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
- Replace `YOUR_API_KEY_HERE` in `game.py` with your actual API key

4. Command Run the game
```bash
python game.py
```

Below is the  Architecture Overview

State Model
The game uses a `GameState` class to persist state across rounds:
- Round tracking: Current round number (max 3)
- Score tracking: User and bot scores
- Bomb tracking: Boolean flags for bomb availability
- History: Complete record of all rounds played
- Game status: Whether game has ended

Key Design Decision**: State lives in an explicit object, not in prompts or conversation history. This makes the logic testable and reliable.

Agent/Tool Design

The solution implements four explicit tools as required by the assignment:

1. validate_move(move: str) → dict
Intent Understanding Layer
- Parses and validates user input
- Checks bomb availability
- Returns structured validation result
- Handles edge cases (invalid input, bomb already used)

2. get_bot_move() → str
Bot Decision Logic
- Generates bot's move for current round
- Strategic bomb usage (probabilistic in round 2)
- Returns valid move string

3. resolve_round(user_move: str, bot_move: str) → dict
Game Rule Enforcement
- Applies all game rules
- Handles bomb special cases (bomb vs bomb = draw)
- Standard rock-paper-scissors resolution
- Returns winner and reason

4. update_game_state(user_move: str, bot_move: str, result: dict) → dict
State Mutation Layer
- Updates round counter
- Tracks bomb usage flags
- Updates scores based on winner
- Appends to game history
- Checks end-game conditions
- Returns complete state snapshot

Three-Layer Architecture

Layer 1: Intent Understanding
- `validate_move()` tool interprets user input
- Normalizes input (lowercase, strip whitespace)
- Validates against game rules
- Clear error messages for invalid input

Layer 2: Game Logic
- `get_bot_move()` generates bot decision
- `resolve_round()` applies game rules
- Pure functions with no side effects
- Deterministic outcomes (except bot randomness)

Layer 3: State Management
- `update_game_state()` is the single source of state mutation
- All state changes go through this tool
- Maintains game history for transparency
- Checks end conditions

Response Generation: Handled in the main game loop with clear, formatted output showing round number, moves, winner, and scores.

ADK Integration

Tools Implementation**:
- All four tools are defined as explicit Python functions
- Each tool has a single, well-defined responsibility
- Tools can be easily tested in isolation
- State is passed between tools, not hidden in prompts

ADK Usage:
- Uses `google.genai` Client for AI integration
- `get_ai_commentary()` function demonstrates ADK usage
- System prompt defines referee personality
- Optional AI-generated commentary after each round (currently disabled for reliability)
- Falls back gracefully if API fails

**Why This Approach?
- Separation of Concerns: Game logic is independent of AI
- Testability: Each tool can be unit tested
- Reliability: Game works even if AI API fails
- Extensibility: Easy to add new rules or tools

## Game Rules

- Best of 3 rounds
- Valid moves: rock, paper, scissors, bomb
- Bomb beats all other moves (but can only be used once)
- Bomb vs bomb = draw
- Invalid input wastes the round
- Game ends automatically after 3 rounds

## Design Tradeoffs

### What I Chose
1. **Explicit state object over prompt-based memory**: More reliable and testable
2. **Separate validation from execution**: Better error handling
3. **Bot strategic bomb usage**: Makes game more interesting (uses bomb in round 2)
4. **Simple console output**: Focus on logic over UI polish

### What I Would Improve With More Time

1. **Full ADK Function Declarations**: Convert Python functions to proper ADK Function Declarations with schemas for better type safety
2. **Multi-Agent Architecture**: Separate referee agent from game logic agent for clearer boundaries
3. **Natural Language Parsing**: Use AI to interpret fuzzy inputs ("I'll use rock", "let me bomb this")
4. **AI-Powered Bot**: Make bot use AI to analyze user patterns and adapt strategy
5. **Conversational Flow**: More natural dialogue between rounds using AI-generated responses
6. **State Persistence**: Save/load game state to JSON for resumable games
7. **Testing Suite**: Unit tests for each tool and integration tests for game flow
8. **Advanced Bot Strategy**: Pattern recognition in user's move history
9. **Structured Outputs**: Use ADK's structured output features for guaranteed JSON responses
10. **Error Recovery**: Better handling of API failures with exponential backoff

## Project Structure

```
rps-plus-game/
├── game.py          # Main game logic with ADK integration
└── README.md        # This file
```

## Example Gameplay

```
        Rock-Paper-Scissors-Plus 

Referee: Welcome! Here are the rules:
- Best of 3 rounds. Rock beats scissors, scissors beats paper, paper beats rock.
- Special move: BOMB beats everything but can be used once per game.
- Bomb vs bomb = draw. Invalid input wastes the round.

Your move: rock

Round 1/3
Your move: rock
Bot move: scissors
Result: Rock beats scissors
Winner: USER
Score: You 1 - 0 Bot

Your move: bomb

Round 2/3
Your move: bomb
Bot move: bomb
Result: Both used bomb
Winner: DRAW
Score: You 1 - 0 Bot

Your move: paper

Round 3/3
Your move: paper
Bot move: rock
Result: Paper beats rock
Winner: USER
Score: You 2 - 0 Bot


GAME OVER - 🎉 YOU WIN THE GAME!
Final Score: You 2 - 0 Bot


 Technical Notes

- **No external databases**: All state is in-memory
- **No UI framework**: Simple CLI interface
- **No long-running server**: Runs as a single session
- **ADK-powered**: Uses Google's generative AI SDK for intelligent responses

Author

Built by manojay08 for upliance.ai AI Product Engineer assignment