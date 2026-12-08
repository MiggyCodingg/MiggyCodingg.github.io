import serial
import threading
import matplotlib.pyplot as plt
import numpy as np

# initalize the serial port, which will send and receive data from pico
serial_port = serial.Serial('/dev/cu.usbmodem12101', 9600)

def send_inputs():
    # function that sends data from this terminal to the pico via the serial port
    while True:
        # save each input in this terminal to a variable
        user_input = input() + '\n'
        # then send it to the pico
        serial_port.write(user_input.encode('utf-8'))

def download():
    # function that writes the incoming data from pico into wave.txt
    recording = open('wave.txt', 'w')
    while True:
        # save the incoming line from the terminal into a variable
        write_line = serial_port.readline().decode('utf-8').strip()
        #print('line recieved:', write_line) # debugging

        # stop loop when download stops
        if write_line == 'Download finished!':
            break

        # write each incoming line in a new line into the file
        recording.write(write_line + '\n')


    recording.close()
    print('Download finished!')
    print('Recording saved as "wave.txt"!')

def plot_wave():
    # function that strips and splits the wave data and plots it
    frequencies = []
    timepoints = []
    file = open('wave.txt', 'r')
    for line in file:
        # clean the line by removing whitespace
        clean_line = line.strip()
        # split by the comma and convert to integers
        freq, time = clean_line.split(',')
        # add the value to the lists
        frequencies.append(int(freq))
        # convert from seconds to milliseconds
        timepoints.append(float(time))

    # make the wave using this equation: y(time)=sin(2*pi*frequency*time)
    # the sample rate of the picos adc pin is 5–10 kHz/s
    sample_rate = 10
    wave = []
    seconds = []
    phase = 0

    # enumerate gets the index and value from the list of frequencies
    for i, freq in enumerate(frequencies):
        # makes a sample for every recorded frequency
        samples_per_point = int(sample_rate * 0.1)

        # make each samples timepoint
        for x in range(samples_per_point):
            t = timepoints[i] + x / sample_rate
            # calculate the waves amplitude and add to the wave list
            wave.append(np.sin(phase))
            # add the time to the seconds list
            seconds.append(t)
            # update the phase that the wave is in
            phase += 2 * np.pi * freq / sample_rate
        
    # configuring and plotting the graph
    plt.figure(figsize=(12, 5)) 
    plt.plot(seconds, wave)
    plt.title('Wave from Recorded Frequencies')
    plt.xlabel('Time (seconds)')
    plt.ylabel('Amplitude')
    plt.grid(True)
    plt.tight_layout()
    print('Showing graph! Close window to exit.')
    plt.show()
    exit()
    


# start sending the inputs from this terminal to the picos terminal
input_thread = threading.Thread(target=send_inputs, daemon=True)
input_thread.start()

while True:
    # read and print the line from the picos terminal
    line = serial_port.readline().decode('utf-8').strip()
    # print out the lines from the picos terminal to this terminal
    print(line)
    # if user chooses to save a recording, the main.py file sends 'Download started' to let this file start the download function
    if line == 'Download started...':
        download()

    # if user chooses to show a wave, the main.py file sends 'Plotting...' to let this file start the plot_wave function
    if line == 'Plotting...':
        plot_wave()
        
        

    
