import secrets
import sympy

def random(bits):
	return (1 << (bits - 1)) | secrets.randbits(bits - 1)

def getprime(bits):
	while True:
		prime = random(bits) | 1
		if (prime - 1) % 65537 and sympy.isprime(prime):
			return prime

with open("flag.txt", "rb") as fin:
	flag = fin.readline().strip()

flag += secrets.token_bytes(128 - len(flag))
x = int.from_bytes(flag, byteorder="big")
y = random(1024)
z = random(1024)

while True:
	p = getprime(1024)
	q = getprime(1024)
	N = p * q
	if p != q and N.bit_length() == 2048:
		break

a = random(64)
b = random(64)
c = random(64)
d = random(64)
e = random(64)
f = random(64)
g = random(64)
h = random(64)
i = random(64)

modulus = getprime(1025)

leak1 = (a * x ** 4 + b * y ** 4 + c * x ** 3 * y) % modulus
leak2 = (d * x ** 3 + e * y ** 3 + f * x ** 2 * z) % modulus
leak3 = (g * z ** 2 + h * x * y + i * y ** 2) % modulus

ciphertext = pow(x, 65537, N)

with open("output.txt", "w") as fout:
	fout.write(f"{N = }\n")
	fout.write(f"{ciphertext = }\n")
	fout.write(f"{a = }\n")
	fout.write(f"{b = }\n")
	fout.write(f"{c = }\n")
	fout.write(f"{d = }\n")
	fout.write(f"{e = }\n")
	fout.write(f"{f = }\n")
	fout.write(f"{g = }\n")
	fout.write(f"{h = }\n")
	fout.write(f"{i = }\n")
	fout.write(f"{leak1 = }\n")
	fout.write(f"{leak2 = }\n")
	fout.write(f"{leak3 = }\n")
	fout.write(f"{modulus = }\n")
