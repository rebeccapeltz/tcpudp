# ============================================================================
# CHECKSUM DEMONSTRATIONS
# ============================================================================

def calculate_checksum(data: bytes) -> int:
    '''
    Calculate Internet checksum (16-bit one's complement)
    Used by IP, TCP, and UDP protocols
    See checksum_algorithm.md for detailed explanation
    '''
 # Initialize sum to 0
    checksum = 0
    
    # Process data in 16-bit (2-byte) chunks
    # Loop through pairs of bytes
    for i in range(0, len(data), 2):
        # If we have at least 2 bytes remaining
        if i + 1 < len(data):
            # Combine two bytes into a 16-bit word (big-endian)
            # First byte is high-order, second byte is low-order
            word = (data[i] << 8) + data[i + 1]
        else:
            # Odd number of bytes: pad last byte with 0
            word = data[i] << 8
        
        # Add the 16-bit word to the running sum
        checksum += word
    
    # Handle carry bits: fold 32-bit sum to 16 bits
    # Keep adding the carry (upper 16 bits) to lower 16 bits
    # until no carry remains
    while checksum >> 16:
        # Add high-order 16 bits to low-order 16 bits
        checksum = (checksum & 0xFFFF) + (checksum >> 16)
    
    # Take one's complement: invert all bits
    # 0xFFFF XOR checksum flips all 16 bits
    checksum = ~checksum & 0xFFFF
    
    return checksum

def verify_checksum(data: bytes, received_checksum: int) -> bool:
    """Verify if received checksum matches calculated checksum"""
    calculated = calculate_checksum(data)
    return calculated == received_checksum


def demo_checksum():
    """Demonstrate checksum calculation and error detection"""
    print("\n" + "=" * 70)
    print("CHECKSUM DEMONSTRATION")
    print("=" * 70)

    # Original data
    data = b"Hello, Network!"
    checksum = calculate_checksum(data)
    print(f"Original data: {data.decode()}")
    print("type: ",type(checksum))
    print(f"Checksum: 0x{checksum:04X} ({checksum})")
    print(f"Verification: {verify_checksum(data, checksum)}")

    # Simulate single bit flip (error)
    corrupted = bytearray(data)
    corrupted[0] ^= 0x01  # Flip one bit
    print(f"\nCorrupted data: {bytes(corrupted).decode()}")
    print(f"Original checksum still valid? {verify_checksum(bytes(corrupted), checksum)}")

    # Calculate new checksum for corrupted data
    new_checksum = calculate_checksum(bytes(corrupted))
    print(f"New checksum: 0x{new_checksum:04X} ({new_checksum})")
    print(f"Checksums differ: {checksum != new_checksum}")



if __name__ == "__main__":
    demo_checksum()