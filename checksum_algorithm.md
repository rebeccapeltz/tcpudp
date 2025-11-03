# Internet Checksum (16-bit One's Complement)

## Overview

The Internet Checksum (RFC 1071) uses 16-bit one's complement arithmetic for error detection in network protocols like TCP, UDP, IP, and ICMP.

## Code Implementation

```python
def internet_checksum(data):
    """
    Calculate the Internet Checksum (RFC 1071) using 16-bit one's complement.
    
    Args:
        data: bytes or bytearray to checksum
    
    Returns:
        16-bit checksum as an integer
    """
    # Initialize sum to 0
    checksum = 0
    
    # Process data in 16-bit (2-byte) chunks
    for i in range(0, len(data), 2):
        if i + 1 < len(data):
            # Combine two bytes into a 16-bit word (big-endian)
            word = (data[i] << 8) + data[i + 1]
        else:
            # Odd number of bytes: pad last byte with 0
            word = data[i] << 8
        
        # Add the 16-bit word to the running sum
        checksum += word
    
    # Handle carry bits: fold 32-bit sum to 16 bits
    while checksum >> 16:
        checksum = (checksum & 0xFFFF) + (checksum >> 16)
    
    # Take one's complement: invert all bits
    checksum = ~checksum & 0xFFFF
    
    return checksum
```

## Line-by-Line Explanation

### Initialization

```python
checksum = 0
```

Starts with a sum of 0 where we'll accumulate all 16-bit words.

### Processing 16-bit Words

```python
for i in range(0, len(data), 2):
```

Iterates through data in steps of 2 bytes (16 bits at a time).

```python
if i + 1 < len(data):
    word = (data[i] << 8) + data[i + 1]
```

- If we have 2 bytes available, combine them into a 16-bit word
- `data[i] << 8`: Shifts first byte left 8 bits (makes it the high-order byte)
- `+ data[i + 1]`: Adds second byte as low-order byte
- **Example:** bytes `0x12, 0x34` become `0x1234`

```python
else:
    word = data[i] << 8
```

- If data length is odd, the last byte is padded with 0
- **Example:** last byte `0x12` becomes `0x1200`

```python
checksum += word
```

Adds the 16-bit word to our running sum.

### Handling Carries (Fold to 16 bits)

```python
while checksum >> 16:
```

- Checks if there are any bits in positions 17+ (carry bits)
- Continues until sum fits in 16 bits

```python
checksum = (checksum & 0xFFFF) + (checksum >> 16)
```

- `checksum & 0xFFFF`: Isolates lower 16 bits
- `checksum >> 16`: Extracts upper bits (the carry)
- Adds them together (this is the "end-around carry" of one's complement)

### One's Complement

```python
checksum = ~checksum & 0xFFFF
```

- `~checksum`: Inverts all bits (one's complement)
- `& 0xFFFF`: Masks to 16 bits to handle Python's arbitrary precision integers

## How It Works

The Internet Checksum uses **16-bit one's complement arithmetic**:

1. **Sum all 16-bit words** - Process data in 16-bit chunks and add them together
2. **Add any overflow (carry) back into the sum** - "End-around carry" ensures proper one's complement behavior
3. **Take the bitwise NOT of the result** - Final inversion produces the checksum

## Example Usage

```python
# Example: Simple test data
test_data = bytes([0x00, 0x01, 0xf2, 0x03, 0xf4, 0xf5, 0xf6, 0xf7])
checksum = internet_checksum(test_data)
print(f"Checksum: 0x{checksum:04x}")

# Verification: checksum of (data + checksum) should be 0xFFFF or 0x0000
data_with_checksum = test_data + checksum.to_bytes(2, 'big')
verification = internet_checksum(data_with_checksum)
print(f"Valid: {verification == 0xFFFF or verification == 0x0000}")
```

## Key Properties

- **Error Detection:** Can detect single-bit errors and some multi-bit errors
- **Commutative:** Order of addition doesn't matter
- **Simple:** Easy to implement in hardware and software
- **Self-Verifying:** Checksum of (data + checksum) equals 0xFFFF or 0x0000

## Used In

- IP (Internet Protocol) headers
- TCP (Transmission Control Protocol) headers
- UDP (User Datagram Protocol) headers
- ICMP (Internet Control Message Protocol) packets