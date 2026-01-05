#Raghad Khaled 1200510
#Rafeef Sholy 1211443 

import socket
import threading
import time

server_ip = '127.0.0.1'
server_port = 5012

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_address = (server_ip, server_port)

username = input("Enter your name: ")
client_socket.sendto(username.encode(), server_address)

print("Connected to server Successfully!")
print("Write 'quit' to exit the game")
print("Waiting for game to start...")

def receive_messages():
    while True:
        try:
            data, addr = client_socket.recvfrom(1024)
            msg = data.decode()
            print("♪", msg)  #ctrl 23 : ♪
            
            if "eliminated" in msg.lower() or "game over" in msg.lower():
                print("Exiting game...")
                break
                
        except Exception as e:
            print(f"SORRY! Error receiving message: {e}")
            break

# Start receiving messages in a separate thread
receive_thread = threading.Thread(target=receive_messages, daemon=True)
receive_thread.start()

while True:
    try:
        # Wait for user input
        user_input = input("Enter your number (1-100) or 'quit': ")
        
        if user_input.lower() == 'quit':
            print("Manual exit! Bye ")
            break
            
        # Validate input
        try:
            num = int(user_input)
            if not 1 <= num <= 100:
                print("SORRY! Number must be between 1 and 100!")
                continue
        except ValueError:
            print("ERROR! Please enter a valid number!")
            continue
            
        # Send the number to server
        client_socket.sendto(user_input.encode(), server_address)
        print(f" Sent: {user_input}")
        
    except KeyboardInterrupt:
        print(" Manual exit! Bye.")
        break
    except Exception as e:
        print(f" Error: {e}")
        break

client_socket.close()
