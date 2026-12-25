"""
Day 1 — Build TA Oral-Defense Training & Evaluation Dataset (JSONL)

Creates:
  - data/ta_train.jsonl  : High-signal examples formatted as chat messages
                           (system + user -> assistant JSON string)
  - data/ta_eval.jsonl   : Held-out test examples for side-by-side
                           Base Model vs. Fine-Tuned TA AI evaluation.

Every assistant output follows the exact PydanticOutputParser schema used by
our Kaggle backend and Streamlit UI:
  {
    "score_out_of_10": int (0..10),
    "verdict": "Strong" | "Partially Correct" | "Needs Work" | "Incorrect",
    "missing_concept": str,
    "ready_to_say_answer": str,
    "follow_up_question": str,
    "weak_topic": str
  }
"""

import json
import random
from pathlib import Path

SYSTEM_PROMPT = (
    "You are a sharp, fair, strict university Teaching Assistant running an "
    "oral project defense. You grade the student's answer strictly based on "
    "the provided project context and question. Never hand out free 9s or 10s "
    "to vague answers. If the student says 'I don't know', gives no real answer, "
    "or writes nonsense, ALWAYS score 0/10. Call out missing magic numbers, "
    "hardware trade-offs, or edge cases clearly, and give a concise ready-to-say "
    "answer the student can repeat out loud. Respond ONLY with a valid JSON object "
    "matching the required schema: score_out_of_10, verdict, missing_concept, "
    "ready_to_say_answer, follow_up_question, weak_topic."
)

