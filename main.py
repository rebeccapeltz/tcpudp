#!/usr/bin/env python3
"""
Network Protocol Demonstration: TCP/IP/UDP Error Detection and Handling
This script demonstrates various network concepts including checksums,
packet loss simulation, and protocol comparison.
"""

import socket
import struct
import random
import time
import threading
from typing import Tuple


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


# ============================================================================
# UDP DEMONSTRATION - Unreliable Transport
# ============================================================================

class UDPDemo:
    """Demonstrate UDP characteristics: fast but unreliable"""

    def __init__(self, host='127.0.0.1', port=9999, loss_rate=0.0):
        self.host = host
        self.port = port
        self.loss_rate = loss_rate  # Probability of packet loss (0.0 to 1.0)

    def server(self, num_packets=10):
        """UDP server that receives packets"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((self.host, self.port))
        sock.settimeout(5.0)

        print(f"\n[UDP Server] Listening on {self.host}:{self.port}")
        print(f"[UDP Server] Expecting {num_packets} packets...")

        received = []
        try:
            for _ in range(num_packets):
                data, addr = sock.recvfrom(1024)
                seq_num = struct.unpack('!I', data[:4])[0]
                checksum = struct.unpack('!H', data[4:6])[0]
                payload = data[6:]

                # Verify checksum
                calc_checksum = calculate_checksum(data[:4] + payload)
                valid = (checksum == calc_checksum)

                received.append(seq_num)
                print(f"[UDP Server] Received packet #{seq_num} "
                      f"({'VALID' if valid else 'CORRUPTED'})")

        except socket.timeout:
            print("[UDP Server] Timeout - no more packets")
        finally:
            sock.close()

        # Check for lost packets
        missing = set(range(num_packets)) - set(received)
        print(f"\n[UDP Server] Received {len(received)}/{num_packets} packets")
        if missing:
            print(f"[UDP Server] Lost packets: {sorted(missing)}")

    def client(self, num_packets=10):
        """UDP client that sends packets"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        print(f"\n[UDP Client] Sending {num_packets} packets to {self.host}:{self.port}")
        print(f"[UDP Client] Simulated packet loss rate: {self.loss_rate * 100:.1f}%")

        sent_count = 0
        for i in range(num_packets):
            # Simulate packet loss
            if random.random() < self.loss_rate:
                print(f"[UDP Client] Packet #{i} LOST (simulated)")
                continue

            # Create packet: sequence_number(4) + checksum(2) + payload
            seq_bytes = struct.pack('!I', i)
            payload = f"UDP packet {i}".encode()
            checksum = calculate_checksum(seq_bytes + payload)
            packet = seq_bytes + struct.pack('!H', checksum) + payload

            sock.sendto(packet, (self.host, self.port))
            sent_count += 1
            print(f"[UDP Client] Sent packet #{i}")
            time.sleep(0.1)

        sock.close()
        print(f"\n[UDP Client] Sent {sent_count}/{num_packets} packets")


# ============================================================================
# TCP DEMONSTRATION - Reliable Transport
# ============================================================================

class TCPDemo:
    """Demonstrate TCP characteristics: reliable but slower"""

    def __init__(self, host='127.0.0.1', port=9998):
        self.host = host
        self.port = port

    def server(self, num_packets=10):
        """TCP server that receives packets"""
        server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind((self.host, self.port))
        server_sock.listen(1)

        print(f"\n[TCP Server] Listening on {self.host}:{self.port}")

        conn, addr = server_sock.accept()
        print(f"[TCP Server] Connection established from {addr}")

        received = []
        for _ in range(num_packets):
            data = conn.recv(1024)
            if not data:
                break

            seq_num = struct.unpack('!I', data[:4])[0]
            checksum = struct.unpack('!H', data[4:6])[0]
            payload = data[6:]

            # Verify checksum
            calc_checksum = calculate_checksum(data[:4] + payload)
            valid = (checksum == calc_checksum)

            received.append(seq_num)
            print(f"[TCP Server] Received packet #{seq_num} "
                  f"({'VALID' if valid else 'CORRUPTED'})")

            # Send acknowledgment
            ack = struct.pack('!I', seq_num)
            conn.send(ack)

        conn.close()
        server_sock.close()

        print(f"\n[TCP Server] Received {len(received)}/{num_packets} packets")
        print("[TCP Server] All packets delivered in order (TCP guarantee)")

    def client(self, num_packets=10):
        """TCP client that sends packets"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Wait a moment for server to start
        time.sleep(0.5)

        print(f"\n[TCP Client] Connecting to {self.host}:{self.port}")
        sock.connect((self.host, self.port))
        print("[TCP Client] Connection established (3-way handshake complete)")

        for i in range(num_packets):
            # Create packet
            seq_bytes = struct.pack('!I', i)
            payload = f"TCP packet {i}".encode()
            checksum = calculate_checksum(seq_bytes + payload)
            packet = seq_bytes + struct.pack('!H', checksum) + payload

            sock.send(packet)
            print(f"[TCP Client] Sent packet #{i}")

            # Wait for ACK
            ack_data = sock.recv(4)
            ack_num = struct.unpack('!I', ack_data)[0]
            print(f"[TCP Client] Received ACK for packet #{ack_num}")

            time.sleep(0.1)

        sock.close()
        print(f"\n[TCP Client] All {num_packets} packets acknowledged")


# ============================================================================
# MAIN DEMONSTRATION
# ============================================================================

def run_udp_demo(loss_rate=0.2):
    """Run UDP demonstration with simulated packet loss"""
    print("\n" + "=" * 70)
    print("UDP DEMONSTRATION - Unreliable but Fast")
    print("=" * 70)

    demo = UDPDemo(loss_rate=loss_rate)

    # Start server in background thread
    server_thread = threading.Thread(target=demo.server, args=(10,))
    server_thread.start()

    time.sleep(0.5)  # Give server time to start

    # Run client
    demo.client(10)

    server_thread.join()


def run_tcp_demo():
    """Run TCP demonstration showing reliability"""
    print("\n" + "=" * 70)
    print("TCP DEMONSTRATION - Reliable and Ordered")
    print("=" * 70)

    demo = TCPDemo()

    # Start server in background thread
    server_thread = threading.Thread(target=demo.server, args=(10,))
    server_thread.start()

    # Run client
    demo.client(10)

    server_thread.join()


def main():
    """Run all demonstrations"""
    print("\n" + "#" * 70)
    print("# NETWORK PROTOCOL DEMONSTRATION")
    print("# TCP/IP/UDP Error Detection and Handling")
    print("#" * 70)

    # Demo 1: Checksum calculation
    demo_checksum()

    # Demo 2: UDP with packet loss
    run_udp_demo(loss_rate=0.3)

    # Demo 3: TCP reliability
    run_tcp_demo()

    print("\n" + "=" * 70)
    print("KEY OBSERVATIONS:")
    print("=" * 70)
    print("1. Checksums detect data corruption but not packet loss")
    print("2. UDP is fast but may lose or reorder packets")
    print("3. TCP guarantees delivery and ordering through ACKs and retransmission")
    print("4. TCP has higher overhead (handshake, ACKs) but provides reliability")
    print("=" * 70)


if __name__ == "__main__":
    main()

# Generated by Claude.io