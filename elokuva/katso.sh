#!/bin/bash
# Otoksen liike arkkina: katso.sh kansio otos ulos.jpg [ruutuja] [sarakkeita] [leveys]   (tasavälein koko otos)
D=$1/$2; N=${4:-16}; C=${5:-4}; P=${6:-480}; F=($(ls $D/*.jpg)); n=${#F[@]}; T=$(mktemp -d); for ((i=0;i<N;i++)); do cp "${F[$((i*(n-1)/(N-1)))]}" $T/$(printf %03d $i).jpg; done
ffmpeg -v error -y -framerate 1 -i "$(cygpath -w $T)/%03d.jpg" -vf "scale=$P:-1,tile=${C}x$(((N+C-1)/C)):padding=3" -frames:v 1 -q:v 3 $3; rm -rf $T; echo "$2: $n ruutua -> $3"