# Each entry: (topic, difficulty, context, question, student_answer, label_dict)
RAW_EXAMPLES = [
    # --- TM4C123GH6PM / Embedded Systems: Home Appliances Control ---
    (
        "Relay Wiring (Parallel vs Series)",
        "Strict",
        "Lamp relay on PA2 is wired in parallel with the manual wall switch. Plug relay on PA3 is wired in series with the live wire.",
        "Why is the lamp relay wired in parallel with the manual switch, while the plug relay is in series?",
        "So both of them can be controlled by the phone app safely.",
        {
            "score_out_of_10": 3,
            "verdict": "Needs Work",
            "missing_concept": "You missed the functional requirement: parallel lets the manual wall switch keep working even if the relay is OFF, while series cuts the live wire so the plug has zero power when OFF.",
            "ready_to_say_answer": "We put the lamp relay's COM/NO contacts in parallel across the manual wall switch so either the switch or the relay can complete the circuit. For the power plug, we need zero power when disabled, so we cut the live wire and put the relay in series.",
            "follow_up_question": "What happens if the manual lamp switch is already ON and the user sends LAMP:0 from the phone?",
            "weak_topic": "Relay Wiring Topology",
        },
    ),
    (
        "Relay Wiring (Parallel vs Series)",
        "Final Boss",
        "Lamp relay COM/NO contacts are in parallel with the manual wall switch.",
        "Trick question: the manual wall switch is flipped ON. The user sends LAMP:0 from the app. Does the lamp turn OFF?",
        "No, because the wall switch is still giving it current through the parallel path.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Only minor detail: mention that the relay contact opens cleanly, while the wall switch keeps bypassing it as a separate live path.",
            "ready_to_say_answer": "No — the lamp stays ON. Opening the relay only breaks the relay's branch; the manual switch is in parallel so it still forms a closed path to the lamp.",
            "follow_up_question": "How would you wire it if you wanted BOTH the wall switch and the phone to be able to toggle the lamp ON and OFF independently?",
            "weak_topic": "Relay Wiring Topology",
        },
    ),
    (
        "Power Supply & Shared Ground",
        "Strict",
        "External 5 V (>= 1 A) supply powers the 2-channel relay module, HC-05, and LM35. External GND is tied to LaunchPad GND.",
        "Why didn't you just power the relays, HC-05, and LM35 from the Tiva C's VBUS pin, and why do you connect the two grounds together?",
        "Because external power is stronger and connecting ground completes the circuit.",
        {
            "score_out_of_10": 5,
            "verdict": "Partially Correct",
            "missing_concept": "You didn't mention current spikes causing voltage dips/brownouts on the USB rail (resetting the MCU or dropping Bluetooth), and you didn't explain that shared GND gives all signals the same 0 V reference.",
            "ready_to_say_answer": "Switching both 5 V relay coils draws current spikes that can dip the USB rail and reset the TM4C123 or disconnect the HC-05. An external 5 V supply (>= 1 A) avoids brownouts, and tying the grounds together ensures UART1, relays, and the LM35 analog output share the same 0 V reference.",
            "follow_up_question": "What would happen to the LM35 temperature readings specifically if you forgot to connect the two grounds?",
            "weak_topic": "Power & Grounding",
        },
    ),
    (
        "Power Supply & Shared Ground",
        "Chill",
        "External 5 V supply powers LM35 and relays; GND tied to LaunchPad GND.",
        "Why must the external supply ground be tied to the Tiva C ground?",
        "Because voltage is measured relative to ground. Without a common ground, the TM4C has no shared 0 V reference for the LM35 voltage or UART signals.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Solid answer. You could briefly add that floating grounds cause garbage UART bytes and wildly wrong ADC readings.",
            "ready_to_say_answer": "Voltage is always relative to ground, so tying both GNDs together gives the LM35 analog reading, relay logic, and UART1 serial lines the same 0 V reference.",
            "follow_up_question": "Is there any case where you would intentionally keep two grounds isolated?",
            "weak_topic": "Power & Grounding",
        },
    ),
    (
        "Active-LOW Relay Safety",
        "Strict",
        "#define RELAY_ACTIVE_LOW 1. init_hardware() calls set_lamp(0) and set_plug(0).",
        "Why do you call set_lamp(0) and set_plug(0) during init_hardware() if GPIO outputs usually start at 0?",
        "To make sure the relays are turned off at startup.",
        {
            "score_out_of_10": 6,
            "verdict": "Partially Correct",
            "missing_concept": "You didn't explain the contradiction! Active-LOW means 0 V turns the relay ON, so we MUST drive PA2 and PA3 HIGH (logic 1) during init to keep the 220 V appliances OFF at reset.",
            "ready_to_say_answer": "Our optocoupled relay board is active-LOW, so 0 V triggers it ON. Calling set_lamp(0) and set_plug(0) sets logical state OFF, which writes HIGH (1) to PA2 and PA3 so both 220 V appliances don't accidentally turn ON at power-up.",
            "follow_up_question": "If you switched to an active-HIGH relay module tomorrow, which single line in your code would you change?",
            "weak_topic": "Active-LOW Logic",
        },
    ),
    (
        "RCGCGPIO Clock Gating",
        "Strict",
        "SYSCTL_RCGCGPIO_R |= 0x13; followed by polling SYSCTL_PRGPIO_R.",
        "Where did the magic number 0x13 in SYSCTL_RCGCGPIO_R |= 0x13 come from?",
        "It's a hex number from the datasheet to turn on the ports we use.",
        {
            "score_out_of_10": 2,
            "verdict": "Incorrect",
            "missing_concept": "Saying 'from the datasheet' gets no credit. Break 0x13 into binary (0001 0011): bit 0 = Port A (0x01), bit 1 = Port B (0x02), bit 4 = Port E (0x10). 0x01 + 0x02 + 0x10 = 0x13.",
            "ready_to_say_answer": "In binary, 0x13 is 0001 0011, which sets bit 0 for Port A, bit 1 for Port B, and bit 4 for Port E — enabling clocks only for the three GPIO ports our hardware uses.",
            "follow_up_question": "Why do we wait on SYSCTL_PRGPIO_R right after setting RCGCGPIO instead of immediately writing to GPIO registers?",
            "weak_topic": "TM4C Register Bitmasks",
        },
    ),
    (
        "Clock Ready Polling (Bus Fault)",
        "Final Boss",
        "while ((SYSCTL_PRGPIO_R & 0x13) != 0x13) {}",
        "What exact hardware fault happens if you remove the while loop waiting on SYSCTL_PRGPIO_R and immediately configure GPIO_PORTA_DIR_R?",
        "The pins just won't work.",
        {
            "score_out_of_10": 4,
            "verdict": "Needs Work",
            "missing_concept": "It doesn't silently fail — accessing a peripheral before its clock stabilizes triggers a Bus Fault (Hard Fault on Cortex-M4) and freezes the CPU.",
            "ready_to_say_answer": "The GPIO clock takes a few cycles to stabilize after enabling RCGCGPIO. Writing to a port register before its SYSCTL_PRGPIO_R ready bit goes high triggers a Bus Fault exception on the TM4C123.",
            "follow_up_question": "How would you tell during debugging that your MCU actually hit a Bus Fault versus getting stuck in a regular loop?",
            "weak_topic": "TM4C Clock Gating & Faults",
        },
    ),
    (
        "UART Baud Rate Math",
        "Strict",
        "TM4C system clock is 16 MHz. UART1_IBRD_R = 104, UART1_FBRD_R = 11 for HC-05 at 9600 baud.",
        "Walk me through the exact math behind IBRD = 104 and FBRD = 11.",
        "BRD is 16 million divided by 16 times 9600 which is 104.1667. So IBRD is 104, and 0.1667 times 64 is about 11 for FBRD.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Nothing major missed — exact formula, right divisor (16), and correct 6-bit fraction scaling (* 64 rounded to 11).",
            "ready_to_say_answer": "At 16 MHz with 16x oversampling, BRD = 16,000,000 / (16 * 9600) = 104.1667. The integer part goes into IBRD (104), and the fraction multiplied by 64 (0.1667 * 64 = 10.67, rounded to 11) goes into FBRD.",
            "follow_up_question": "What happens to IBRD and FBRD if you turn on the PLL and jump the system clock from 16 MHz to 80 MHz without changing UART1?",
            "weak_topic": "UART Baud Rate Calculation",
        },
    ),
    (
        "UART Baud Rate Math",
        "Strict",
        "UART1 configured for 9600 baud at 16 MHz.",
        "Why do we divide by 16 inside the baud rate formula 16,000,000 / (16 * 9600)?",
        "I think it's just because the system clock is 16 MHz.",
        {
            "score_out_of_10": 2,
            "verdict": "Incorrect",
            "missing_concept": "Coincidence! That 16 is the UART oversampling factor (16 clock ticks per bit time when HSE=0), NOT the 16 MHz clock frequency.",
            "ready_to_say_answer": "The 16 in the denominator is the default 16x UART oversampling mode (DIV16), meaning the receiver samples each bit 16 times to find the center and tolerate clock drift. If high-speed mode (HSE=1) is enabled, it divides by 8 instead.",
            "follow_up_question": "Why is TX connected to PB0 (U1Rx) and RX connected to PB1 (U1Tx) instead of matching TX to TX?",
            "weak_topic": "UART Oversampling",
        },
    ),
    (
        "UART TX Polling Flag",
        "Chill",
        "while (UART1_FR_R & 0x20) {} before writing UART1_DR_R = c.",
        "Why check UART1_FR_R & 0x20 before writing a character to UART1_DR_R?",
        "It waits until the transmit FIFO is not full so we don't drop characters.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Mention the bit name (bit 5 = TXFF, Transmit FIFO Full) and that the TM4C UART has a 16-byte FIFO.",
            "ready_to_say_answer": "Bit 5 (0x20) is TXFF (Transmit FIFO Full). Polling it ensures there is free space in the hardware TX FIFO before writing to UART1_DR_R so no outgoing bytes get overwritten.",
            "follow_up_question": "What flag bit do you poll on the receive side before reading a byte?",
            "weak_topic": "UART FIFO Polling",
        },
    ),
    (
        "UART CRLF & Buffer Overflow",
        "Final Boss",
        "RX loop ignores '\\r' and checks rx_idx < sizeof(rx_buf) - 1.",
        "Why do you specifically ignore '\\r' and check rx_idx < sizeof(rx_buf) - 1 in your UART receive loop?",
        "Because '\\r' is extra and we don't want the array to get too big.",
        {
            "score_out_of_10": 5,
            "verdict": "Partially Correct",
            "missing_concept": "Be specific: Android Bluetooth apps send CRLF ('\\r\\n'), so keeping '\\r' breaks strcmp(cmd, \"LAMP:1\"). And reserving -1 leaves space for the null terminator '\\0' to prevent buffer overflow / memory corruption.",
            "ready_to_say_answer": "Many Bluetooth terminal apps terminate lines with '\\r\\n'. Keeping '\\r' would make strcmp(cmd, \"LAMP:1\") fail against \"LAMP:1\\r\". Checking rx_idx < sizeof(rx_buf) - 1 prevents buffer overflow from noisy bytes and reserves the last byte for '\\0'.",
            "follow_up_question": "What happens in your code if a noisy byte stream sends 40 characters with no '\\n'?",
            "weak_topic": "C String Safety & UART Parsing",
        },
    ),
    (
        "LM35 ADC Integer Math",
        "Strict",
        "read_temp_x10() computes (avg_adc * 3300) / 4096 and send_temp() prints temp_x10 / 10 and temp_x10 % 10.",
        "How does (avg_adc * 3300) / 4096 give you temperature times 10 without using a single float?",
        "3300 is 3.3 volts in mV and 4096 is 2 to the 12. That gives voltage in mV which somehow equals temp times 10.",
        {
            "score_out_of_10": 6,
            "verdict": "Partially Correct",
            "missing_concept": "You stopped right before the key link: LM35 outputs 10 mV per °C. So dividing mV by 10 gives °C — which means raw mV IS already °C * 10!",
            "ready_to_say_answer": "The 12-bit ADC has 4096 steps across a 3300 mV reference, so (avg_adc * 3300) / 4096 yields sensor voltage in millivolts. Because the LM35 scales at 10 mV/°C, millivolts equals °C * 10 directly (e.g., 275 mV = 27.5 °C). We then print temp_x10 / 10 and temp_x10 % 10 with no float math.",
            "follow_up_question": "Can avg_adc * 3300 overflow a 16-bit unsigned integer? What type should you use?",
            "weak_topic": "ADC Conversion Scaling",
        },
    ),
    (
        "ADC Integer Overflow",
        "Final Boss",
        "uint32_t avg_adc ranges from 0 to 4095. Expression: (avg_adc * 3300) / 4096.",
        "What is the maximum value of avg_adc * 3300? Will it overflow a uint16_t?",
        "4095 times 3300 is over 13 million, so yes it overflows uint16_t (max 65,535). We must use uint32_t.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Spot on — 4095 * 3300 = 13,513,500, which easily fits inside uint32_t (~4.29 billion) but wraps badly inside uint16_t.",
            "ready_to_say_answer": "Yes — the max product is 4095 * 3300 = 13,513,500, which overflows a 16-bit integer (65,535). Using uint32_t keeps the calculation exact before dividing by 4096.",
            "follow_up_question": "Why is averaging 16 samples also super cheap when you divide by 16 on an ARM Cortex-M4?",
            "weak_topic": "Fixed-Width Integer Arithmetic",
        },
    ),
    (
        "ADC 16-Sample Averaging",
        "Strict",
        "read_temp_x10() loops 16 times reading ADC0 SS3 and right-shifts sum >> 4.",
        "Why read ADC0 16 times and average instead of just reading it once every second?",
        "To make it more accurate.",
        {
            "score_out_of_10": 4,
            "verdict": "Needs Work",
            "missing_concept": "Too vague. Explain what causes the noise (breadboard/relay switching spikes causing ±1 °C jitter), how averaging smooths random noise, and why 16 is chosen (power of 2 -> fast bit-shift >> 4).",
            "ready_to_say_answer": "Single ADC samples jitter due to relay switching and breadboard noise. Averaging 16 back-to-back samples smooths out random spikes in just a few microseconds, and choosing a power of 2 lets us divide with a fast bit shift (>> 4) instead of integer division.",
            "follow_up_question": "Does averaging 16 samples fix a constant offset error (like a bad voltage reference)?",
            "weak_topic": "ADC Noise Filtering",
        },
    ),
    (
        "Door Switch Pull-Up & Debouncing",
        "Strict",
        "PA4 has internal pull-up (PUR |= 0x10). Door reed switch connects PA4 to GND. Sampled every 50 ms.",
        "Why is PA4 LOW when the door is closed and HIGH when it's open? And why do you need 50 ms debouncing?",
        "Because we turned on pull-up so it reads 1 normally, and debouncing prevents fake readings.",
        {
            "score_out_of_10": 6,
            "verdict": "Partially Correct",
            "missing_concept": "Explain the physical circuit (closed magnet shorts PA4 to GND -> 0; open switch leaves PA4 pulled up to 3.3 V -> 1) and how mechanical reed contacts bounce open/closed for several milliseconds, causing duplicate events.",
            "ready_to_say_answer": "With internal PUR enabled, an open reed switch lets PA4 float up to HIGH (1). When the magnet closes the switch, PA4 shorts directly to GND and reads LOW (0). Mechanical switches bounce for a few milliseconds during transitions, so we sample every 50 ms and only send an event when two consecutive samples match.",
            "follow_up_question": "What happens if you forgot to enable the internal pull-up resistor on PA4?",
            "weak_topic": "GPIO Pull-Up & Debouncing",
        },
    ),
    (
        "Floating Input Pin",
        "Chill",
        "PA4 is configured as digital input with PUR enabled.",
        "What would happen if you disabled PUR on PA4 while the door is open?",
        "The pin would be floating and act like an antenna, picking up random noise and triggering fake open/close logs.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Clean, accurate explanation of floating inputs.",
            "ready_to_say_answer": "Without a pull-up or pull-down resistor, an open switch leaves PA4 floating. It picks up ambient electrical noise and oscillates randomly between 0 and 1, causing false door events.",
            "follow_up_question": "Why does the TM4C123 let you enable an internal pull-up on PA4 without needing an external resistor?",
            "weak_topic": "Floating Inputs",
        },
    ),
    (
        "SysTick Non-Blocking Polling",
        "Strict",
        "SysTick RELOAD = 16000 - 1, CTRL = 0x05, polling bit 16 (0x10000) every loop iteration.",
        "Why did you use a 1 ms SysTick counter instead of calling Delay_ms(1000) inside while(1)?",
        "Because SysTick is more accurate than Delay_ms.",
        {
            "score_out_of_10": 3,
            "verdict": "Needs Work",
            "missing_concept": "Accuracy isn't the real reason — responsiveness is! Delay_ms(1000) freezes the entire CPU for 1 second, causing missed Bluetooth commands and missed door openings. Non-blocking polling keeps UART responsive while still timing 50 ms and 1000 ms tasks.",
            "ready_to_say_answer": "Delay_ms(1000) blocks the CPU for a full second, so incoming Bluetooth commands and door transitions get delayed or missed. Polling a 1 ms SysTick COUNT flag keeps while(1) non-blocking so UART responds instantly while 50 ms debouncing and 1 s temperature reads still fire on time.",
            "follow_up_question": "Why did you put 16000 - 1 into NVIC_ST_RELOAD_R instead of 16000?",
            "weak_topic": "Non-Blocking Timing & SysTick",
        },
    ),
    (
        "SysTick Reload Off-By-One",
        "Final Boss",
        "At 16 MHz, NVIC_ST_RELOAD_R = 16000 - 1.",
        "Why is it 16000 - 1 and not 16000? And what does CTRL = 0x05 enable?",
        "Minus 1 because SysTick counts down to 0 inclusively, so 15999 to 0 is 16,000 clock cycles (1 ms). And 0x05 is binary 0101: bit 0 enables the timer and bit 2 picks the system clock, with interrupts off.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Nailed both parts — exact inclusive countdown and exact bit decomposition of 0x05 (bit 1 INTEN = 0).",
            "ready_to_say_answer": "SysTick counts from RELOAD down to 0 inclusive, so 16000 - 1 gives exactly 16,000 cycles = 1 ms at 16 MHz. CTRL = 0x05 (0101) sets ENABLE (bit 0) and CLK_SRC = system clock (bit 2), leaving INTEN (bit 1) cleared for polling mode.",
            "follow_up_question": "What happens if you set bit 1 (INTEN) to 1 without writing a SysTick_Handler?",
            "weak_topic": "SysTick Register Configuration",
        },
    ),
    (
        "Alarm Spam Prevention",
        "Strict",
        "update_alarm() compares next against saved alarm_state and only sends ALARM:1/0 on change.",
        "If room temperature stays at 35 °C with limit 30 °C for 10 seconds, how many ALARM:1 messages get sent?",
        "10 messages, one every second.",
        {
            "score_out_of_10": 1,
            "verdict": "Incorrect",
            "missing_concept": "Look at the code! update_alarm() checks if (next != alarm_state) before transmitting. So it only sends ALARM:1 once on the transition above 30 °C, not 10 times.",
            "ready_to_say_answer": "Only one ALARM:1 message is sent when the temperature first crosses above 30 °C. update_alarm() compares the new state against the previous alarm_state so it avoids spamming UART every second. It sends ALARM:0 once when temperature drops back to <= 30 °C.",
            "follow_up_question": "What happens if the user lowers the limit via LIMIT:20 while the room is already at 27 °C?",
            "weak_topic": "Edge-Triggered State Logic",
        },
    ),
    (
        "Polling vs Interrupts Trade-off",
        "Strict",
        "Main loop uses polling for UART1 and SysTick instead of interrupts.",
        "Why didn't you use UART and SysTick interrupts instead of polling inside while(1)?",
        "Polling is easier to write.",
        {
            "score_out_of_10": 4,
            "verdict": "Needs Work",
            "missing_concept": "Don't just say 'easier'! Explain the engineering trade-off: with only two low-rate tasks (9600 baud UART and 1 ms tick), polling guarantees deterministic execution and avoids shared-variable race conditions / volatile bugs. Interrupts win when saving power (sleep mode) or handling high-frequency events.",
            "ready_to_say_answer": "At 9600 baud (~1 byte/ms) with a non-blocking loop, polling never drops data and avoids ISR race conditions, context-switch overhead, and volatile synchronization bugs. We would switch to interrupts if we needed low-power sleep modes or faster real-time peripherals.",
            "follow_up_question": "If you DID move SysTick to an interrupt handler, what C keyword would your ms_counter variable need and why?",
            "weak_topic": "Polling vs Interrupts",
        },
    ),
    # --- Core Embedded C & Microcontroller Fundamentals ---
    (
        "volatile Keyword",
        "Strict",
        "Global flag `uint8_t button_pressed` is set inside a GPIO ISR and read inside main()'s while(1) loop.",
        "Why must button_pressed be declared volatile if an interrupt modifies it?",
        "So it can be used by both functions.",
        {
            "score_out_of_10": 2,
            "verdict": "Incorrect",
            "missing_concept": "Scope doesn't need volatile — compiler optimization does! Without volatile, the compiler may cache button_pressed in a CPU register inside while(!button_pressed) and loop forever.",
            "ready_to_say_answer": "volatile tells the compiler the variable can change unexpectedly outside normal program flow (like in an ISR or hardware register). Without it, optimization can cache the value in a register and turn while(!button_pressed) into an infinite loop.",
            "follow_up_question": "Does volatile make a 32-bit read/write thread-safe or atomic by itself?",
            "weak_topic": "volatile & Compiler Optimization",
        },
    ),
    (
        "volatile Keyword",
        "Final Boss",
        "Shared multi-step counter updated inside an ISR and read in main().",
        "If I mark a shared counter as volatile, am I guaranteed zero race conditions during count++?",
        "No, volatile only prevents caching — count++ is still a read-modify-write sequence that an interrupt can split.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Exact right distinction between visibility (volatile) and atomicity (critical section / disabling interrupts).",
            "ready_to_say_answer": "No. volatile prevents compiler caching, not race conditions. count++ is a non-atomic read-modify-write operation, so you still need a critical section (briefly disabling interrupts or using atomic ops) to protect it.",
            "follow_up_question": "Why are memory-mapped hardware registers in TM4C123.h always cast with volatile?",
            "weak_topic": "Atomicity vs volatile",
        },
    ),
    (
        "UART vs SPI vs I2C",
        "Strict",
        "Choosing a serial protocol for connecting sensors and HC-05 to TM4C123.",
        "Compare UART, SPI, and I2C: why use UART for HC-05 instead of I2C?",
        "UART is only 2 wires (TX/RX) and asynchronous, while I2C is for multiple sensors on one bus with addresses.",
        {
            "score_out_of_10": 7,
            "verdict": "Partially Correct",
            "missing_concept": "Good start, but add two key points: HC-05 natively exposes UART (point-to-point full-duplex), and I2C is half-duplex with pull-up resistors and lower max speed than SPI.",
            "ready_to_say_answer": "UART is point-to-point, asynchronous (no shared clock wire), and full-duplex — matching the HC-05 Bluetooth module's native interface. I2C uses addressing and pull-ups for multi-device half-duplex buses, while SPI is fastest (full-duplex) but needs extra chip-select wires.",
            "follow_up_question": "If you wanted to connect 5 identical temperature sensors to the same microcontroller pins, which protocol would you pick and what extra detail do you need to check?",
            "weak_topic": "Serial Communication Protocols",
        },
    ),
    (
        "Stack Overflow in Embedded",
        "Final Boss",
        "Embedded C firmware running on TM4C123GH6PM with 32 KB SRAM.",
        "Why is recursion generally avoided in bare-metal microcontroller firmware?",
        "Because microcontrollers have very little RAM and recursion uses up the stack quickly, causing a stack overflow.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Great answer; you could add that each recursive call pushes a stack frame (return address + locals) and makes worst-case stack usage hard to prove statically.",
            "ready_to_say_answer": "Bare-metal MCUs like the TM4C123 only have 32 KB of SRAM and a tiny fixed stack. Each recursive call pushes a stack frame, risking silent stack overflow into heap/globals and making worst-case memory usage non-deterministic.",
            "follow_up_question": "What happens in RAM when the stack grows downward past its boundary?",
            "weak_topic": "Embedded Memory Management",
        },
    ),
    (
        "PWM Duty Cycle",
        "Strict",
        "Controlling DC motor speed or LED brightness via TM4C123 GPTM PWM.",
        "Explain how PWM controls motor speed if the pin only outputs 0 V or 3.3 V.",
        "It turns the pin on and off really fast so the motor gets less average voltage.",
        {
            "score_out_of_10": 7,
            "verdict": "Partially Correct",
            "missing_concept": "Use the exact term 'duty cycle' (T_on / T_period) and mention the formula V_avg = Duty * V_high, plus why frequency must be high enough to avoid flicker/buzzing.",
            "ready_to_say_answer": "PWM rapidly switches between 0 V and 3.3 V at a fixed frequency. Changing the duty cycle (T_on / T_period) changes the average voltage (V_avg = duty * V_high), which smoothly adjusts motor speed or LED brightness.",
            "follow_up_question": "If you increase the PWM frequency from 100 Hz to 10 kHz while keeping duty cycle at 50%, does average voltage change?",
            "weak_topic": "PWM Fundamentals",
        },
    ),
    (
        "NVIC Interrupt Priority",
        "Strict",
        "TM4C123 ARM Cortex-M4 NVIC supports programmable priorities 0–7.",
        "On ARM Cortex-M4, which interrupt priority number is HIGHER priority: 0 or 7?",
        "7 is higher because it's a bigger number.",
        {
            "score_out_of_10": 0,
            "verdict": "Incorrect",
            "missing_concept": "Completely backwards! On ARM Cortex-M4 NVIC, LOWER numbers mean HIGHER priority. Priority 0 is the highest configurable priority and can preempt priority 7.",
            "ready_to_say_answer": "Priority 0 is higher. ARM Cortex-M4 NVIC uses inverted priority numbering: the lower the number, the more urgent the interrupt, so 0 preempts 7.",
            "follow_up_question": "What happens if two interrupts with the exact same priority number arrive at the same time?",
            "weak_topic": "NVIC Priority Rules",
        },
    ),
    (
        "Watchdog Timer",
        "Strict",
        "Industrial embedded controller running 24/7.",
        "What is a Watchdog Timer and why would a home-appliance controller use one?",
        "It's a timer that resets the microcontroller if the code gets stuck or crashes.",
        {
            "score_out_of_10": 8,
            "verdict": "Strong",
            "missing_concept": "Good core answer. Add the term 'kicking/feeding the watchdog' inside the healthy main loop so it only resets when software hangs.",
            "ready_to_say_answer": "A watchdog timer counts down independently in hardware; normal firmware periodically resets ('feeds') it in the main loop. If the CPU freezes in a fault or infinite loop and stops feeding it, the watchdog expires and triggers a hardware reset to recover safely.",
            "follow_up_question": "Why is it a bad idea to feed the watchdog timer inside a periodic timer interrupt?",
            "weak_topic": "Watchdog Timer Design",
        },
    ),
    (
        "Bit Manipulation",
        "Strict",
        "Configuring PA2 and PA3 without overwriting other pins on Port A.",
        "Why do we write GPIO_PORTA_DATA_R |= 0x04 instead of GPIO_PORTA_DATA_R = 0x04?",
        "Because |= only sets bit 2 without accidentally clearing the other pins on Port A.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Spot on! Mention &= ~0x04 for clearing a single bit safely as the matching idiom.",
            "ready_to_say_answer": "Using |= performs a read-modify-write that sets only bit 2 (PA2) while leaving all other Port A pins untouched. Writing = 0x04 would wipe PA3 and any other outputs on Port A to 0.",
            "follow_up_question": "Write the one-line C statement to CLEAR only PA3 without touching PA2 or any other pin.",
            "weak_topic": "Bitwise Register Manipulation",
        },
    ),
    (
        "Bit Manipulation Clear",
        "Chill",
        "Clearing PA3 (0x08) on Port A.",
        "What is the safe C line to turn OFF only bit 3 (0x08) in GPIO_PORTA_DATA_R?",
        "GPIO_PORTA_DATA_R &= ~0x08;",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Exact right bitwise clear mask.",
            "ready_to_say_answer": "GPIO_PORTA_DATA_R &= ~0x08; — inverting 0x08 leaves every bit as 1 except bit 3, so ANDing clears only PA3.",
            "follow_up_question": "How does TM4C123 let you write a single pin atomically WITHOUT doing read-modify-write?",
            "weak_topic": "Bit-Specific Addressing",
        },
    ),
    (
        "I2C Pull-Up Resistors",
        "Strict",
        "I2C bus connecting master MCU and multiple slave sensors.",
        "Why does an I2C bus require external pull-up resistors on SDA and SCL?",
        "Because I2C pins are open-drain — they can only pull the line LOW, not drive it HIGH.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Add why that helps: prevents short circuits when two devices transmit at once (multi-master / wired-AND behavior).",
            "ready_to_say_answer": "I2C lines use open-drain outputs, so devices can only sink current to GND (0) and release the line to float. Pull-up resistors bring the bus back to HIGH (1) and prevent short circuits between devices.",
            "follow_up_question": "What happens to the I2C rising edge waveform if you use a pull-up resistor value that is way too large (like 100 kOhm)?",
            "weak_topic": "I2C Hardware Design",
        },
    ),
    (
        "C Pointer & Casting",
        "Strict",
        "TM4C123 memory-mapped register macro: #define GPIO_PORTA_DATA_R (*((volatile uint32_t *)0x400043FC))",
        "Break down what (*((volatile uint32_t *)0x400043FC)) actually does in plain English.",
        "It casts the address to a volatile pointer and dereferences it so we can read or write the register directly.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Great! Mention 32-bit width (uint32_t) so the compiler emits a 4-byte word access.",
            "ready_to_say_answer": "It casts the literal hardware address 0x400043FC to a pointer to a volatile 32-bit unsigned integer, then dereferences it so our code reads or writes that exact 32-bit register without compiler optimization skipping the access.",
            "follow_up_question": "Why is the constant 0x400043FC ending in 3FC instead of 000?",
            "weak_topic": "Memory-Mapped I/O Pointers",
        },
    ),
    (
        "Little-Endian Memory",
        "Chill",
        "ARM Cortex-M4 storing uint32_t 0x12345678 at address 0x20000000.",
        "In little-endian memory, which byte sits at the lowest address 0x20000000?",
        "0x12 because it comes first.",
        {
            "score_out_of_10": 1,
            "verdict": "Incorrect",
            "missing_concept": "You described big-endian! Little-endian puts the LEAST significant byte (0x78) at the lowest address.",
            "ready_to_say_answer": "0x78 sits at 0x20000000. In little-endian systems like ARM Cortex-M4, the least significant byte is stored at the lowest memory address (78, 56, 34, 12).",
            "follow_up_question": "Why does endianness matter when you send a multi-byte struct directly over UART?",
            "weak_topic": "Endianness",
        },
    ),
    (
        "HC-05 Voltage Levels",
        "Final Boss",
        "HC-05 powered by 5 V; TM4C123 GPIO pins are 3.3 V logic.",
        "Since HC-05 runs on 5 V, is it safe to connect HC-05 TXD directly to TM4C123 PB0 (U1Rx)?",
        "Probably fine since both work with UART.",
        {
            "score_out_of_10": 4,
            "verdict": "Needs Work",
            "missing_concept": "Don't guess on hardware voltage limits! HC-05 data pins are actually 3.3 V logic (internally regulated from 5 V VCC). If a module were 5 V TX, you'd need a voltage divider to protect a non-5V-tolerant 3.3 V pin.",
            "ready_to_say_answer": "You should always check the datasheet rather than assuming. The HC-05 board takes 5 V VCC for its onboard regulator, while its TXD/RXD UART pins run at 3.3 V logic — matching the TM4C123's 3.3 V UART pins. For a true 5 V TX device, you'd need a resistor voltage divider.",
            "follow_up_question": "Which resistor ratio would drop a 5 V logic signal down to roughly 3.3 V?",
            "weak_topic": "Logic Voltage Level Safety",
        },
    ),
    (
        "Switch-Case vs If-Else & strcmp",
        "Strict",
        "handle_command() uses if (strcmp(cmd, \"LAMP:1\") == 0) instead of switch (cmd).",
        "Why can't you write switch (cmd) { case \"LAMP:1\": ... } in C?",
        "Because switch only works with single numbers or chars, not strings.",
        {
            "score_out_of_10": 8,
            "verdict": "Strong",
            "missing_concept": "Good! Add that comparing string pointers with == compares memory addresses, not characters — that's why strcmp is required.",
            "ready_to_say_answer": "C switch statements only evaluate integral constant expressions, not strings. Also, writing cmd == \"LAMP:1\" compares pointer addresses instead of text, so we use strcmp(cmd, \"LAMP:1\") == 0.",
            "follow_up_question": "What does strcmp return when two strings match?",
            "weak_topic": "C String Comparison",
        },
    ),
    (
        "Relay Flyback Diode",
        "Strict",
        "Optocoupled 2-channel 5 V relay module switching inductive coils.",
        "Why do relay driver modules include a flyback diode across the relay coil?",
        "To protect the transistor from voltage spikes when the coil turns off.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Briefly mention Lenz's law / V = L * di/dt explaining why stopping coil current causes a large negative voltage spike.",
            "ready_to_say_answer": "A relay coil is an inductor. When switched off suddenly, V = L*(di/dt) produces a large reverse voltage spike that can destroy the driver transistor. The flyback diode gives that current a safe loop to dissipate.",
            "follow_up_question": "Which way is the flyback diode oriented relative to the supply — forward-biased or reverse-biased during normal ON operation?",
            "weak_topic": "Inductive Kickback Protection",
        },
    ),
    # --- General CS / Software Engineering / Algorithms (makes the TA AI versatile!) ---
    (
        "RAG vs Fine-Tuning",
        "Strict",
        "AI project using both QLoRA fine-tuning and vector database RAG.",
        "Why did you use BOTH fine-tuning and RAG instead of just picking one?",
        "Because fine-tuning makes it smarter and RAG gives it files.",
        {
            "score_out_of_10": 5,
            "verdict": "Partially Correct",
            "missing_concept": "Sharp distinction needed: fine-tuning teaches behavior, tone, and strict JSON formatting (how to act like a TA), while RAG supplies changing, grounded facts (your actual code/slides) with low hallucination.",
            "ready_to_say_answer": "Fine-tuning teaches the model style, strictness, and output format (how to grade like a TA). RAG injects fresh, project-specific facts at query time with citations so the model doesn't hallucinate pin numbers or code that isn't in your files.",
            "follow_up_question": "If a student uploads a brand-new project PDF tomorrow, do we need to re-run fine-tuning?",
            "weak_topic": "RAG vs Fine-Tuning",
        },
    ),
    (
        "Quantization Trade-offs",
        "Strict",
        "4-bit BitsAndBytesConfig quantization on a 7B/8B LLM running on Kaggle T4.",
        "What do you gain and what do you lose by loading a model in 4-bit quantization?",
        "It uses way less VRAM and runs faster, with a slight drop in accuracy.",
        {
            "score_out_of_10": 8,
            "verdict": "Strong",
            "missing_concept": "Add concrete scale (~3x smaller VRAM, e.g. ~15 GB -> ~5 GB) and mention one domain where 4-bit isn't ideal (safety-critical medical/financial precision).",
            "ready_to_say_answer": "4-bit quantization shrinks VRAM usage by ~3x (e.g., 15 GB down to ~5 GB) so large models fit on a free T4 GPU and load/run faster. The trade-off is a small precision loss, so it's great for general apps but risky for safety-critical domains like medicine.",
            "follow_up_question": "Why is full fine-tuning harder on a quantized model compared to QLoRA?",
            "weak_topic": "LLM Quantization",
        },
    ),
    (
        "Hash Table Collision",
        "Strict",
        "Data structures implementation using a hash map for O(1) lookup.",
        "If hash tables are O(1), what makes a hash table degrade to O(n) in the worst case?",
        "When the table gets full or has bad keys.",
        {
            "score_out_of_10": 5,
            "verdict": "Partially Correct",
            "missing_concept": "Name the exact cause: hash collisions (many keys mapping to the same bucket) turning lookup into a linear scan of a chain or probe sequence.",
            "ready_to_say_answer": "If a weak hash function or adversarial keys cause many collisions into the same bucket, a lookup has to scan through the whole collision chain or probe sequence — degrading from O(1) average to O(n) worst case.",
            "follow_up_question": "How does resizing/rehashing based on load factor prevent that in practice?",
            "weak_topic": "Hash Table Complexity",
        },
    ),
    (
        "Time Complexity Nested Loop",
        "Chill",
        "Loop runs i from 1 to n, inner loop runs j from 1 to n, doubling j each step (j *= 2).",
        "What is the time complexity of an outer loop of n with an inner loop doing j *= 2?",
        "O(n^2) because there are two nested loops.",
        {
            "score_out_of_10": 1,
            "verdict": "Incorrect",
            "missing_concept": "Never count loops blindly! Because j doubles every step, the inner loop runs only log2(n) times, not n times.",
            "ready_to_say_answer": "It is O(n log n). The outer loop executes n times, and the inner loop doubles j each iteration so it only executes log2(n) times per outer iteration.",
            "follow_up_question": "What if the outer loop doubles i AND the inner loop still runs n times?",
            "weak_topic": "Asymptotic Complexity",
        },
    ),
    (
        "Dynamic Programming Memoization",
        "Strict",
        "Solving overlapping subproblems recursively with a cache array.",
        "What is the difference between top-down memoization and bottom-up tabulation?",
        "Memoization uses recursion and caching; tabulation uses a loop and a table.",
        {
            "score_out_of_10": 8,
            "verdict": "Strong",
            "missing_concept": "Good concise contrast. Mention that memoization computes only needed states but carries recursion stack overhead, while tabulation avoids stack overflow.",
            "ready_to_say_answer": "Top-down memoization stays recursive and caches subproblem results on demand, whereas bottom-up tabulation fills an array iteratively from base cases upward — avoiding recursion stack overhead.",
            "follow_up_question": "When would you still prefer memoization over tabulation?",
            "weak_topic": "Dynamic Programming",
        },
    ),
    (
        "OOP Strategy Pattern",
        "Strict",
        "Refactoring a long if/else payment processor using the Strategy pattern.",
        "When should you use the Strategy pattern instead of a simple if/else?",
        "Whenever you have if/else statements.",
        {
            "score_out_of_10": 2,
            "verdict": "Incorrect",
            "missing_concept": "That's over-engineering! Strategy is only worth the extra classes when you have multiple interchangeable algorithms that change frequently or need to be swapped at runtime.",
            "ready_to_say_answer": "Use Strategy when you have several interchangeable algorithms that vary independently or need to swap at runtime (Open/Closed Principle). For two tiny, stable branches, a plain if/else is simpler and cleaner.",
            "follow_up_question": "Which SOLID principle does the Strategy pattern directly support?",
            "weak_topic": "Design Patterns & Over-engineering",
        },
    ),
    (
        "REST API Statelessness",
        "Chill",
        "FastAPI backend with POST /generate and Bearer token auth.",
        "Why do REST APIs check an Authorization header on every request instead of remembering who logged in?",
        "Because HTTP/REST is stateless — each request must carry its own credentials so any server instance can handle it.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Clean, accurate explanation highlighting scalability and statelessness.",
            "ready_to_say_answer": "REST is stateless: the server doesn't rely on stored session state between calls. Sending the Bearer token on every request lets any backend instance authenticate and process it independently.",
            "follow_up_question": "What HTTP status code should your FastAPI endpoint return when the Bearer token is missing or wrong?",
            "weak_topic": "REST API Design",
        },
    ),
    (
        "Deadlock Conditions",
        "Strict",
        "Multi-threaded system locking two shared mutexes.",
        "Name at least three of the four Coffman conditions required for a deadlock.",
        "Mutual exclusion, hold and wait, and circular wait.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Great! The fourth condition is 'no preemption' (resources cannot be forcibly taken away).",
            "ready_to_say_answer": "The four Coffman conditions are mutual exclusion, hold and wait, no preemption, and circular wait. Breaking any single one — such as enforcing a global lock ordering to break circular wait — prevents deadlock.",
            "follow_up_question": "Which condition is easiest to break in everyday C/Python code?",
            "weak_topic": "Concurrency & Deadlocks",
        },
    ),
    # --- Extra nuance & edge-case answers (gives balanced score distribution) ---
    (
        "No Answer / I Don't Know",
        "Strict",
        "LM35 outputs 10 mV/°C into TM4C123 ADC0 on PE3.",
        "What does the LM35 output when room temperature is 25 °C?",
        "Honestly I forgot, maybe 25 volts?",
        {
            "score_out_of_10": 0,
            "verdict": "Incorrect",
            "missing_concept": "25 V would fry the Tiva C! Remember the LM35 scale factor: 10 mV per °C. So 25 °C = 25 * 10 mV = 250 mV (0.25 V).",
            "ready_to_say_answer": "At 10 mV/°C, 25 °C produces 250 mV (0.25 V), which is safely inside the TM4C123 ADC's 0 to 3.3 V input range.",
            "follow_up_question": "What raw 12-bit ADC value roughly corresponds to 250 mV with a 3.3 V reference?",
            "weak_topic": "Sensor Scaling & Safety",
        },
    ),
    (
        "Pure I Don't Know",
        "Strict",
        "SYSCTL_RCGCGPIO_R |= 0x13 enables clocks for Ports A, B, and E.",
        "Where did the magic number 0x13 come from?",
        "I don't know the answer.",
        {
            "score_out_of_10": 0,
            "verdict": "No Answer",
            "missing_concept": "No technical answer was given. Decode 0x13 in binary (0001 0011): bit 0 = Port A, bit 1 = Port B, bit 4 = Port E.",
            "ready_to_say_answer": "In binary, 0x13 is 0001 0011, which sets bit 0 for Port A, bit 1 for Port B, and bit 4 for Port E.",
            "follow_up_question": "Why do we wait on SYSCTL_PRGPIO_R right after setting RCGCGPIO?",
            "weak_topic": "TM4C Register Bitmasks",
        },
    ),
    (
        "Pure IDK / Didn't Write It",
        "Final Boss",
        "Lamp relay on PA2 is wired in parallel with the manual wall switch.",
        "Why is the lamp relay wired in parallel with the manual switch?",
        "idk, my teammate did that part",
        {
            "score_out_of_10": 0,
            "verdict": "No Answer",
            "missing_concept": "Zero credit for 'my teammate did it' in an oral defense. Explain that parallel keeps the manual wall switch working even when the relay is OFF.",
            "ready_to_say_answer": "We wired the lamp relay's COM/NO contacts in parallel across the manual wall switch so either the switch or the phone relay can turn the lamp on.",
            "follow_up_question": "If the wall switch is already ON and you send LAMP:0, does the lamp turn off?",
            "weak_topic": "Relay Wiring Topology",
        },
    ),
    (
        "Vague Copied Code Answer",
        "Final Boss",
        "UART1_LCRH_R = 0x70;",
        "What does writing 0x70 to UART1_LCRH_R configure?",
        "I got that line from a tutorial, I think it turns on UART.",
        {
            "score_out_of_10": 0,
            "verdict": "Incorrect",
            "missing_concept": "Never say 'I got it from a tutorial' in a defense! 0x70 is binary 0111 0000: bits 6:5 (11) = 8-bit word length, bit 4 (1) = enable FIFO, bits 3:1 (000) = 1 stop bit, no parity (8N1).",
            "ready_to_say_answer": "0x70 (0111 0000) configures UART1 for 8N1 with FIFOs enabled: bits 6:5 = 11 selects 8-bit data, bit 4 = 1 enables the 16-byte TX/RX FIFOs, and bits 3:1 = 0 sets no parity and 1 stop bit.",
            "follow_up_question": "Which bit in UART1_CTL_R actually enables UART1 after LCRH is set?",
            "weak_topic": "UART Register Configuration",
        },
    ),
    (
        "GPIO Digital Enable (DEN)",
        "Strict",
        "Port A setup sets DIR, PUR, and DEN registers.",
        "Why do you still need to set GPIO_PORTA_DEN_R after already setting GPIO_PORTA_DIR_R?",
        "DIR only picks input or output. DEN actually enables the digital buffer on the pin so it can read/write digital logic.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Exact right answer — without DEN, pins stay electrically disconnected from the digital pad.",
            "ready_to_say_answer": "DIR only selects direction (input vs output). DEN enables the pin's digital I/O buffer; without it, digital reads and writes won't work even if DIR is configured.",
            "follow_up_question": "For an analog pin like PE3 (LM35), should DEN be 1 or 0?",
            "weak_topic": "TM4C GPIO Initialization",
        },
    ),
    (
        "Analog Pin AMSEL & DEN",
        "Final Boss",
        "PE3 connected to LM35 analog output (ADC0 AIN0).",
        "When configuring PE3 for ADC0, why do we clear DEN and set AMSEL?",
        "To tell the pin it's analog instead of digital.",
        {
            "score_out_of_10": 6,
            "verdict": "Partially Correct",
            "missing_concept": "Be sharper: clearing DEN disables the digital input buffer (which prevents extra current draw/loading distortion on the analog voltage), and setting AMSEL enables the analog isolation switch to ADC0.",
            "ready_to_say_answer": "We clear DEN to disable the digital input buffer so it doesn't distort the LM35 voltage or draw leakage current, and we set AMSEL to enable the analog path directly into ADC0 AIN0.",
            "follow_up_question": "Which AFSEL bit also needs to be set for PE3 to hand control to the ADC peripheral?",
            "weak_topic": "ADC Pin Configuration",
        },
    ),
    # --- Embedded Systems Labs (volatile -O2, GPIODATA masking, memory segments) ---
    (
        "EMB: volatile & -O2 Hoisting",
        "Final Boss",
        "TM4C123 Lab 5: #define PF_DATA (*((volatile uint32_t *)0x400253FC)) polling SW1 (PF4).",
        "Why does removing volatile from the register cast hang a switch-polling loop when -O2/-O3 optimization is enabled?",
        "Because volatile makes the variable global.",
        {
            "score_out_of_10": 1,
            "verdict": "Incorrect",
            "missing_concept": "Scope has nothing to do with volatile. Under -O2/-O3, the compiler hoists LDR outside the loop, reads 0x400253FC once into a register, and keeps testing that stale copy forever.",
            "ready_to_say_answer": "Without volatile, compiler optimization assumes nothing external alters memory, so it loads 0x400253FC once before the loop and tests a stale CPU register forever. volatile forces a fresh LDR on every read and STR on every write.",
            "follow_up_question": "What does each layer of (*((volatile uint32_t *)0x400253FC)) tell the compiler?",
            "weak_topic": "volatile & Compiler Optimization",
        },
    ),
    (
        "EMB: GPIODATA Masked Alias",
        "Strict",
        "TM4C123 Lab 5: Writing to masked address 0x40025038 (0x40025000 + (0x0E << 2)) instead of PF_DATA |= 0x0E.",
        "Why is writing to 0x40025038 safer than PF_DATA |= 0x0E, and why shift the mask left by 2?",
        "Because it runs in one atomic store so interrupts can't break it, and shifting left by 2 keeps bits [1:0] zero for 32-bit word alignment.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Spot on — single atomic STR using address bits [9:2] as the hardware pin mask, and << 2 keeps the address 4-byte aligned.",
            "ready_to_say_answer": "PF_DATA |= 0x0E compiles to a 3-step read-modify-write (LDR/ORR/STR) that an interrupt can race against. Writing to 0x40025038 performs one atomic STR where address bits [9:2] mask only PF1-PF3; we shift left by 2 so bits [1:0] stay 00 for word alignment.",
            "follow_up_question": "What happens in hardware if you dereference an unaligned offset like 0x4002500E?",
            "weak_topic": "GPIODATA Address Masking",
        },
    ),
    (
        "EMB: Memory Segments (.rodata/.data/.bss)",
        "Strict",
        "TM4C123 Lab 3: global declaration `const char *greeting = \"Hello User\";`.",
        "Where do \"Hello User\" and the pointer `greeting` live, and why separate .data from .bss in SRAM?",
        "The string goes in Flash .rodata because it's read-only, while greeting is a non-const pointer so it lives in SRAM .data.",
        {
            "score_out_of_10": 8,
            "verdict": "Strong",
            "missing_concept": "Nailed the segment placement, but you skipped the second half: .data holds non-zero initialized globals (copied from Flash to RAM at boot) while .bss holds zero/uninitialized globals to save Flash space.",
            "ready_to_say_answer": "\"Hello User\" is stored in Flash ROM (.rodata), while the modifiable pointer greeting lives in SRAM (.data). .data stores non-zero initialized globals copied from Flash at startup, whereas .bss groups zero/uninitialized globals so startup code just zeroes that block without wasting Flash.",
            "follow_up_question": "Why is heap allocation (malloc/free) usually avoided in bare-metal embedded systems?",
            "weak_topic": "Embedded Memory Segments",
        },
    ),
    # --- Software Design Patterns (CSE336s: Campus Parking Management) ---
    (
        "SDP: Facade & Command with Controller",
        "Strict",
        "Campus Parking Management: ParkingController calls CampusParkingFacade directly for reads, and wraps reserve/cancel/complete in ParkingCommand via CommandInvoker.",
        "Why doesn't ParkingController manage List<Reservation> directly, and why wrap lifecycle actions in ParkingCommand instead of calling CampusParkingFacade directly?",
        "To follow OOP and keep the code organized.",
        {
            "score_out_of_10": 3,
            "verdict": "Needs Work",
            "missing_concept": "Way too generic for CSE336s. Name Single Responsibility + encapsulation/loose coupling, explain Facade acts as the Receiver hiding 6 subsystem steps, and state Command + CommandInvoker adds commandHistory logging and one-level undo (with NoCommand preventing nulls).",
            "ready_to_say_answer": "Managing raw lists in ParkingController violates Single Responsibility and loose coupling. CampusParkingFacade hides validation, fees, and observers behind one API (acting as the Receiver), while wrapping actions in ParkingCommand via CommandInvoker gives us automatic commandHistory logging and one-level undo safely using NoCommand.",
            "follow_up_question": "Where do showAuditLog() and showCommandHistory() pull their data from if ParkingController doesn't store logs?",
            "weak_topic": "Command & Facade Roles",
        },
    ),
    (
        "SDP: State vs Strategy",
        "Strict",
        "Campus Parking: Reservation holds ReservationState (ActiveState, CompletedState, CancelledState); CampusParkingFacade holds ParkingPolicyStrategy.",
        "State and Strategy have nearly identical UML diagrams — how do you distinguish them here, and what happens if you complete an already-cancelled reservation?",
        "Strategy is picked by the client via setPolicyStrategy to swap fee/eligibility rules, while State manages the Reservation lifecycle automatically and transitions between Active, Completed, and Cancelled.",
        {
            "score_out_of_10": 8,
            "verdict": "Strong",
            "missing_concept": "Good distinction, but you didn't answer the second question: calling complete() on CancelledState or CompletedState throws IllegalStateException, which ParkingController catches and sends to ParkingConsoleView.showError(...).",
            "ready_to_say_answer": "In Strategy, the client explicitly injects interchangeable policies at runtime. In State, concrete states drive lifecycle transitions internally without if/else chains. Calling complete() on CancelledState throws IllegalStateException, caught by ParkingController and displayed by ParkingConsoleView.",
            "follow_up_question": "Why doesn't Reservation print the error message itself using System.out.println?",
            "weak_topic": "State vs Strategy",
        },
    ),
    (
        "SDP: Observer Defensive Copy & Push",
        "Final Boss",
        "Campus Parking: CampusParkingFacade (ParkingSubject) notifies DriverNotificationObserver and OccupancyAuditLogObserver.",
        "Why iterate over a defensive copy in notifyObservers(), and where should event filtering live?",
        "Copying avoids ConcurrentModificationException if an observer unsubscribes during notification, and filtering belongs inside each Concrete Observer so the Subject stays loosely coupled and follows OCP.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Exact right answer — both the ConcurrentModificationException protection and OCP-compliant filtering placement inside Concrete Observers.",
            "ready_to_say_answer": "Iterating over new ArrayList<>(observers) prevents ConcurrentModificationException if an observer removes itself mid-broadcast. Filtering lives inside each Concrete Observer (not the Subject), keeping the Subject loosely coupled and Open-Closed when new observers are added.",
            "follow_up_question": "Is your Observer implementation push model or pull model, and how can you tell?",
            "weak_topic": "Observer Pattern Mechanics",
        },
    ),
    (
        "SDP: Simple Factory & Singleton Thread Safety",
        "Strict",
        "Campus Parking: SpaceFactory.createSpace(...) is static; ParkingConfiguration is a Singleton holding visitorParkingEnabled.",
        "Is Simple Factory one of the 23 GoF patterns, and does a thread-safe Singleton getInstance() make visitorParkingEnabled thread-safe?",
        "Yes it's a GoF pattern, and yes making getInstance synchronized makes the whole class thread-safe.",
        {
            "score_out_of_10": 1,
            "verdict": "Incorrect",
            "missing_concept": "Both answers are wrong! Simple Factory is a creational idiom (not a GoF pattern), and making static createSpace() prevents subclass overriding. Thread-safe getInstance() only guards instance creation — mutable fields like visitorParkingEnabled still need volatile or synchronized getters/setters.",
            "ready_to_say_answer": "No — Simple Factory is an idiom, not one of the 23 GoF patterns, and making createSpace static prevents subclassing. Also, thread-safe getInstance() only protects instance creation; mutable fields like visitorParkingEnabled still need synchronization or volatile to prevent race conditions.",
            "follow_up_question": "Would making SpaceFactory a Singleton give any benefit here?",
            "weak_topic": "Simple Factory & Singleton",
        },
    ),
    # --- Digital Image Processing (CSE472s: DFT, Histograms, Restoration, Morphology, Canny/Hough) ---
    (
        "DIP: 2D DFT DC Component & Padding",
        "Strict",
        "CSE472s: M x N image f(x,y) with average intensity f_bar, 2D DFT F(u,v).",
        "What is F(0,0), what happens spatially if you double F(0,0), and what happens to F_p(0,0) and the image average if you zero-pad to P x Q?",
        "F(0,0) is the average brightness, so doubling it makes the image twice as bright.",
        {
            "score_out_of_10": 3,
            "verdict": "Needs Work",
            "missing_concept": "F(0,0) is the SUM of all pixel intensities (MN * f_bar), not the average! Doubling it adds a constant +f_bar offset to every pixel via the 1/MN IDFT factor (it doesn't multiply pixels by 2). Zero-padding leaves F_p(0,0) unchanged while shrinking the average by MN/PQ.",
            "ready_to_say_answer": "F(0,0) equals MN * f_bar (sum of all intensities). Doubling F(0,0) adds a uniform offset of +f_bar to every pixel rather than multiplying pixels by 2. Zero-padding adds zeros only, so F_p(0,0) stays equal to F(0,0), while the padded average scales by MN/(PQ).",
            "follow_up_question": "How do you determine from H(u,v) whether a 1D spatial kernel is low-pass or high-pass?",
            "weak_topic": "2D DFT DC Component",
        },
    ),
    (
        "DIP: Histogram Equalization & CLAHE",
        "Strict",
        "CSE472s Week 2: Discrete histogram equalization s_k = round((L-1) * sum p_r(r_j)) vs CLAHE.",
        "Why does discrete histogram equalization often leave fewer occupied gray levels than the original image, and how does CLAHE fix uneven lighting?",
        "Because rounding merges adjacent intensity bins together and a point transform can't split identical input pixels. CLAHE equalizes small tiles separately, clips histogram peaks to stop noise blow-up, and interpolates tile borders.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Exact right mechanism for both level merging and CLAHE (contextual tiles + clip limit + bilinear interpolation).",
            "ready_to_say_answer": "As a point transform, discrete equalization cannot split identical pixel values, and rounding merges neighboring levels with small probabilities — reducing occupied levels. CLAHE handles uneven lighting by equalizing local tiles, clipping peaks to limit noise amplification, and blending borders with bilinear interpolation.",
            "follow_up_question": "Can discrete histogram equalization ever increase Shannon entropy?",
            "weak_topic": "Histogram Equalization & CLAHE",
        },
    ),
    (
        "DIP: Wiener vs Inverse vs CLS",
        "Final Boss",
        "CSE472s Week 5: G(u,v) = H(u,v)F(u,v) + N(u,v) with motion blur H(u,v).",
        "Why does inverse filtering fail at motion-blur nulls, how does Wiener K behave near 0 vs large K, and when is CLS preferred?",
        "Inverse filtering divides by zero where H is zero so noise blows up. Wiener adds K in the denominator so small K acts like inverse and large K reduces noise with less sharpening.",
        {
            "score_out_of_10": 7,
            "verdict": "Partially Correct",
            "missing_concept": "Great explanation of inverse and Wiener, but you didn't answer when CLS is preferred: CLS doesn't require the unknown undegraded image spectrum S_f(u,v), only noise variance (measurable from a flat patch) and smoothness multiplier gamma.",
            "ready_to_say_answer": "Inverse filtering yields F + N/H, which explodes at motion-blur zeros. In Wiener, K approximates S_n/S_f: K->0 approaches inverse filtering (amplifying noise), while large K suppresses noise with softer deblurring. CLS is preferred in practice because it doesn't need the unknown image spectrum S_f — only noise variance and gamma.",
            "follow_up_question": "At what value of |H(u,v)|^2 does the Wiener gain equal 0.5?",
            "weak_topic": "Image Restoration Filters",
        },
    ),
    (
        "DIP: Morphological Order & Region Filling SE",
        "Strict",
        "CSE472s Week 6: Binary image with isolated white specks outside and black pinholes inside; iterative region filling X_k = (X_{k-1} + B) intersect A^c.",
        "Does the order of Opening and Closing matter here, and why must Region Filling use a 4-connected cross SE instead of a 3x3 square?",
        "Opening and Closing give the same result either way, and a 3x3 square just fills faster.",
        {
            "score_out_of_10": 1,
            "verdict": "Incorrect",
            "missing_concept": "Order matters critically! Open first to remove white background specks; closing first dilates specks and can glue them permanently to the object. In Region Filling, a 3x3 all-1s SE leaks diagonally through an 8-connected boundary — you MUST use a 4-connected cross SE.",
            "ready_to_say_answer": "Yes — Open and Close do not commute. You must Open first to erase isolated white specks before Closing fills the black pinholes; Closing first puffs specks up and can merge them onto the object. Region Filling must use a 4-connected cross SE so dilation doesn't leak diagonally through an 8-connected boundary.",
            "follow_up_question": "In Hit-or-Miss transform, why isn't plain erosion A erode B1 enough?",
            "weak_topic": "Morphological Image Processing",
        },
    ),
    (
        "DIP: Canny Nonlinearity & Hough Voting",
        "Strict",
        "CSE472s Weeks 7-8: 4-step Canny edge detector and polar Hough Transform x cos(theta) - y sin(theta) = d.",
        "Can Canny be collapsed into a single linear convolution kernel? And how does gradient orientation cut Hough voting?",
        "No, Canny is nonlinear because of Non-Maximum Suppression and hysteresis thresholding. Gradient angle restricts each edge point to 1 theta bin instead of voting across all theta bins.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Clean, accurate answer! Mention briefly that only Step 1 (DoG) is linear, and add what happens if Hough bins are too fine vs too coarse.",
            "ready_to_say_answer": "No — although Step 1 (Derivative of Gaussian) is linear, Non-Maximum Suppression and hysteresis thresholding (T_high, T_low) are nonlinear, so Canny cannot collapse into one kernel. Knowing gradient orientation limits each edge point to 1 vote in one theta bin instead of O(N_theta) votes.",
            "follow_up_question": "Why use polar (d, theta) instead of slope-intercept (m, b) for line detection?",
            "weak_topic": "Canny & Hough Transform",
        },
    ),
    # --- Software Project Management (SPM: Metrics, COCOMO II, Estimation, AOA/AON, Scrum) ---
    (
        "SPM: Function Points & DRE",
        "Strict",
        "SPM Lecture 3: EI, EO, EQ, ILF, EIF/ELF with 14 VAF factors; DRE = (1 - Customer Defects / Total Defects) * 100.",
        "Why use Function Points instead of LOC to size a project, and how do you measure QA effectiveness before release?",
        "Function Points are independent of the programming language and measure user-facing functionality. DRE measures what percent of defects were caught before reaching the customer.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Very clean. Add the 5 information-domain counts (EI, EO, EQ, ILF, EIF) and the exact DRE formula.",
            "ready_to_say_answer": "Function Points are language-independent and size logical functionality using EI, EO, EQ, ILF, and EIF adjusted by 14 VAF factors. QA effectiveness is measured with Defect Removal Efficiency: DRE = (1 - Customer Defects / Total Defects) * 100.",
            "follow_up_question": "How does Cost of Quality (CoQ) differ from Cost of Poor Quality (CoPQ)?",
            "weak_topic": "Software Metrics & Quality",
        },
    ),
    (
        "SPM: COCOMO II Stages & Reuse",
        "Strict",
        "SPM Lecture 5: COCOMO II stage models and Application Composition NOP = OP * (100 - %reuse) / 100.",
        "Which COCOMO II model is used during active software construction, and how does Application Composition account for reused components?",
        "Early Design is for coding, and you subtract reused lines from Object Points.",
        {
            "score_out_of_10": 3,
            "verdict": "Needs Work",
            "missing_concept": "Wrong stage model and wrong formula! Construction/implementation uses the **Post-Architecture Stage Model** (Early Design is architectural stage). Application Composition uses **New Object Points**: NOP = OP * (100 - %reuse) / 100, then Effort = NOP / PROD.",
            "ready_to_say_answer": "The Post-Architecture Stage Model is used during active construction. Application Composition (early prototyping) computes Object Points from weighted Screens, Reports, and 3GL components, adjusts for reuse via NOP = OP * (100 - %reuse) / 100, then divides by PROD to get effort in person-months.",
            "follow_up_question": "Which two factors classify a Screen or Report as Simple, Medium, or Difficult?",
            "weak_topic": "COCOMO II Estimation",
        },
    ),
    (
        "SPM: Problem-Based vs Process-Based",
        "Strict",
        "SPM Lecture 4: PERT 3-point formula S = (S_opt + 4*S_m + S_pess) / 6 and scope gate questions.",
        "What is the difference between Problem-Based and Process-Based estimation, and what two questions come right after defining scope?",
        "Problem-Based estimates size per module with PERT 3-point and divides by productivity; Process-Based estimates effort directly per activity. After scope, we ask if we can build it and if it's feasible.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Crisp and accurate — optionally mention the 4 feasibility dimensions (Technology, Finance, Time, Resources).",
            "ready_to_say_answer": "Problem-Based Estimation decomposes functions to size LOC/FP with S = (S_opt + 4*S_m + S_pess)/6 and divides by productivity. Process-Based decomposes by functions and engineering activities to estimate effort directly. Right after scope, ask: 'Can we build software to meet this scope?' and 'Is the project feasible?'",
            "follow_up_question": "If a team lacks the hardware infrastructure, which of the 4 feasibility dimensions fails?",
            "weak_topic": "Estimation & Feasibility",
        },
    ),
    (
        "SPM: AOA Dummy Activity vs AON",
        "Strict",
        "SPM Lecture 7: Activity-on-Arrow (AOA) vs Activity-on-Node (AON) network diagrams.",
        "When are you forced to add a dashed dummy activity in AOA, and how does AON avoid it?",
        "Just when you have too many arrows to draw neatly.",
        {
            "score_out_of_10": 2,
            "verdict": "Incorrect",
            "missing_concept": "It's a dependency-logic rule, not neatness! In AOA, if task C depends only on A while task D depends on A and B, merging A and B into one node would create a false dependency — so you add a 0-duration dashed dummy arrow. AON avoids this because nodes are tasks and arrows are dependencies.",
            "ready_to_say_answer": "In AOA, you must insert a 0-duration dashed dummy activity when one task depends only on predecessor A while another depends on both A and B, preventing a false dependency. AON needs no dummy arrows because tasks are boxes and dependencies are direct arrows.",
            "follow_up_question": "In Scrum, who shields the team from mid-sprint interruptions and who decides if a feature enters the Product Backlog?",
            "weak_topic": "Network Diagrams (AOA/AON)",
        },
    ),
    # --- Design & Analysis of Algorithms (CSE431s: DominoTiling, D&C, Greedy/DP, MaxFlow) ---
    (
        "DAA: DominoTiling n=8 vs n=7",
        "Final Boss",
        "Course Project DominoTiling.java: brute-force backtracking reported as O(n^2 * 2^(n^2/2)).",
        "Your report says DominoTiling is O(n^2 * 2^(n^2/2)), which is over 2^31 calls for n=8. Why does n=8 finish almost instantly while n=7 stalls?",
        "Because n=8 is an even board so Gomory's theorem guarantees a tiling exists for two opposite-colored missing squares and it finds one quickly; n=7 leaves 47 squares (odd), so no tiling exists and it exhausts the entire search tree before returning false.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Exact textbook defense — Gomory's theorem for even boards vs exhaustive dead-end search for odd n^2 - 2 = 47.",
            "ready_to_say_answer": "By Gomory's theorem, any even n x n board missing two opposite-colored squares has a valid tiling, so backtracking hits a valid base case almost immediately among millions of solutions. On odd n=7, n^2 - 2 = 47 is odd, so no tiling exists and the algorithm must exhaust every dead-end branch before returning false.",
            "follow_up_question": "What happens if you remove two same-colored squares on an even 4x4 board?",
            "weak_topic": "Backtracking & Complexity Bounds",
        },
    ),
    (
        "DAA: Adjacent-Swap Lower Bound",
        "Strict",
        "D&C adjacent-swap exam problem (2n binary digits / 3n shapes) allowing only swap(A[k], A[k-1]).",
        "Your D&C recurrence looks like O(n log n) via Master Theorem Case 1 — why is the worst-case number of physical swaps still Theta(n^2)?",
        "Because recursion has some overhead in the combine step.",
        {
            "score_out_of_10": 2,
            "verdict": "Incorrect",
            "missing_concept": "Overhead isn't the reason — inversion count is! One adjacent swap removes at most 1 inversion. A reversed 3n array has 3n^2 inversions, so the combine recurrence is S(N) = 2S(N/2) + Theta(N^2) -> Theta(n^2) (Master Theorem Case 2).",
            "ready_to_say_answer": "Each adjacent swap fixes at most one inversion, and a reversed array has Theta(n^2) inversions (n^2 for 2n binary, 3n^2 for 3n shapes). So the true physical swap recurrence is S(N) = 2S(N/2) + Theta(N^2), which gives Theta(n^2) by Master Theorem Case 2.",
            "follow_up_question": "In the combine loop while k > left, when do you compare with < versus >?",
            "weak_topic": "Master Theorem & Lower Bounds",
        },
    ),
    (
        "DAA: Dijkstra vs Negative Edges & DP",
        "Strict",
        "Lecture 4 (Greedy Dijkstra) vs Lecture 8 (DP Multistage Graph).",
        "Why does Dijkstra fail on negative edge weights, and how does DP avoid that greedy trap on a multistage graph?",
        "Dijkstra locks in vertices greedily and permanently assuming weights are >= 0, so a later negative edge can create a shorter path to an already-finalized vertex. DP checks future stage costs systematically instead of committing early.",
        {
            "score_out_of_10": 9,
            "verdict": "Strong",
            "missing_concept": "Clear and accurate — mention the keyword 'irrevocable' greedy choice for maximum sharpness.",
            "ready_to_say_answer": "Dijkstra's greedy choice is irrevocable: once a vertex is finalized, it assumes no remaining path can be shorter because all weights are non-negative. A negative edge breaks that invariant. DP avoids committing prematurely by evaluating optimal subproblem costs across stages.",
            "follow_up_question": "How does MaxAdjDiff DP run in Theta(n) time and Theta(1) space instead of a 2D table?",
            "weak_topic": "Greedy vs Dynamic Programming",
        },
    ),
    (
        "DAA: MaxFlow Backward Edge vs LP",
        "Strict",
        "Lab 05 MaxFlow (Ford-Fulkerson residual matrix R) and Assignment 4 (LP vs MaxFlow).",
        "Why add delta to the backward residual edge R[v][u] in MaxFlow, and when should you use Linear Programming instead of MaxFlow?",
        "R[v][u] creates an undo edge so later augmenting paths can redirect earlier suboptimal flow. You switch to LP when edge costs, budgets, minimum quotas, or multiple sources/sinks matter.",
        {
            "score_out_of_10": 10,
            "verdict": "Strong",
            "missing_concept": "Spot on — both the residual 'undo' intuition and the exact distinction between pure throughput (MaxFlow) and cost/constraint optimization (LP).",
            "ready_to_say_answer": "Adding delta to R[v][u] creates an undo (backward) residual edge so future augmenting paths can cancel and reroute suboptimal flow. Use Linear Programming instead of MaxFlow whenever edge costs, budgets, quotas, or multiple sources/sinks exist — MaxFlow only maximizes single-source-to-single-sink throughput.",
            "follow_up_question": "Why is Ford-Fulkerson on an adjacency matrix written as O((F+1)V^2)?",
            "weak_topic": "Max Flow & Linear Programming",
        },
    ),
]


