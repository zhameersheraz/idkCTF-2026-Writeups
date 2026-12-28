import hashlib
import secrets

import Crypto.Cipher.AES
import Crypto.Util.Padding

with open("modulus.txt", "r") as fin:
	modulus = int(fin.readline().strip())

with open("g.txt", "r") as fin:
	g = int(fin.readline().strip())

a = secrets.randbelow(modulus - 3) + 2
b = secrets.randbelow(modulus - 3) + 2
A = pow(g, a, modulus)
B = pow(g, b, modulus)
secret = pow(A, b, modulus)

with open("flag.txt", "rb") as fin:
	flag = fin.read().strip()

key = hashlib.sha256(str(secret).encode()).digest()
cipher = Crypto.Cipher.AES.new(key, Crypto.Cipher.AES.MODE_ECB)
ciphertext = cipher.encrypt(Crypto.Util.Padding.pad(flag, 16))
print(f"{modulus = }")
print(f"{g = }")
print(f"{A = }")
print(f"{B = }")
print(f'ciphertext = "{ciphertext.hex()}"')
