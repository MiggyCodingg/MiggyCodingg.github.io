from machine import Pin, I2C, ADC, PWM
from time import sleep
import ssd1306
import uselect
import sys

# initializing display as i2c using sda and scl pins. i2c lets the microcontroller communicate with the display
i2c = I2C(sda=Pin(16), scl=Pin(17))
display = ssd1306.SSD1306_I2C(128, 64, i2c)
input_col = 0
# initializing pot as a adc pin. adc reads the analog signal from the pot and turns it into digital bits that computers can read
pot = ADC(Pin(26))
# initailizing speaker as a pwm pin. pwm flips digital signals very quickly, effectively making a wave signal
speaker = PWM(Pin(0))
display.rotate(True)
display.poweron()

# setting up non-blocking input, which lets the main loop run while awaiting an input
nonblocking_input = uselect.poll()
nonblocking_input.register(sys.stdin, uselect.POLLIN)

running = True
stop_main = False
user_input = ''

def display_freq(freq):    
    # function for displaying the frequency on the oled screen
    # calculate the height of the bar based on the frequency
    height = int(abs(freq * 0.025))
        
    # clear old bar 
    display.fill_rect(126, 0, 2, 64, 0)
    # makes a 2 pixel wide bar that correlates to the frequency
    display.fill_rect(126, 64 - height, 2, height, 1)
    # scroll 2 pixels to the left
    display.scroll(-2, 0)
    display.show()


def synth():
    # function for the synth loop, runs for a millisecond
    global stop_main
    #global time_running # debugging
    if not stop_main:
        # read the adc signal from the pot 
        pot_raw = pot.read_u16()
        #print('pot raw:', pot_raw) # debugging 

        # convert pot raw adc value to frequency from a 0-2000 Hz range
        frequency = round(pot_raw / (2 ** 16) * 2000)
        frequency = max(0, min(2000, frequency))
        #print(frequency) # debugging
        display_freq(frequency)
        
        # if frequency is too small, turn off speaker to prevent value error
        if frequency <= 5:
            speaker.duty_u16(0)
        else:
            speaker.freq(frequency)
            # set speaker volume
            speaker.duty_u16(32768)

        # clear previous text    
        display.fill_rect(0, 0 , 128, 10, 0)
        # print the frequency in hertz on the oled screen
        display.text(f'freq: {frequency}Hz', 0, 0 ,1)
        display.show()
        
        sleep(.1)
        
        # return the frequency 
        return frequency

def record():
    # function which lets the user run the main loop a certain amount of times while recording the frequency and time, and saves it on a .txt file.
    global running
    global stop_main
    # stops the main synth loop
    stop_main = True
    sleep(.1)
    print('How many seconds would you like to record?')
    recording_time = int(input())
    frequency_list = []
    time_point_list = []
    stop_main = False
    # runs the synth loop for the desired time (converted into milliseconds) while recording the frequency and time in lists
    for i in range(((recording_time * 10) + 1)):
        frequency_list.append(synth())
        # convert time back to seconds
        time_point_list.append(float(i) * 0.1)
        print('Recording...')

    # return both lists together as (frequency, timepoint)
    wave = list(zip(frequency_list, time_point_list))
    # open the file where waves are saved on the pico
    recorded_wave = open('recording.txt', 'w')

    # writes each value in the wave list in a new line like this: frequency, wave
    for freq, time in wave:
        recorded_wave.write(f'{freq},{time}\n')

    recorded_wave.close()
    print('Finished recording!\nWould you like to save this recording? Y or N ')
    save_wave = input()

    if save_wave == 'Y':
        # this print statement tells the recieve_data.py file to start downloading the following print statements
        print('Download started...')
        # open the file with the recording on the pico
        recorded_wave = open('recording.txt', 'r')
        
        # prints out each line in the recorded wave file
        for line in recorded_wave:
            print(line, end='')
    
        # this print statement tells the recieve_data.py file to stop downloading the following print statements
        print('Download finished!')
        
        print('Would you like to:\n1. record again 2. continue 3. exit 4. show the recorded wave and exit')

    # if the user doesnt save the wave, hide option to show the recorded wave
    else:
        print('Would you like to:\n1. record again 2. continue 3. exit')
    while True:
        next_step = input()
        # if user inputs '1', run the record function again
        if next_step == '1':
                record()
                break
        # if user inputs '2', the main loops starts running as usual
        elif next_step == '2':
                running = True
                break
        # if user inputs '3', the speaker and oled screen turn off and the code stops
        elif next_step == '3':
                print('\nExiting...')
                speaker.duty_u16(0)
                display.poweroff()
                sys.exit()
                
        # if user inputs '4' and a wave was saved, the wave data gets plotted, and the next step input runs again
        elif next_step == '4' and save_wave == 'Y':
            print('Plotting...')
            print('\nExiting...')
            speaker.duty_u16(0)
            display.poweroff()
            sys.exit()
            

# function that checks if the user typed something into the terminal
def check_for_input():
    global user_input
    if nonblocking_input.poll(0):
        # read a single letter from the input
        letter = sys.stdin.read(1)
        # when the user hits enter, process the whole input
        if letter == '\n':
            # if user inputs 'record', start recrord function
            if user_input == 'record':
                record()
            # if user inputs 'exit', the speaker and oled screen turn off, and the code stops
            elif user_input == 'exit':
                print('\nExiting...')
                speaker.duty_u16(0)
                display.poweroff()
                sys.exit()
            # clear user_input for next input
            user_input = '' 
        # add typed letter to user_input 
        else:
            user_input += letter 

# show the user insturctions on terminal and oled screen
display.text('Read terminal', 0, 0, 1)
display.text('for instructions', 0, 10, 1)
display.show()
print('INSTRUCTIONS:\nUse the dial to change frequency of the noise.\nTo record a sound, enter "record" (all recordings are saved to "wave.txt")\nTo exit, enter "exit"\nPress enter to start.')
input()
display.fill(0)

while running:
    synth()
    check_for_input()
