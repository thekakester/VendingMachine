from machine import Pin, UART
# This is a simple program that reads from a keypad and echos
# the keypress over UART to the master microcontroller
# Avoid adding any logic to this code, leave that to the master

# Keypad pinout
# The keypad has 2 ribbon cables, and we assigned the following pin numbers
# +------+
# |      |
# |      +----------- 1
# |  K   +----------- 2
# |  E   +----------- 3
# |  Y   +----------- 4
# |  P   +----------- 5
# |  A   +----------- 6
# |  D   +----------- 7
# |      +----------- 8
# |      +----------- 9
# |      +----------- 10
# |      +----------- 11
# |      +            NC
# |      +----------- 13
# |      |
# |      |
# |      |
# |      |
# |      |
# |      +----------- 14
# |      +----------- 15
# |      +----------- 16
# |      +----------- 17
# |      +----------- 18
# |      +----------- 19
# |      +----------- 20
# |      +----------- 21
# |      +----------- 22
# |      +----------- 23
# |      +----------- 24
# |      +            NC
# |      +----------- 16
# +------+
#
#
#
# There are 3 "sets" (columns) of buttons.  When the following pin combinations
# are touching, an input is generated
# +-----------------------------------+
# | Input | Common Pin | Matching Pin |
# |-----------------------------------+
# | "2"   |     26     |       1      |
# | "4"   |     26     |       20     |
# | "6"   |     26     |       21     |
# | "8"   |     26     |       22     |
# | "10"  |     26     |       23     |
# | "12"  |     26     |       24     |
# | "14"  |     26     |       25     |
# +-----------------------------------+
# | "1"   |     11     |       2      |
# | "3"   |     11     |       13     |
# | "5"   |     11     |       14     |
# | "7"   |     11     |       16     |
# | "9"   |     11     |       17     |
# | "11"  |     11     |       18     |
# | "13"  |     11     |       19     |
# +-----------------------------------+
# | "A"   |     3      |       4      |
# | "B"   |     3      |       5      |
# | "C"   |     3      |       6      |
# | "D"   |     3      |       7      |
# | "E"   |     3      |       8      |
# | "F"   |     3      |       9      |
# | "G"   |     3      |       10     |
# +-----------------------------------+
#Wiring diagram
#Connect the pins of the keypad to the gpio pins of the pico.
# This transmits data over uart on pin gp0
# +-------------------------------------+
# | KeyPad Pin | Pico Pin | KeypadInput |
# +-------------------------------------+
# |     1      |    gp1   |     "2"     |
# |     2      |    gp2   |     "1"     |
# |     3      |    gp3   |    common   |
# |     4      |    gp4   |     "A"     |
# |     5      |    gp5   |     "B"     |
# |     6      |    gp6   |     "C"     |
# |     7      |    gp7   |     "D"     |
# |     8      |    gp8   |     "E"     |
# |     9      |    gp9   |     "F"     |
# |     10     |    gp10  |     "G"     |
# |     11     |    gp11  |    common   |
# |     -      |     -    |      -      |
# |     13     |    gp12  |     "3"     |
# |     14     |    gp13  |     "5"     |
# |     -      |     -    |      -      |
# |     16     |    gp14  |     "7"     |
# |     17     |    gp15  |     "9"     |
# |     18     |    gp16  |     "11"    |
# |     19     |    gp17  |     "13"    |
# |     20     |    gp18  |     "4"     |
# |     21     |    gp19  |     "6"     |
# |     22     |    gp20  |     "8"     |
# |     23     |    gp21  |     "10"    |
# |     24     |    gp22  |     "12"    |
# |     -      |    -     |      -      |
# |     25     |    gp26  |     "14"    |
# |     26     |    gp27  |    common   |
# +-------------------------------------+


#Given a gpio pin as an index, this will return the char/num pressed on they keypad in the form of a number
lookupDict = [0,2,1,0,ord("A"),ord("B"),ord("C"),ord("D"),ord("E"),ord("F"),ord("G"),0,3,5,7,9,11,13,4,6,8,10,12,0,0,0,14,0]

print("Keypad controller booted")
uart = UART(0, baudrate=9600, tx = Pin(0))

# Initialize GPIO pins 1-22, 26 and 27 as inputs
pinList = list()
for pin_num in range(0,28):
    #Don't initialize the following pins.  They have other uses, like UART, common pins (output), etc
    if pin_num in [0,3,11,23,24,25,27]:
        pinList.append(None)
        continue
    pinList.append(Pin(pin_num, Pin.IN, Pin.PULL_UP))


# Initialize GPIO pins for common and set them low
# This means that when we press one of the keypad buttons, it will connect
# that pin to GND (aka the common pin)
# We could have wired these to dedicated GND pins, but doing it this way made wiring simpler
common1 = Pin(3, Pin.OUT)
common2 = Pin(11, Pin.OUT)
common3 = Pin(27, Pin.OUT)
common1.value(0)
common2.value(0)
common3.value(0)

#Used to make sure we only transmit buttons when they are pressed once
#instead of repeatedly sending them when a button is held down
lastButtonPressed = 0

#Main loop
while True:
    somethingPressed = False #If we're not pressing anything at all, we reset lastButtonPressed
    
    #Loop over all of our input pins to see if a keypad button is pressed
    for i in range(28):
        pin = pinList[i]
        
        #Skip all the "non-input" gpio pins that are scattered about
        if pin is None:
            continue
        
        #If the gpio pin is low, a keypad button was pressed
        if (pin.value() == 0):
            somethingPressed = True
            
            keypadVal = lookupDict[i] #Maps the gpio pin to a keypad code
            
            #Only do something if this is a new press, and not just holding down the button
            if keypadVal != lastButtonPressed:
                lastButtonPressed = keypadVal
                print(keypadVal) #Debug printout
                uart.write(keypadVal.to_bytes(1,"big")) #Send this code to the master
                
    #If no key is being pressed, reset our last key pressed 
    if not somethingPressed:
        lastButtonPressed = 0

            
    
