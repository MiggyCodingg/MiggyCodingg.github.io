# MiggyCodingg.github.io
EE021 Midterm Project: Microcontroller digital synthesizer. Made using breadboard, wires, Pico W2 microcontroller, potentiometer, piezo speaker, OLED screen to change, play and display waves. Uses MicroPython to make, change, display and record frequencies. Also uses Python to analyze and store frequencies in files, as well as graphing the waves.
This project was made using the official Pi Pico extension in VS Code, as well as Thonny.

main.py - Program loaded on the Pico that analyzes signals, plays and displays frequency. Works mostly by itself.
recieve_data.py - Program that reads outputs and sends inputs to and from main.py when connected to a computer. Records data on wave.txt. Uses matplotlib to graph the frequency as a wave.

