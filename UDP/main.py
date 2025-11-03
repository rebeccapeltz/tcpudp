#!/usr/bin/env python3
"""
Network Protocol Demonstration: UDP Error Detection and Handling
This script demonstrates packet loss simulation
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import from parent directory
from checksum import calculate_checksum

import socket
import struct
import random
import time
import threading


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
        sock.settimeout(0.5)

        print(f"\n[UDP Server] Listening on {self.host}:{self.port}")
        print(f"[UDP Server] Expecting {num_packets} packets...")

        received = []
        idle_count = 0
        max_idle = 3  # Stop after 3 consecutive timeouts (1.5 sec of silence)
        
        while len(received) < num_packets and idle_count < max_idle:
            try:
                data, addr = sock.recvfrom(1024)
                idle_count = 0  # Reset idle counter on successful receive
                # for _ in range(num_packets):
                #     data, addr = sock.recvfrom(1024)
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
                idle_count += 1
                print("[UDP Server] Timeout - no more packets")
                continue
            # finally:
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
            print("self.loss_rate: ", self.loss_rate)
            rdn = random.random()
            print("rdn: ", rdn )
            if rdn < self.loss_rate:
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



def run_udp_demo(loss_rate=0.0):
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

def main():
    start_time = time.perf_counter()
    
    ## set test loss_rate here
    run_udp_demo(loss_rate=0.0)

    end_time = time.perf_counter()
    elapsed_time = end_time - start_time

    print(f"[UDP Demo] Total elapsed time: {elapsed_time:.4f} seconds")

if __name__ == "__main__":
    main()