# receiver.py
import socket
import pyaudio
from crypto_utils import decrypt_aes, generate_rsa_keys, decrypt_rsa

HOST = '0.0.0.0'
PORT = 12345

# Generate RSA keys
private_key, public_key = generate_rsa_keys()

# Start server
s = socket.socket()
s.bind((HOST, PORT))
s.listen(1)

print("📡 Waiting for connection...")
conn, addr = s.accept()
print(f"Connected to {addr}")

# Send public key to sender
conn.send(public_key)

# Receive encrypted AES key
encrypted_key = conn.recv(256)
aes_key = decrypt_rsa(encrypted_key, private_key)

# Setup audio output
p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16,
                channels=1,
                rate=44100,
                output=True,
                frames_per_buffer=1024)

print("🔊 Receiving secure voice...")

while True:
    length_data = conn.recv(4)
    if not length_data:
        break

    length = int.from_bytes(length_data, 'big')
    
    encrypted_data = b''
    while len(encrypted_data) < length:
        encrypted_data += conn.recv(length - len(encrypted_data))

    decrypted_data = decrypt_aes(encrypted_data, aes_key)
    stream.write(decrypted_data)