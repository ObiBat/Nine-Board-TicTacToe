#!/bin/bash
echo "Compiling Game..."
g++ -o game main.cpp

if [ $? -ne 0 ]; then
    echo "Compilation failed!"
    exit 1
fi

echo "Starting Web Server..."
echo "Open http://localhost:5000 in your browser."
python3 server.py
