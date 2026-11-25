#!/bin/bash
# Mustafa Jamal Build Script
sudo debootstrap --arch=amd64 trixie /mnt/mustafa http://deb.debian.org/debian
chroot /mnt/mustafa apt update
chroot /mnt/mustafa apt install -y xfce4 xfce4-goodies zram-tools network-manager-gnome bluez blueman firefox-esr arc-theme papirus-icon-theme
# Konfiguriere ZRAM
echo 'ALGORITHM=lz4' > /mnt/mustafa/etc/default/zramswap
# Setze Dark Theme
chroot /mnt/mustafa xfconf-query -c xfwm4 -p /general/theme -s Arc-Dark