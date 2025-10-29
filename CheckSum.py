# ============================================================================
# CHECKSUM DEMONSTRATIONS
# ============================================================================

def calculate_checksum(data: bytes) -> int:
    """
    Calculate Internet checksum (16-bit one's complement)
    Used by IP, TCP, and UDP protocols
    """
    # Pad data to even length
    if len(data) % 2 == 1:
        data += b'\x00'

    # Sum all 16-bit words
    checksum = 0
    for i in range(0, len(data), 2):
        word = (data[i] << 8) + data[i + 1]
        checksum += word
        # Handle overflow by adding carry bits
        checksum = (checksum & 0xFFFF) + (checksum >> 16)

    # One's complement
    return ~checksum & 0xFFFF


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