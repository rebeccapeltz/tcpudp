# Network Stack Lecture: TCP/IP/UDP

## 1. Introduction to the Network Stack

The network stack is a layered architecture that enables communication between computers. We'll focus on the Internet Protocol Suite, commonly known as TCP/IP.

### The Four-Layer Model
1. **Application Layer** (HTTP, FTP, DNS, SSH)
2. **Transport Layer** (TCP, UDP)
3. **Internet Layer** (IP, ICMP)
4. **Link Layer** (Ethernet, Wi-Fi)

## 2. Internet Protocol (IP)

IP is responsible for addressing and routing packets across networks.

### Key Concepts
- **IP Addresses**: Unique identifiers for devices (IPv4: 192.168.1.1, IPv6: 2001:0db8::1)
- **Packets**: Data is broken into packets with headers containing source/destination addresses
- **Routing**: Packets may take different paths to reach their destination
- **Best Effort Delivery**: IP doesn't guarantee delivery, ordering, or integrity

### IP Header Components
- Source and destination addresses
- Time to Live (TTL)
- Protocol field (indicates TCP, UDP, etc.)
- Checksum for header integrity

## 3. User Datagram Protocol (UDP)

UDP is a connectionless, lightweight transport protocol.

### Characteristics
- **Connectionless**: No handshake before sending data
- **Unreliable**: No guarantee of delivery or ordering
- **Fast**: Minimal overhead, low latency
- **No congestion control**: Sends data at application's pace

### UDP Use Cases
- **DNS queries**: Quick, single packet exchanges
- **Video streaming**: Speed matters more than perfect delivery
- **Online gaming**: Real-time updates where old data is irrelevant
- **VoIP**: Voice calls need speed over reliability

### UDP Header (8 bytes)
- Source port (2 bytes)
- Destination port (2 bytes)
- Length (2 bytes)
- Checksum (2 bytes) - optional in IPv4, mandatory in IPv6

## 4. Transmission Control Protocol (TCP)

TCP is a connection-oriented, reliable transport protocol.

### Characteristics
- **Connection-oriented**: Three-way handshake establishes connection
- **Reliable**: Guarantees delivery through acknowledgments
- **Ordered**: Data arrives in the order it was sent
- **Flow control**: Prevents overwhelming the receiver
- **Congestion control**: Adapts to network conditions

### TCP Three-Way Handshake
1. **SYN**: Client sends synchronization request
2. **SYN-ACK**: Server acknowledges and sends its own SYN
3. **ACK**: Client acknowledges, connection established

### TCP Use Cases
- **Web browsing** (HTTP/HTTPS)
- **Email** (SMTP, IMAP)
- **File transfers** (FTP, SFTP)
- **Remote access** (SSH)

### TCP Header (20-60 bytes)
- Source and destination ports
- Sequence number (for ordering)
- Acknowledgment number
- Flags (SYN, ACK, FIN, RST, PSH, URG)
- Window size (for flow control)
- Checksum
- Options (variable length)

## 5. Error Detection and Handling

### Checksums
Both TCP and UDP use checksums to detect corrupted data.

**How it works**:
1. Sender calculates checksum from header and data
2. Checksum is included in the packet
3. Receiver recalculates checksum
4. If checksums don't match, data is corrupted

**Limitation**: Checksums can miss certain error patterns (not cryptographically secure)

### TCP Error Handling Mechanisms

#### 1. Acknowledgments (ACKs)
- Receiver sends ACK for each received segment
- ACK number indicates next expected byte
- Missing ACK signals lost packet

#### 2. Retransmission
- If ACK not received within timeout, sender retransmits
- **Timeout**: Based on Round-Trip Time (RTT) estimates
- **Fast Retransmit**: Three duplicate ACKs trigger immediate retransmission

#### 3. Sequence Numbers
- Every byte has a sequence number
- Enables detection of lost, duplicated, or out-of-order packets
- Receiver can reorder segments correctly

#### 4. Duplicate Detection
- Sequence numbers identify duplicate packets
- Duplicates are discarded, ACK still sent

### UDP Error Handling
- **Limited**: Only checksum for error detection
- **Application responsibility**: App must implement reliability if needed
- **Dropped packets**: No notification to sender
- **No retransmission**: Application must handle this

## 6. Comparison: TCP vs UDP

| Feature | TCP | UDP |
|---------|-----|-----|
| Connection | Connection-oriented | Connectionless |
| Reliability | Guaranteed delivery | Best effort |
| Ordering | Maintains order | No ordering |
| Speed | Slower (overhead) | Faster |
| Header size | 20-60 bytes | 8 bytes |
| Error recovery | Automatic retransmission | None |
| Flow control | Yes | No |
| Congestion control | Yes | No |
| Use cases | Web, email, file transfer | Streaming, gaming, DNS |

## 7. Demo Ideas for Class

### Basic Demonstrations
1. **Packet capture with Wireshark**: Show real TCP handshake and UDP packets
2. **Simulate packet loss**: Demonstrate TCP recovery vs UDP behavior
3. **Checksum calculation**: Walk through manual checksum computation
4. **Network latency**: Use ping to show RTT variations

### Interactive Exercises
1. Build simple client-server apps (one TCP, one UDP)
2. Introduce artificial errors and show detection
3. Compare performance under different network conditions
4. Visualize TCP sliding window and congestion control

## 8. Key Takeaways

- **IP** provides addressing and routing but no reliability guarantees
- **UDP** is fast and lightweight but unreliable - good for real-time applications
- **TCP** guarantees reliable, ordered delivery at the cost of complexity and overhead
- **Error detection** uses checksums; TCP adds acknowledgments and retransmission
- **Protocol choice** depends on application requirements: reliability vs speed

## 9. Further Topics to Explore

- TCP congestion control algorithms (Tahoe, Reno, CUBIC, BBR)
- IPv6 and its improvements over IPv4
- QUIC protocol (UDP-based with TCP-like reliability)
- Network Address Translation (NAT) and its impact on protocols
- Quality of Service (QoS) and traffic shaping

#### Generated by Claude.io.