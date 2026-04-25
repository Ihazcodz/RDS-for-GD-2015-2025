#!/usr/bin/env python3
import serial
import time
from typing import List

PORT = "/dev/serial/by-id/usb-1a86_USB2.0-Ser_-if00-port0"
BAUD = 9600

PI_HEX = "0000"
PTY_HEX = "0008"
PTY_LABEL = "None"
PS_TEXT = "My-Radio"
DEFAULT_RT_TEXT = "This is pi's radio station!"

PS_VARIANT_A = (0x00, 0x00)
PS_VARIANT_B = (0x2E, 0x63)

PACKET_DELAY = 0.5


def parse_hex_word(word_text: str) -> bytes:
    word_text = word_text.strip().replace(" ", "").upper()
    if len(word_text) != 4:
        raise ValueError("Value must be exactly 4 hex digits")
    return bytes.fromhex(word_text)


def normalize_ps(ps_text: str) -> str:
    return ps_text[:8].ljust(8)


def normalize_rt(rt_text: str) -> str:
    return rt_text[:64].ljust(64)


def make_ps_packets(pi_bytes: bytes, pty_bytes: bytes, ps_text: str, prefix: tuple[int, int]) -> List[bytes]:
    ps_text = normalize_ps(ps_text)
    packets = []

    for i in range(4):
        pair = ps_text[i * 2:(i * 2) + 2].encode("ascii", errors="replace")
        packets.append(bytes([
            pi_bytes[0], pi_bytes[1],
            pty_bytes[0], pty_bytes[1] + i,
            prefix[0], prefix[1],
            pair[0], pair[1],
            0x0A,
        ]))
    return packets


def make_rt_packets(pi_bytes: bytes, rt_text: str) -> List[bytes]:
    rt_text = normalize_rt(rt_text)
    packets = []

    for i in range(16):
        chunk = rt_text[i * 4:(i * 4) + 4].encode("ascii", errors="replace")
        packets.append(bytes([
            pi_bytes[0], pi_bytes[1],
            0x20, 0x20 + i,
            chunk[0], chunk[1], chunk[2], chunk[3],
            0x0A,
        ]))
    return packets


def build_cycle(pi_bytes: bytes, pty_bytes: bytes, ps_text: str, rt_text: str) -> List[bytes]:
    packets = []
    packets.extend(make_ps_packets(pi_bytes, pty_bytes, ps_text, PS_VARIANT_A))
    packets.extend(make_rt_packets(pi_bytes, rt_text))
    packets.extend(make_ps_packets(pi_bytes, pty_bytes, ps_text, PS_VARIANT_B))
    return packets


def main() -> None:
    print("RDS Sender")
    print("----------")

    rt_input = DEFAULT_RT_TEXT

    pi_bytes = parse_hex_word(PI_HEX)
    pty_bytes = parse_hex_word(PTY_HEX)
    packets = build_cycle(pi_bytes, pty_bytes, PS_TEXT, rt_input)

    print("\nUsing:")
    print(f"  PI: {PI_HEX}")
    print(f"  PTY: {PTY_HEX} ({PTY_LABEL})")
    print(f"  PS: {normalize_ps(PS_TEXT)!r}")
    print(f"  RT: {normalize_rt(rt_input).rstrip()!r}")
    print(f"  Port: {PORT}")
    print(f"  Baud: {BAUD}")
    print("\nPress Ctrl+C to stop.\n")

    try:
        with serial.Serial(PORT, BAUD, timeout=1) as ser:
            while True:
                for pkt in packets:
                    ser.write(pkt)
                    ser.flush()
                    time.sleep(PACKET_DELAY)
    except KeyboardInterrupt:
        print("\nStopped cleanly.")


if __name__ == "__main__":
    main()
