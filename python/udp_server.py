import socket
import threading
import time
import signal
import sys

class UDPServer:
    def __init__(self, host='0.0.0.0', port=8080, ipv6=False):
        self.host = host
        self.port = port
        self.ipv6 = ipv6
        self.running = False
        self.socket = None
        
        self.ipv4_host = "10.0.0.13" 
        self.target_port = 8080
        
    def start(self):
        try:
            if self.ipv6:
                self.socket = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
                self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
            else:
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            self.socket.bind((self.host, self.port))
            
            self.running = True
            print(f"UDP Server started on {self.host}:{self.port}")
            print(f"Listening for {'IPv4/IPv6' if self.ipv6 else 'IPv4'} packets...")
            print("Press Ctrl+C to stop the server")
            print("Press 'P' to send a packet to "
                  f"{self.ipv4_host}:{self.target_port}")
            print("-" * 50)
            
            threading.Thread(target=self.listen_for_input, daemon=True).start()
            
            self.listen()
            
        except Exception as e:
            print(f"Error starting UDP server: {e}")
            self.stop()
    
    def listen(self):
        while self.running:
            try:
                self.socket.settimeout(1.0)
                
                data, addr = self.socket.recvfrom(1024)
                
                self.handle_packet(data, addr)
                
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print(f"Error receiving data: {e}")
                break
    
    def handle_packet(self, data, addr):
        try:
            message = data.decode('utf-8')
            
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            
            print(f"[{timestamp}] Received from {addr[0]}:{addr[1]}")
            print(f"  Data length: {len(data)} bytes")
            print(f"  Message: {message}")
            print(f"  Raw bytes: {data.hex()}")
            print("-" * 30)
            
            #ack_message = f"ACK: Received '{message}' at {timestamp}"
            #self.socket.sendto(ack_message.encode('utf-8'), addr)
            
        except UnicodeDecodeError:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Received from {addr[0]}:{addr[1]}")
            print(f"  Data length: {len(data)} bytes")
            print(f"  Raw bytes (non-UTF8): {data.hex()}")
            print("-" * 30)
        except Exception as e:
            print(f"Error handling packet from {addr}: {e}")
    
    def listen_for_input(self):
        while self.running:
            key = sys.stdin.read(1)  
            if key.lower() == "p":
                self.send_packet()
    
    def send_packet(self):
        try:
            message = f"Hello from UDPServer at {time.strftime('%H:%M:%S')}"
            self.socket.sendto(message.encode('utf-8'),
                               (self.ipv4_host, self.target_port))
            print(f"[INFO] Sent packet to {self.ipv4_host}:{self.target_port}")
        except Exception as e:
            print(f"Error sending packet: {e}")
    
    def stop(self):
        self.running = False
        if self.socket:
            self.socket.close()
        print("\nUDP Server stopped.")

def signal_handler(sig, frame):
    print("\nShutting down server...")
    if 'server' in globals():
        server.stop()
    sys.exit(0)

def main():
    signal.signal(signal.SIGINT, signal_handler)
    
    global server
    server = UDPServer(
        host='0.0.0.0',  
        port=8080,       
        ipv6=False       
    )
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.stop()

if __name__ == "__main__":
    main()
