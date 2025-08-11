#!/usr/bin/env bash
# install_dependencies.sh
# Instala todas las dependencias para la Máquina de Reciclaje IoT

set -e

echo "1) Actualizando lista de paquetes..."
sudo apt update

echo "2) Instalando Python y SQLite..."
sudo apt install -y python3 python3-pip sqlite3 python3-sqlite3 python3-tk

echo "3) Instalando librerías de Python necesarias..."
sudo pip3 install RPi.GPIO hx711py

echo "¡Instalación completa!"
