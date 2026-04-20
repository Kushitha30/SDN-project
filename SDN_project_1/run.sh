#!/bin/bash

echo "Starting POX controller..."
cd ~/codes/pox
python3 pox.py controller &

sleep 3

echo "Starting Mininet..."
cd ~/codes/sdn_project
sudo mn --custom topo.py --topo simpletopo --controller=remote
