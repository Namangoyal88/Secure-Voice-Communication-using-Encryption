# sender.py
import socket
import pyaudio
from crypto_utils import encrypt_aes, encrypt_rsa
from Crypto.Random import get_random_bytes

HOST = '127.0.0.1'
PORT = 12345

# Generate AES key
aes_key = get_random_bytes(16)

# Connect to receiver
s = socket.socket()
s.connect((HOST, PORT))

# Receive receiver's public RSA key
receiver_public_key = s.recv(2048)

# Encrypt AES key using RSA
encrypted_key = encrypt_rsa(aes_key, receiver_public_key)

# Send encrypted AES key
s.send(encrypted_key)

# Setup audio
p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16,
                channels=1,
                rate=44100,
                input=True,
                frames_per_buffer=1024)

print("🎙️ Sending encrypted voice...")

while True:
    data = stream.read(1024)
    encrypted_data = encrypt_aes(data, aes_key)
    s.sendall(len(encrypted_data).to_bytes(4, 'big') + encrypted_data)