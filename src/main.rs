use std::{io::Read, iter::FromFn};

use etherparse::{LenSource, PacketBuilder, SlicedPacket, err::ip};
use tun_rs::{DeviceBuilder, SyncDevice};

fn main() {
    let dev = DeviceBuilder::new()
        .name("utun7")
        .ipv4("10.0.0.12", 24, None)
        .mtu(1400)
        .build_sync()
        .unwrap();
    let mut buf = [0; 65535];
    loop {
        dev.recv(&mut buf).unwrap();

        match SlicedPacket::from_ip(&buf) {
            Err(value) => println!("Err {:?}", value),
            Ok(value) => match value.net {
                Some(val) => match val {
                    etherparse::NetSlice::Ipv4(ipv4_slice) => {
                        let destination_addr = ipv4_slice.header().destination();
                        let source_addr = ipv4_slice.header().source();

                        match ipv4_slice.payload().ip_number.0 {
                            6 => tcp_packet(&buf,&dev,destination_addr, source_addr),
                            17 => udp_packet(&buf, &dev, destination_addr, source_addr),
                            _ => todo!(),
                        }
                    }
                    _ => todo!(),
                },
                None => todo!(),
            },
        }
    }
}

fn tcp_packet(buf: [u8; 65535], dev: &SyncDevice, destination_addr: [u8; 4], source_addr: [u8; 4]) {
    todo!()
}

#[derive(Debug)]
struct UdpHeader {
    source_port: u16,
    destination_port: u16,
    length: u16,
    checksum: u16,
}

impl From<&[u8]> for UdpHeader {
    fn from(value: &[u8]) -> Self {
        Self {
            source_port: u16::from_be_bytes(value[0..2].try_into().unwrap()),
            destination_port: u16::from_be_bytes(value[2..4].try_into().unwrap()),
            length: u16::from_be_bytes(value[4..6].try_into().unwrap()),
            checksum: u16::from_be_bytes(value[6..8].try_into().unwrap()),
        }
    }
}

#[derive(Debug)]
struct UdpPacket {
    header: UdpHeader,
    data: std::vec::Vec<u8>,
}

impl From<&[u8]> for UdpPacket {
    fn from(value: &[u8]) -> Self {
        let header = UdpHeader::from(value);

        let data = Vec::from(&value[8..header.length as usize]);

        Self {
            header: UdpHeader::from(value),
            data,
        }
    }
}

fn send_udp(header: &UdpHeader, dev: &SyncDevice, source_addr: [u8; 4], destination_addr: [u8; 4]) {
    let builder = PacketBuilder::ipv4(destination_addr, source_addr, 20)
        .udp(header.destination_port, header.source_port);

    let string_payload = String::from("Hello from Rust");

    let payload = string_payload.as_bytes();

    let mut result = Vec::<u8>::with_capacity(builder.size(payload.len()));
    builder.write(&mut result, &payload).unwrap();

    let _ = dev.send(&result);
}

fn udp_packet(
    buf: &[u8; 65535],
    dev: &SyncDevice,
    destination_addr: [u8; 4],
    source_addr: [u8; 4],
) {
    let ihl = (buf[0] & 0x0F) as usize * 4;

    let udp_packet = &buf[ihl..];

    let packet = UdpPacket::from(udp_packet);

    dbg!(&packet);

    if let Ok(content) = String::from_utf8(packet.data.clone()) {
        println!("Payload (ASCII): {}", content);
    } else {
        println!("Payload (hex): {:x?}", packet.data);
    }

    send_udp(&packet.header, dev, source_addr, destination_addr);
}
