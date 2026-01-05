#Raghad Khaled 1200510
#Rafeef Sholy 1211443 
 
import socket
import threading
import time

# Game state
used_numbers = set()
clients = {}  # {address: username}
game_active = False
current_round = 0
round_responses = {}  # Responses for the current round

# Create server socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind(('127.0.0.1', 5012))
print("Server started on port 5012")

def broadcast(message):
    """Send message to all connected clients"""
    for addr in list(clients.keys()):
        try:
            server_socket.sendto(message.encode(), addr)
        except Exception as e:
            print(f"Error sending to {addr}: {e}")
            # remove client if sending fails
            if addr in clients:
                del clients[addr]

def handle_messages():
    """Handle all incoming messages"""
    global game_active, current_round, round_responses
    
    while True:
        try:
            data, addr = server_socket.recvfrom(1024)
            msg = data.decode()
            print(f"Received from {addr}: {msg}")
            
            if addr not in clients:
                # new player joins
                clients[addr] = msg
                print(f"New player joined: {msg} from {addr} ")
                server_socket.sendto("You joined the game!".encode(), addr)
                
                if len(clients) >= 2 and not game_active:
                    print(f"Game can start with {len(clients)} players!")
                    game_active = True
                    broadcast("Game is starting! Wait for round prompts.")
            else:
                # number from a known player
                if not game_active:
                    server_socket.sendto("Game not started yet. Wait for other players.".encode(), addr)
                    continue
                    
                try:
                    num = int(msg)
                    print(f"Received number {num} from {clients[addr]} {addr}")
                    
                    if num < 1 or num > 100:
                        server_socket.sendto("Number must be between 1 and 100!".encode(), addr)
                        continue

                    if num in used_numbers:
                        server_socket.sendto("OH NO! Number already used. You are eliminated.".encode(), addr)
                        print(f"SORRY! {clients[addr]} eliminated.")
                        del clients[addr]
                        
                        # Check if game should end
                        if len(clients) <= 1:
                            winners = list(clients.values()) if clients else ["No one"]
                            winner_msg = f"Game over! The Winner: {', '.join(winners)}"
                            broadcast(winner_msg)
                            print(winner_msg)
                            game_active = False
                            break
                    else:
                        # Only accept numbers during active rounds
                        if current_round > 0:
                            used_numbers.add(num)
                            round_responses[addr] = num
                            server_socket.sendto("Number accepted for this round!".encode(), addr)
                            print(f"{clients[addr]} submitted {num} for round {current_round}")
                        else:
                            server_socket.sendto("Wait for round to start.".encode(), addr)
                        
                except ValueError:
                    server_socket.sendto("Invalid input :(. You must enter a number!".encode(), addr)
                    
        except Exception as e:
            print(f"Error handling message: {e}")
            break

def game_loop():
    """Main game loop"""
    global game_active, current_round, round_responses, used_numbers
    
    while True:
        if len(clients) < 2:
            game_active = False
            time.sleep(2)
            continue

        if not game_active:
            time.sleep(2)
            continue

        current_round += 1
        round_responses = {}  # Reset round responses
        
        print(f"\nStarting Round {current_round}")
        broadcast(f"\nRound {current_round}: Send a number between 1 and 100 (Should be UNIQE):")
        
        # Wait for responses (10 seconds)
        start_time = time.time()
        while time.time() - start_time < 10:
            time.sleep(0.5)
            
            # stop early if all responded
            if len(round_responses) >= len(clients):
                break
        
        # simple log for the round
        print(f"Round {current_round} complete. Used numbers: {len(used_numbers)}, Remaining players: {len(clients)}")
        
        # Check game end conditions
        if len(clients) <= 1:
            winners = list(clients.values()) if clients else ["No one"]
            winner_msg = f"Game over! The Winner: {', '.join(winners)}"
            broadcast(winner_msg)
            print(winner_msg)
            game_active = False
            break
        elif len(used_numbers) >= 100:
            winners = list(clients.values())
            winner_msg = f"Game over! All numbers used. Winners: {', '.join(winners)}"
            broadcast(winner_msg)
            print(winner_msg)
            game_active = False
            break

        time.sleep(3)  # short break between rounds

# Start message handler in separate thread
message_thread = threading.Thread(target=handle_messages, daemon=True)
message_thread.start()

# Start game loop in separate thread
game_thread = threading.Thread(target=game_loop, daemon=True)
game_thread.start()

# Main server loop
try:
    print("Server is running. if you want to stop just : Press Ctrl+C.")
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Server stopped.")
    server_socket.close()
