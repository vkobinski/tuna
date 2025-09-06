import socket
import time

def send_udp_packet(host, port, message):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        sock.sendto(message.encode(), (host, port))
        print(f"Sent UDP packet to {host}:{port} - Message: {message}")
        
        sock.close()
        return True
    except Exception as e:
        print(f"Error sending UDP packet to {host}:{port} - {e}")
        return False

def main():
    ipv4_host = "10.0.0.12"
    port = 8080  
    
    message = "Hello from Python UDP sender!"
    
    print("Sending UDP packets to TUN interface...")
    print(f"IPv4 target: {ipv4_host}:{port}")
    print("-" * 50)
    
    send_udp_packet(ipv4_host, port, message)
    
    print("-" * 50)
    print("UDP packets sent successfully!")
    print("Check your Rust TUN interface for received packets.")

if __name__ == "__main__":
    main()