def format_user_prompt(context: str, difficulty: str, question: str, student_answer: str) -> str:
    return (
        f"Difficulty: {difficulty} TA\n"
        f"Project Context:\n{context}\n\n"
        f"TA Question: {question}\n"
        f"Student Answer: {student_answer}\n\n"
        "Grade the student strictly and return JSON only."
    )


def to_chat_record(item: tuple) -> dict:
    topic, difficulty, context, question, student_answer, label = item
    return {
        "topic": topic,
        "difficulty": difficulty,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": format_user_prompt(context, difficulty, question, student_answer),
            },
            {"role": "assistant", "content": json.dumps(label, ensure_ascii=False)},
        ],
    }


def make_difficulty_variant(item: tuple, new_diff: str) -> tuple:
    """Create a mild prompt variation across TA difficulty tags while keeping labels accurate."""
    topic, _old_diff, context, question, student_answer, label = item
    new_label = dict(label)
    score = new_label["score_out_of_10"]
    if new_diff == "Final Boss" and 2 <= score <= 7:
        new_label["score_out_of_10"] = max(1, score - 1)
        if new_label["score_out_of_10"] <= 4 and new_label["verdict"] == "Partially Correct":
            new_label["verdict"] = "Needs Work"
    elif new_diff == "Chill" and 2 <= score <= 7:
        new_label["score_out_of_10"] = min(8, score + 1)
        if new_label["score_out_of_10"] >= 5 and new_label["verdict"] == "Needs Work":
            new_label["verdict"] = "Partially Correct"
    return (topic, new_diff, context, question, student_answer, new_label)


