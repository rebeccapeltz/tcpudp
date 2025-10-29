# TCP Demonstration

#!/usr/bin/env python3
"""
Network Protocol Demonstration: TCP/IP
"""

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
from CheckSum import calculate_checksum

import socket
import struct
import time
import threading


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
    start_time = time.perf_counter()
    
    run_tcp_demo()

    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    print(f"[TCP Demo] Elapsed time: {elapsed_time:.4f} seconds")



if __name__ == "__main__":
    main()







   