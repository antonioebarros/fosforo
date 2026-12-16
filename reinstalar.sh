#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$(id -u)" = 0 ]; then
    echo 'Execute como usuário comum dentro do KDE Plasma.'
    exit 1
fi
faltam=""
for pkg in python3-pyqt5 libqt5svg5 libkf6service-bin plasma-workspace kwin-common kde-style-breeze-data kf6-breeze-icon-theme libkf6config-bin qdbus-qt6; do
    if [ "$(dpkg-query -W -f='${db:Status-Status}' "$pkg" 2>/dev/null || true)" != installed ]; then
        faltam="$faltam $pkg"
    fi
done
if [ -n "$faltam" ]; then
    echo "Dependências ausentes: $faltam"
    sudo apt-get update
    sudo apt-get install $faltam
fi
/usr/bin/python3 instalar.py
exec /usr/bin/python3 fosforo.py