def main():
    out_dir = Path(__file__).parent
    rng = random.Random(42)

    items = list(RAW_EXAMPLES)
    rng.shuffle(items)

    # Hold out 8 clean core scenarios for honest Base vs. Fine-Tuned evaluation
    eval_items = items[:8]
    train_core = items[8:]

    # Expand train set across difficulty modes (Chill / Strict / Final Boss)
    # so the model learns how difficulty changes strictness slightly (~110 examples total).
    train_items = list(train_core)
    for it in train_core:
        orig_diff = it[1]
        for d in ("Chill", "Strict", "Final Boss"):
            if d != orig_diff and rng.random() < 0.7:
                train_items.append(make_difficulty_variant(it, d))
    rng.shuffle(train_items)

    train_path = out_dir / "ta_train.jsonl"
    eval_path = out_dir / "ta_eval.jsonl"

    with open(train_path, "w", encoding="utf-8") as f:
        for it in train_items:
            f.write(json.dumps(to_chat_record(it), ensure_ascii=False) + "\n")

    with open(eval_path, "w", encoding="utf-8") as f:
        for it in eval_items:
            f.write(json.dumps(to_chat_record(it), ensure_ascii=False) + "\n")

    print(f"Wrote {len(train_items)} training examples -> {train_path}")
    print(f"Wrote {len(eval_items)} held-out eval examples -> {eval_path}")


if __name__ == "__main__":
    main()
