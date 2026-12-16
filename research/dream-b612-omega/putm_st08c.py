"""Two reversible Gödel codecs: sentinel image and bijective shortlex."""

def encode(data):
    if type(data) is not bytes: raise TypeError("expected bytes")
    return int.from_bytes(b"\x01"+data, "big")

def decode(number):
    if type(number) is not int or number <= 0: raise ValueError("expected a positive integer")
    octets = number.to_bytes((number.bit_length()+7)//8, "big")
    if octets[0] != 1: raise ValueError("missing leading sentinel")
    return octets[1:]

# Positive integers starting with a 1 at bit positions 0,8,16,... form
# the image. Subtract the gaps via bijective length offset for an onto codec.
def rank(data):
    if type(data) is not bytes: raise TypeError("expected bytes")
    return (256**len(data)-1)//255 + int.from_bytes(data,"big")

def unrank(n):
    if type(n) is not int or n < 0: raise ValueError("expected a natural")
    width = 0
    block = 1
    while n >= block:
        n -= block
        block <<= 8
        width += 1
    return n.to_bytes(width,"big")
