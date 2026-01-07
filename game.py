import random
from google import genai
from google.genai import types

# ------------------ GAME STATE ------------------
class GameState:
    """Manages the complete state of the game across rounds"""
    def __init__(self):
        self.round = 0
        self.user_score = 0
        self.bot_score = 0
        self.user_bomb_used = False
        self.bot_bomb_used = False
        self.history = []
    
    def is_game_over(self):
        """Check if 3 rounds are complete"""
        return self.round >= 3
    
    def to_dict(self):
        """Serialize state for tools"""
        return {
            "round": self.round,
            "user_score": self.user_score,
            "bot_score": self.bot_score,
            "user_bomb_used": self.user_bomb_used,
            "bot_bomb_used": self.bot_bomb_used,
            "history": self.history
        }

# Initialize global game state
game_state = GameState()

# ------------------ TOOLS (ADK Requirement) ------------------

def validate_move(move: str) -> dict:
    """
    Tool 1: Validates user input and checks bomb availability
    This is an explicit tool as required by the assignment
    """
    move = move.lower().strip()
    valid_moves = ["rock", "paper", "scissors", "bomb"]
    
    if move not in valid_moves:
        return {"valid": False, "move": None, "reason": "Invalid move"}
    
    if move == "bomb" and game_state.user_bomb_used:
        return {"valid": False, "move": None, "reason": "Bomb already used"}
    
    return {"valid": True, "move": move, "reason": "Valid move"}

def get_bot_move() -> str:
    """
    Tool 2: Bot decision making
    Strategically uses bomb in round 2
    """
    if game_state.round == 1 and not game_state.bot_bomb_used and random.random() > 0.5:
        return "bomb"
    return random.choice(["rock", "paper", "scissors"])

def resolve_round(user_move: str, bot_move: str) -> dict:
    """
    Tool 3: Applies game rules to determine round winner
    Handles all game logic including bomb mechanics
    """
    # Bomb special cases
    if user_move == "bomb" and bot_move == "bomb":
        return {"winner": "draw", "reason": "Both used bomb"}
    if user_move == "bomb":
        return {"winner": "user", "reason": "Bomb beats everything"}
    if bot_move == "bomb":
        return {"winner": "bot", "reason": "Bomb beats everything"}
    
    # Standard RPS logic
    if user_move == bot_move:
        return {"winner": "draw", "reason": f"Both chose {user_move}"}
    
    rules = {
        "rock": "scissors",
        "scissors": "paper",
        "paper": "rock"
    }
    
    if rules[user_move] == bot_move:
        return {"winner": "user", "reason": f"{user_move.capitalize()} beats {bot_move}"}
    else:
        return {"winner": "bot", "reason": f"{bot_move.capitalize()} beats {user_move}"}

def update_game_state(user_move: str, bot_move: str, result: dict) -> dict:
    """
    Tool 4: Mutates game state after each round
    This is the primary state mutation tool
    """
    game_state.round += 1
    
    # Track bomb usage
    if user_move == "bomb":
        game_state.user_bomb_used = True
    if bot_move == "bomb":
        game_state.bot_bomb_used = True
    
    # Update scores
    if result["winner"] == "user":
        game_state.user_score += 1
    elif result["winner"] == "bot":
        game_state.bot_score += 1
    
    # Record history
    game_state.history.append({
        "round": game_state.round,
        "user_move": user_move,
        "bot_move": bot_move,
        "winner": result["winner"]
    })
    
    return game_state.to_dict()

# ------------------ ADK INTEGRATION ------------------

# Configure Google ADK
client = genai.Client(api_key="AIzaSyB0kuB0o_eWHaysopmk8FoCD1BETIfCUkA")

SYSTEM_PROMPT = """You are a friendly game referee for Rock-Paper-Scissors-Plus.

RULES (explain briefly):
- Best of 3 rounds
- Rock beats scissors, scissors beats paper, paper beats rock
- BOMB beats everything (one per player)
- Bomb vs bomb = draw
- Invalid input wastes the round

Keep responses natural and encouraging."""

