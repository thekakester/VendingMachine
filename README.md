# Raspberry Pi Pico Vending Machine Controller

This project contains the MicroPython code used to control a snack vending machine with two original, first-generation Raspberry Pi Pico boards (RP2040).

The machine reuses its original keypad and vending hardware. One Pico reads the keypad, while the other Pico contains the vending logic and controls the relays that power the snack-dispensing screw motors.

## How it works

The two Picos have separate responsibilities:

1. **Keypad reader (bottom Pico)**  
   The Pico connected to the original vending-machine keypad detects button presses and sends each selection to the other Pico over UART. It intentionally contains very little logic.

2. **Snack dispenser (top Pico)**  
   The Pico located closer to the top of the machine receives the keypad input and controls the vending process. It operates the LCD and buzzer, then enables the appropriate relays to run the selected snack screw motor.

In simplified form:

```text
Original keypad
      |
      v
Bottom Pico (KeypadReader)
      |
      | UART
      v
Top Pico (SnackDispenser)
      |
      v
Relay board -> snack dispensing screws
```

The relay outputs are active-low. During a vend, the dispenser selects the appropriate row and column, runs the corresponding motor for approximately five seconds, and then disables the relays again.

## Repository layout

- [`KeypadReader/`](./KeypadReader/) contains the code for the bottom Pico. It reads the original keypad and relays each key press to the dispenser Pico.
- [`SnackDispenser/`](./SnackDispenser/) contains the code for the top Pico. It processes selections and controls the LCD, buzzer, relays, and vending motors.

Each Pico should run the `main.py` file from its respective folder. The `SnackDispenser` folder also contains the LCD support modules required by its main program.

## Making changes

For almost all changes or new features, modify [`SnackDispenser/main.py`](./SnackDispenser/main.py). This is the program on the **top Pico**, and it contains the vending behavior and user-interface logic.

You generally should not need to modify [`KeypadReader/main.py`](./KeypadReader/main.py). The **bottom Pico** is deliberately kept simple: it only reads the keypad and forwards button presses. Keeping application logic out of this program makes the system easier to understand and maintain.

## Hardware notes

- Both controllers are original Raspberry Pi Pico boards.
- Communication between the Picos uses UART at 9600 baud.
- The dispenser Pico controls a relay matrix that enables the snack screw motors.
- Pin assignments and wiring notes are documented in comments at the top of each `main.py` file.
- The firmware is written for MicroPython.

Disconnect power before changing any wiring. The relay board and vending motors may use voltages or currents that should not be connected directly to a Pico GPIO pin.

## Reference photos

### Inside the machine

![Inside of the vending machine showing the controller hardware](./Insides.jpeg)

### Keypad and screen

![Vending machine keypad and screen](./Keypad%20And%20Screen.jpeg)
