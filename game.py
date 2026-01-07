import random
import google.generativeai as genai

# Game state model
class GameState:
    def __init__(self):
        self.round_number = 0
        self.user_score = 0
        self.bot_score = 0
        self.user_bomb_used = False
        self.bot_bomb_used = False
        self.game_over = False
        self.history = []
    
    def to_dict(self):
        return {
            "round_number": self.round_number,
            "user_score": self.user_score,
            "bot_score": self.bot_score,
            "user_bomb_used": self.user_bomb_used,
            "bot_bomb_used": self.bot_bomb_used,
            "game_over": self.game_over,
            "history": self.history
        }

# Initialize game state
game_state = GameState()

# Tool definitions
def validate_move(move: str) -> dict:
    """Validates user move and checks if bomb is available"""
    move = move.lower().strip()
    valid_moves = ["rock", "paper", "scissors", "bomb"]
    
    if move not in valid_moves:
        return {"valid": False, "move": None, "reason": "Invalid move"}
    
    if move == "bomb" and game_state.user_bomb_used:
        return {"valid": False, "move": None, "reason": "Bomb already used"}
    
    return {"valid": True, "move": move, "reason": "Valid"}

def get_bot_move() -> str:
    """Bot decides its move"""
    available_moves = ["rock", "paper", "scissors"]
    
    # Bot uses bomb strategically in round 2 if not used
    if game_state.round_number == 1 and not game_state.bot_bomb_used and random.random() > 0.5:
        return "bomb"
    
    return random.choice(available_moves)

def resolve_round(user_move: str, bot_move: str) -> dict:
    """Determines round winner based on game rules"""
    
    # Handle bomb cases
    if user_move == "bomb" and bot_move == "bomb":
        return {"winner": "draw", "reason": "Both used bomb"}
    if user_move == "bomb":
        return {"winner": "user", "reason": "Bomb beats all"}
    if bot_move == "bomb":
        return {"winner": "bot", "reason": "Bomb beats all"}
    
    # Standard rock-paper-scissors logic
    winning_combos = {
        "rock": "scissors",
        "scissors": "paper",
        "paper": "rock"
    }
    
    if user_move == bot_move:
        return {"winner": "draw", "reason": f"Both chose {user_move}"}
    elif winning_combos[user_move] == bot_move:
        return {"winner": "user", "reason": f"{user_move.capitalize()} beats {bot_move}"}
    else:
        return {"winner": "bot", "reason": f"{bot_move.capitalize()} beats {user_move}"}

def update_game_state(user_move: str, bot_move: str, result: dict) -> dict:
    """Updates game state after each round"""
    game_state.round_number += 1
    
    # Update bomb usage
    if user_move == "bomb":
        game_state.user_bomb_used = True
    if bot_move == "bomb":
        game_state.bot_bomb_used = True
    
    # Update scores
    if result["winner"] == "user":
        game_state.user_score += 1
    elif result["winner"] == "bot":
        game_state.bot_score += 1
    
    # Add to history
    game_state.history.append({
        "round": game_state.round_number,
        "user_move": user_move,
        "bot_move": bot_move,
        "winner": result["winner"]
    })
    
    # Check if game is over
    if game_state.round_number >= 3:
        game_state.game_over = True
    
    return game_state.to_dict()

# Configure Google Generative AI (correct library)
genai.configure(api_key="AIzaSyB0kuB0o_eWHaysopmk8FoCD1BETIfCUkA")
model = genai.GenerativeModel('gemini-1.5-flash')

def play_game():
    """Main game loop"""
    print("=== Rock-Paper-Scissors-Plus ===\n")
    
    # Initial rules explanation
    print("🎮 GAME RULES:")
    print("- Best of 3 rounds")
    print("- Rock beats scissors, scissors beats paper, paper beats rock")
    print("- Special move: BOMB beats everything (use once per game)")
    print("- Bomb vs bomb = draw")
    print("- Invalid input wastes the round\n")
    
    # Game loop
    while not game_state.game_over:
        # Get user input
        print(f"Round {game_state.round_number + 1}/3")
        user_input = input("Your move (rock/paper/scissors/bomb): ").strip()
        
        # Validate move (Intent Understanding Layer)
        validation = validate_move(user_input)
        
        if not validation["valid"]:
            print(f"\n❌ {validation['reason']}. Round wasted!\n")
            # Update state even for invalid move
            update_game_state("invalid", get_bot_move(), {"winner": "bot", "reason": "Invalid input"})
            print(f"Score: You {game_state.user_score} - {game_state.bot_score} Bot | Round {game_state.round_number}/3\n")
            
            if game_state.game_over:
                break
            continue
        
        user_move = validation["move"]
        
        # Get bot move (Game Logic Layer)
        bot_move = get_bot_move()
        
        # Resolve round (Game Logic Layer)
        result = resolve_round(user_move, bot_move)
        
        # Update state (State Management Layer)
        state = update_game_state(user_move, bot_move, result)
        
        # Display round result
        print(f"\n{'='*40}")
        print(f"Round {state['round_number']}/3 Results:")
        print(f"  Your move: {user_move.upper()}")
        print(f"  Bot move:  {bot_move.upper()}")
        print(f"  {result['reason']}")
        
        if result['winner'] == 'user':
            print(f"  🎉 You won this round!")
        elif result['winner'] == 'bot':
            print(f"  🤖 Bot won this round!")
        else:
            print(f"  🤝 Round is a draw!")
        
        print(f"Score: You {state['user_score']} - {state['bot_score']} Bot")
        print(f"{'='*40}\n")
        
        # Check if game over
        if game_state.game_over:
            if game_state.user_score > game_state.bot_score:
                final_result = "🎉 YOU WIN THE GAME!"
            elif game_state.bot_score > game_state.user_score:
                final_result = "🤖 BOT WINS THE GAME!"
            else:
                final_result = "🤝 GAME IS A DRAW!"
            
            print(f"\n{'='*50}")
            print(f"GAME OVER")
            print(f"{final_result}")
            print(f"Final Score: You {game_state.user_score} - {game_state.bot_score} Bot")
            print(f"{'='*50}\n")
            
            # Show game history
            print("Game History:")
            for h in game_state.history:
                print(f"  Round {h['round']}: You played {h['user_move']}, Bot played {h['bot_move']} → Winner: {h['winner'].upper()}")
            
            break

if __name__ == "__main__":
    play_game()