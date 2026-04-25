#!/usr/bin/env python3
import re
import glob
import getpass
from pathlib import Path

RDS_FILE = Path("rds_send.py")

DEFAULT_PORT = "/dev/ttyUSB0"
DEFAULT_BAUD = "9600"
DEFAULT_PI_HEX = "0000"
DEFAULT_PTY_HEX = "0008"
DEFAULT_PS_TEXT = "My-Radio"
DEFAULT_RT_TEXT = f"This is {getpass.getuser()}'s radio station!"


def detect_ports():
    ports = []
    for pattern in ["/dev/ttyUSB*", "/dev/ttyACM*", "/dev/serial/by-id/*"]:
        ports.extend(glob.glob(pattern))
    return sorted(set(ports))


def validate_hex4(value):
    return bool(re.fullmatch(r"[0-9A-Fa-f]{4}", value))


def choose_port():
    ports = detect_ports()

    print("\nSerial Port Setup")
    print("-----------------")

    if ports:
        print("Detected serial ports:")

        for index, port in enumerate(ports, start=1):
            print(f"  {index}) {port}")

        print()
        print("Enter the number of the port you want to use.")
        print("Press Enter to accept the recommended port.")
        print("Or type a full custom port path, such as /dev/ttyUSB0.")

        recommended = ports[0]

        while True:
            choice = input(f"\nRecommended port [{recommended}]: ").strip()

            if not choice:
                return recommended

            if choice.isdigit():
                number = int(choice)
                if 1 <= number <= len(ports):
                    return ports[number - 1]

                print("Invalid number. Choose one of the listed port numbers.")
                continue

            if choice.startswith("/dev/"):
                return choice

            print("Invalid entry. Use a listed number or a full /dev/... path.")

    else:
        print("No serial ports were detected.")
        print(f"The default port is {DEFAULT_PORT}.")
        print("Press Enter to accept, or enter a different port path.")

        choice = input(f"\nSerial port [{DEFAULT_PORT}]: ").strip()
        return choice or DEFAULT_PORT


def ask_baud():
    print("\nBaud Rate Setup")
    print("---------------")
    print(f"The default BAUD rate is {DEFAULT_BAUD}.")
    print("Press Enter to accept, or enter a different BAUD rate and press Enter.")

    while True:
        value = input(f"\nBAUD [{DEFAULT_BAUD}]: ").strip() or DEFAULT_BAUD

        if value.isdigit():
            return value

        print("Invalid BAUD rate. Enter numbers only.")


def ask_pi_hex():
    print("\nPI Code Setup")
    print("-------------")
    print(f"The default PI code is {DEFAULT_PI_HEX}.")
    print("Enter exactly 4 characters.")
    print("Press Enter to accept the default, or enter your own PI code.")

    while True:
        value = input(f"\nPI_HEX [{DEFAULT_PI_HEX}]: ").strip() or DEFAULT_PI_HEX
        value = value.upper()

        if validate_hex4(value):
            return value

        print("Invalid PI_HEX. It must be exactly 4 characters, such as 1234.")


def ask_pty_hex():
    print("\nPTY Code Setup")
    print("--------------")
    print(f"The default PTY code is {DEFAULT_PTY_HEX}.")
    print("For now, this script defaults PTY to 0008.")
    print("NOTE: 0008 is the PTY hexidecimal code for 'none', no program type will be displayed.")
    print("Press Enter to accept, or enter a different 4-character hex PTY code.")

    while True:
        value = input(f"\nPTY_HEX [{DEFAULT_PTY_HEX}]: ").strip() or DEFAULT_PTY_HEX
        value = value.upper()

        if validate_hex4(value):
            return value

        print("Invalid PTY_HEX. It must be exactly 4 hex characters, such as 0008.")


def ask_ps_text():
    print("\nPS Text Setup")
    print("-------------")
    print(f'The default PS text is "{DEFAULT_PS_TEXT}".')
    print("PS text must be 8 characters or fewer.")
    print("Press Enter to accept, or enter your own PS text.")

    while True:
        value = input(f"\nPS_TEXT [{DEFAULT_PS_TEXT}]: ").strip() or DEFAULT_PS_TEXT

        if 1 <= len(value) <= 8:
            return value

        print("Invalid PS_TEXT. It must be between 1 and 8 characters.")


def ask_rt_text():
    print("\nRadio Text Setup")
    print("----------------")
    print(f'The default Radio Text is "{DEFAULT_RT_TEXT}".')
    print("Radio Text must be 64 characters or fewer.")
    print("Press Enter to accept, or enter your own Radio Text.")

    while True:
        value = input(f"\nRT_TEXT [{DEFAULT_RT_TEXT}]: ").strip() or DEFAULT_RT_TEXT

        if 1 <= len(value) <= 64:
            return value

        print("Invalid RT_TEXT. It must be between 1 and 64 characters.")


def replace_setting(text, name, value, quote=True):
    if quote:
        replacement = f'{name} = "{value}"'
    else:
        replacement = f"{name} = {value}"

    pattern = rf"^{name}\s*=\s*.*$"
    return re.sub(pattern, replacement, text, flags=re.MULTILINE)


def main():
    print("RDS Sender Setup")
    print("================")

    if not RDS_FILE.exists():
        raise SystemExit("Could not find rds_send.py in the current directory.")

    port = choose_port()
    baud = ask_baud()
    pi_hex = ask_pi_hex()
    pty_hex = ask_pty_hex()
    ps_text = ask_ps_text()
    rt_text = ask_rt_text()

    text = RDS_FILE.read_text()

    text = replace_setting(text, "PORT", port)
    text = replace_setting(text, "BAUD", baud, quote=False)
    text = replace_setting(text, "PI_HEX", pi_hex)
    text = replace_setting(text, "PTY_HEX", pty_hex)
    text = replace_setting(text, "PS_TEXT", ps_text)
    text = replace_setting(text, "DEFAULT_RT_TEXT", rt_text)

    RDS_FILE.write_text(text)

    print("\nSetup Complete")
    print("==============")
    print("Updated rds_send.py with:")
    print(f"  PORT:    {port}")
    print(f"  BAUD:    {baud}")
    print(f"  PI_HEX:  {pi_hex}")
    print(f"  PTY_HEX: {pty_hex}")
    print(f"  PS_TEXT: {ps_text!r}")
    print(f"  RT_TEXT:  {rt_text!r}")


if __name__ == "__main__":
    main()
