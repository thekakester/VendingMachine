from pico_i2c_lcd import I2cLcd
from machine import I2C
from machine import Pin
from machine import UART
import utime as time
import uselect
import sys


#Pinout         ____
#              |    | 
#         +----+____+-----+
#        -|0           VCC|- LCD VCC
#        -|1             V|-
#        -|G             G|- LCD GND
#   Row A-|2           3en|-
#   Row B-|3           3v3|-
#   Row C-|4           Vrf|-
#   Row D-|5            28|- 
#        -|G             G|-
#   Row E-|6            27|-
#   Row F-|7            26|-
#   Row G-|8           RUN|-
#   Empty-|9            22|-
#        -|G             G|-
#   Col 1-|10           21|-Col 8
#   Col 2-|11           20|-Col 7
#   Col 3-|12           19|-Col 6
#   Col 4-|13           18|-Col 5
#        -|G             G|- Buzzer-
# LCD SDA-|14           17|- Buzzer+
# LCD SCL-|15           16|-
#         +---------------+   


#Init I2C on pins 14/15 (I2C1 bus)
i2c = I2C(id=1,scl=Pin(15),sda=Pin(14),freq=100000)
lcd = I2cLcd(i2c, 0x27, 2, 16) #2x16 LCD on channel 0x27

keypadUart = UART(0, baudrate=9600, tx=Pin(0), rx=Pin(1))

#Command buffer, used for debug menu
cmdBuff = ""

rows = [Pin(i, Pin.OUT) for i in range(2,9)]  #Rows A-G
cols = [Pin(i, Pin.OUT) for i in [10,11,12,13,18,19,21,20]] #Cols 1-8 

#SELECTION
selectedRow = 0
selectedCol = 0

#Make sure all relays are "HIGH", which disables the relays
for row in rows:
    row.on();
for col in cols:
    col.on()
    

#Buzzer startup, beep a few times
buzzer = Pin(17, Pin.OUT)
for i in range(3):
    buzzer.on() 
    time.sleep(0.1)
    buzzer.off()
    time.sleep(0.1) 

    
#for row in rows:
#    row.off() #Activate this row by setting the pin low
#    for col in cols:
#        col.off() #Activate this col by setting the pin low
#        time.sleep(0.1)
#        col.on() #Deactive this col
#    row.on() #Deactivate this row
time.sleep(1)

def vend(row,col):
    global selectedRow
    global selectedCol
    
    #Put message on the screen that we're vending
    lcd.clear()
    lcd.move_to(0,0)
    lcd.putstr("Vending")
    lcd.move_to(0,1)
    lcd.putstr(chr(row) + str(col))
    
    #Beep a few times
    for i in range(5):
        buzzer.on()
        time.sleep(0.05)
        buzzer.off()
        time.sleep(0.05)
    
    #Actually vend something
    rowInt = selectedRow - ord('A') #Convert "A-G" to "0-6"
    colInt = selectedCol - 1;       #Change our "1-8" range into "0-7" array index
    
    #ENABLE vending motors
    try:
        rows[rowInt].off() #Enable the row (Active low)
        cols[colInt].off() #Enable the col (active low)
    except:
        pass
    
    time.sleep(5)
    
    #DISABLE vending motors
    try:
        rows[rowInt].on(); #Disable the row
        cols[colInt].on() #Disable the col
    except:
        pass
    
    
    #Reset our selection
    selectedRow = 0
    selectedCol = 0
    
    #Clear out the uart buffer in case the user pressed butons during the vend
    while keypadUart.any():
        keypadUart.read()
    
    #Go back to the home screen
    lcdHome()

def lcdHome():
    #Print LCD Message
    lcd.clear()
    lcd.move_to(0,0)
    lcd.putstr('Get free snacks!')
    lcd.move_to(0,1) 
    lcd.putstr('   ...eventually')

def processCommand(s):
    global cmdBuff
    
    #Only process single-character additions
    if len(s) > 1 or len(s) == 0: return
    
    #Add this to the beginning of our string
    #Note: This results in our commands being "backwards"
    cmdBuff = s + cmdBuff;
    
    #If our string is too long, chop characters off the end
    if len(cmdBuff) > 16:
        cmdBuff = cmdBuff[0:15]
        
    #Check if this is a valid command
    #Reminder, commands are "backwards"
    if cmdBuff.startswith("FEEBDAEDFEEBDAED"): #DeadBeef x2
        lcd.move_to(0,0)
        lcd.putstr("Secret Menu")
        return True
    
    if cmdBuff.startswith("EGABBAC"): #Cabbage
        lcd.move_to(0,0)
        lcd.putstr("My cabbages!")
        for i in range(1,150):
            delay = 1.0 / i
            if delay < 0.01:
                delay = 0.01
            buzzer.on()
            time.sleep(delay)
            buzzer.off()
            time.sleep(delay)
        return True
    
    if cmdBuff.startswith("GGE"): #Egg
        lcd.move_to(0,0)
        lcd.putstr("Congrats! you")
        lcd.move_to(0,1)
        lcd.putstr("found an egg!")
        return True
    
    #No command has been hit, treat vending like normal
    return False
        

def updateSelection(key):
    global selectedRow
    global selectedCol
    
    #Skip dummy entries
    if key == 0: return;
    
    #Convert the key into a printable character
    buttonString = "{" + str(key) + "}"
    
    #Check if key is valid
    if (key >= 1 and key <= 14):
        selectedCol = key
        buttonString = str(key)
    if (key >= ord('A') and key <= ord('G')):
        selectedRow = key
        buttonString = chr(key)
        
    #Beep for feedback
    buzzer.on()
    time.sleep(0.1)
    buzzer.off()
    
    #Update the LCD to show selection
    lcd.clear()
    lcd.move_to(0,0)
    lcd.putstr("Pushed " + buttonString)
    
    #If the user entered a password/command, don't process vends
    if processCommand(buttonString):
        return
 
    
    lcd.move_to(0,1)
    if selectedRow != 0:
        lcd.putstr(chr(selectedRow) + " ")
    if selectedCol != 0:
        lcd.putstr(str(selectedCol))
    
    
    #If we have a full selection, trigger a vend
    if selectedRow != 0 and selectedCol != 0:
        vend(selectedRow,selectedCol)

#Show the home menu on the screen
lcdHome()

#Simulated EEPROM

#MAIN LOOP
lastButtonPressTime = 0;
while True:
    #Ask keypad if it has a letter
    if keypadUart.any():
        lastButtonPressTime = time.ticks_ms()
        updateSelection(keypadUart.read()[0])
    
    
    #DEBUG: Simulate keypad with keyboard
    #Nonblocking read character
    #Yes, this is super ugly, but I spent a lot of time looking for a better way.
    #MicroPython isn't easy to do non-blocking reads
    list = uselect.select([sys.stdin], [], [], 0.01)
    if list[0]:
        lastButtonPressTime = time.ticks_ms()
        c = ord(sys.stdin.read(1))  #Read a character from stdin, and convert it to a byte (0-255)
        if c >= ord('0') and c <= ord('9'):
            c -= ord('0')
        
        #Convert lower case to uppercase
        if c >= ord('a') and c <= ord('z'):
            c = c - ord('a') + ord('A')
        
        #Process anything that isn't a newline
        if c != ord('\r') and c != ord('\n'):
            updateSelection(c)
        
    elapsed = time.ticks_ms() - lastButtonPressTime
    if elapsed > 5000 and lastButtonPressTime != 0:
        lcdHome()
        lastButtonPressTime = 0 #Avoid constantly refreshing the screen

    time.sleep(0.01)





    