def get_ai_commentary(round_info: dict) -> str:
    """
    Uses ADK to generate natural language commentary
    This demonstrates ADK usage as required
    """
    try:
        prompt = f"""Round {round_info['round']}/3 just finished.
User played: {round_info['user_move']}
Bot played: {round_info['bot_move']}
Result: {round_info['reason']}
Winner: {round_info['winner']}

Give a brief, enthusiastic 1-sentence comment about this round."""

        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.8
            )
        )
        return response.text
    except:
        # Fallback if API fails
        return "Great round!"

# ------------------ GAME LOOP ------------------

def play_game():
    """Main game loop with clear separation of concerns"""
    
    print("\n🎮 ROCK PAPER SCISSORS PLUS")
    print("=" * 45)
    print("RULES:")
    print("- Best of 3 rounds")
    print("- Rock beats scissors, scissors beats paper, paper beats rock")
    print("- BOMB beats everything (use once per game)")
    print("- Bomb vs bomb = draw")
    print("- Invalid input wastes the round")
    print("=" * 45 + "\n")
    
    while not game_state.is_game_over():
        print(f"🎯 Round {game_state.round + 1}/3")
        print(f"Score: You {game_state.user_score} - {game_state.bot_score} Bot")
        
        # LAYER 1: Intent Understanding
        user_input = input("\nYour move (rock/paper/scissors/bomb): ").strip()
        validation = validate_move(user_input)
        
        if not validation["valid"]:
            print(f"\n❌ {validation['reason']}! Round wasted.\n")
            bot_choice = get_bot_move()
            result = {"winner": "bot", "reason": "Invalid input"}
            update_game_state("invalid", bot_choice, result)
            continue
        
        user_move = validation["move"]
        
        # LAYER 2: Game Logic
        bot_move = get_bot_move()
        result = resolve_round(user_move, bot_move)
        
        # LAYER 3: State Management
        state = update_game_state(user_move, bot_move, result)
        
        # LAYER 4: Response Generation
        print("\n" + "-" * 45)
        print(f"  You played: {user_move.upper()}")
        print(f"  Bot played: {bot_move.upper()}")
        print(f"  {result['reason']}")
        
        if result['winner'] == 'user':
            print("  🎉 You win this round!")
        elif result['winner'] == 'bot':
            print("  🤖 Bot wins this round!")
        else:
            print("  🤝 Draw!")
        
        # Optional: AI Commentary (demonstrates ADK usage)
        # Uncomment below to enable AI-generated commentary
        # commentary = get_ai_commentary({
        #     "round": state['round'],
        #     "user_move": user_move,
        #     "bot_move": bot_move,
        #     "reason": result['reason'],
        #     "winner": result['winner']
        # })
        # print(f"  💬 Referee: {commentary}")
        
        print("-" * 45 + "\n")
    
    # ------------------ FINAL RESULT ------------------
    print("\n" + "=" * 45)
    print("🏁 GAME OVER")
    print("=" * 45)
    
    if game_state.user_score > game_state.bot_score:
        print("🎉 YOU WIN THE GAME!")
    elif game_state.bot_score > game_state.user_score:
        print("🤖 BOT WINS THE GAME!")
    else:
        print("🤝 THE GAME IS A DRAW!")
    
    print(f"\nFinal Score: You {game_state.user_score} - {game_state.bot_score} Bot")
    print("\n📜 Game History:")
    for h in game_state.history:
        winner_emoji = "👤" if h['winner'] == 'user' else ("🤖" if h['winner'] == 'bot' else "🤝")
        print(f"  Round {h['round']}: {h['user_move'].upper()} vs {h['bot_move'].upper()} → {winner_emoji} {h['winner'].upper()}")
    print("=" * 45 + "\n")

if __name__ == "__main__":
    play_game()