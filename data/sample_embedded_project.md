# CSE322 / CSE411s: Home Appliances Control (TM4C123GH6PM)

## Project Overview
A Bluetooth-controlled home appliances system using the **TM4C123GH6PM LaunchPad** (16 MHz) and an **HC-05** module at **9600 baud (8N1)**.
- Controls a **220 V lamp** via a relay wired in **parallel** with the manual wall switch (so the wall switch keeps working even when the relay is OFF).
- Controls a **220 V power plug** via a relay wired in **series** with the live wire (zero power when OFF).
- Reads a **magnetic door reed switch** on `PA4` with internal pull-up resistor (`PUR`) and **50 ms software debouncing**.
- Reads room temperature every **1 second** from an **LM35** sensor (`10 mV/°C`) on `PE3` (`AIN0`) via **12-bit ADC0 Sequencer 3** with **16-sample averaging** and triggers an alarm when temperature exceeds the user's limit.
- Powered with an **external 5 V (>= 1 A) supply** for relays, HC-05, and LM35, with **shared GND** connected to the LaunchPad GND.

## Pin Mapping
| TM4C Pin | Connected To | Mode | Notes |
| --- | --- | --- | --- |
| `PA2` | Lamp Relay IN | Digital Output | Active-LOW (`0`=ON, `1`=OFF). Parallel with manual switch. |
| `PA3` | Plug Relay IN | Digital Output | Active-LOW (`0`=ON, `1`=OFF). Series with live wire. |
| `PA4` | Magnetic Door Switch | Digital Input + PUR | Other wire to GND. Closed=`0` (LOW), Open=`1` (HIGH). |
| `PE3 (AIN0)` | LM35 OUT | Analog Input (ADC0) | 10 mV/°C read by 12-bit ADC0 Sequencer 3. |
| `PB0` | HC-05 TXD | UART1 RX (U1Rx) | Crossed connection, 9600 8N1. |
| `PB1` | HC-05 RXD | UART1 TX (U1Tx) | Crossed connection, 9600 8N1. |

## Core Functions in `main.c`
- `init_hardware()`: Enables clocks for Ports A, B, E (`RCGCGPIO |= 0x13`), UART1, and ADC0. Waits on `SYSCTL_PR*` ready flags to avoid Bus Faults. Calls `set_lamp(0)` and `set_plug(0)` immediately so active-LOW relays stay OFF at power-up.
- `uart_putc()` / `uart_puts()`: Polls `UART1_FR_R & 0x20` (TX FIFO Full) before writing so outgoing bytes are never overwritten.
- `set_lamp()` / `set_plug()`: Stores logical state (`0`/`1`) and sets/clears bit 2 (`0x04`) or bit 3 (`0x08`) on Port A using `#define RELAY_ACTIVE_LOW 1`.
- `read_door_open()`: Reads `PA4` (`0x10`). Returns `1` when open (pull-up pulls HIGH) and `0` when closed (magnet pulls LOW).
- `read_temp_x10()`: Takes 16 ADC0 readings on `PE3`, averages them, and calculates `(avg_adc * 3300) / 4096`. Because LM35 outputs `10 mV/°C`, mV equals `°C * 10` directly (e.g., `275` = `27.5 °C`) using pure integer math (no float).
- `send_temp()`: Formats `TEMP:%d.%d\n` using `temp_x10 / 10` and `temp_x10 % 10`.
- `update_alarm()`: Compares `temp_x10 > temp_limit * 10` and transmits `ALARM:1` or `ALARM:0` only on state change (prevents spamming every second).
- `handle_command()`: Matches ASCII lines (`LAMP:0/1`, `PLUG:0/1`, `LIMIT:<val>`, `STATUS?`). Strips `\r` for CRLF safety and bounds `rx_idx < sizeof(rx_buf) - 1` to avoid buffer overflow. `LIMIT:` calls `update_alarm()` immediately.
- `main()`: Initializes hardware and runs a non-blocking `while (1)` loop polling UART1 RX and a 1 ms SysTick counter (`RELOAD = 16000 - 1`, `CTRL = 0x05`, poll bit 16 `0x10000`). Triggers door check every 50 ms and temperature read every 1000 ms.

## Key Register Values & Magic Numbers
- `SYSCTL_RCGCGPIO_R |= 0x13`: Binary `0001 0011` enables Port A (bit 0), Port B (bit 1), Port E (bit 4).
- `UART1_IBRD_R = 104`, `UART1_FBRD_R = 11`: At 16 MHz and 9600 baud, `BRD = 16,000,000 / (16 * 9600) = 104.1667`. Integer part = `104`, fractional part = `round(0.1667 * 64) = 11`.
- `PA2 = 0x04`, `PA3 = 0x08`, `PA4 = 0x10`, outputs = `0x0C`, all three = `0x1C`.
- `NVIC_ST_RELOAD_R = 16000 - 1`: 16,000 cycles at 16 MHz = 1 ms tick (`-1` because SysTick counts down to 0).
- `NVIC_ST_CTRL_R = 0x05`: ENABLE (bit 0) + System Clock (bit 2), polling mode (no interrupt).
- `0x10000`: Bit 16 `COUNT` flag in `NVIC_ST_CTRL_R`, turns `1` every 1 ms.
- `0x20`: Bit 5 `TXFF` (TX FIFO Full) in `UART1_FR_R`.
- `(avg_adc * 3300) / 4096`: Converts 12-bit ADC reading (0–4095) with 3.3 V reference to mV, which equals `°C * 10` for LM35 (`10 mV/°C`).
