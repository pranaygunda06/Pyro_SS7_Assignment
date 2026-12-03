def decode_tbcd(hex_string: str) -> str:
    hex_string = hex_string.replace(' ', '').upper()
    digits = []
    for i in range(0, len(hex_string), 2):
        byte = hex_string[i:i+2]
        if len(byte) < 2:
            break
        lo = byte[1]
        hi = byte[0]
        if lo != 'F':
            digits.append(lo)
        if hi != 'F':
            digits.append(hi)
        else:
            break
    return ''.join(digits)

def encode_tbcd(digit_string: str) -> str:
    s = digit_string.strip()
    if len(s) % 2:
        s += 'F'
    result = []
    for i in range(0, len(s), 2):
        result.append(s[i+1] + s[i])
    return ' '.join(result)

if __name__ == '__main__':
    assert decode_tbcd("00 01 01 21 43 65 87 F9") == "001010123456789"
    assert encode_tbcd("001010123456789") == "00 01 01 21 43 65 87 F9"
    print("ok")
