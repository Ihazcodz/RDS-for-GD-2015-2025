# RDS Sender for GD-2015/GD-2025 Transmitter

This project sends RDS (Radio Data System) data over an RS-232 serial connection to a GD-2015/GD-2025 FM transmitter.

It was developed and tested on a Raspberry Pi using a USB-to-RS232 adapter.

## Features

- Sends Program Service (PS) text
- Sends Radio Text (RT)
- Sends raw 9-byte RDS packets over serial
- Maintains the required PS/RT packet cycle
- Includes an optional setup helper
- Runs continuously until stopped

## How It Works

The transmitter expects 9-byte packets in a repeating structure:

- 4 PS packets
- 16 RT packets
- 4 PS packets using an alternate PS variant

The script builds that full cycle and continuously transmits it over the configured serial port.

## Requirements

- Linux machine or Raspberry Pi
- Python 3
- USB-to-RS232 adapter
- GD-2015/GD-2025 FM transmitter
- `pyserial`

Install dependency:

```bash
pip3 install pyserial
```

## Files

- `rds_send.py` - main RDS sender script
- `setup_rds.py` - optional setup helper

## Recommended Setup

Run the setup helper first:

```bash
python3 setup_rds.py
```

The setup helper will:

- Detect available serial ports
- Let you choose the serial port by number
- Configure the baud rate
- Configure the PI code
- Configure the PTY code
- Configure the PS text
- Configure the RT text
- Update `rds_send.py` automatically

## Manual Configuration

You can also edit these values directly in `rds_send.py`:

```python
PORT = "/dev/ttyUSB0"
BAUD = 9600

PI_HEX = "0000"
PTY_HEX = "0008"
PS_TEXT = "My-Radio"
DEFAULT_RT_TEXT = "This is pi's radio station!"
```

## Usage

Run:

```bash
python3 rds_send.py
```

The script will use the configured values in `rds_send.py` and start transmitting continuously.

## Stop

Press:

```text
Ctrl + C
```

## Field Limits

- `PS_TEXT` must be 8 characters or fewer
- `DEFAULT_RT_TEXT` must be 64 characters or fewer
- `PI_HEX` must be exactly 4 characters
- `PTY_HEX` must be exactly 4 hex characters
- Default PTY is `0008`, which is being used as `None`

## Notes

This project is based on observed behavior of the GD-2015/GD-2025 transmitter serial RDS input.

## License

MIT
