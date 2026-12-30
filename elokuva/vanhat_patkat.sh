#!/bin/bash
# Shortsia S1 varten: piirretyn postikorttiversion (git f3d16e0) kohtaukset terävinä, 24 ruutua/s, kansioon build/shorts/vanha/patkat. Noin minuutti.
set -e
W=build/shorts/vanha; mkdir -p $W/patkat $W/build
git archive f3d16e0 visual render package.json annotations | tar -x -C $W
J=$(cygpath -w "$PWD"); [ -d $W/build/kullervo1 ] || cmd //c "mklink /J $J\\build\\shorts\\vanha\\build\\kullervo1 $J\\build\\kullervo1"      # linkki poistetaan komennolla rmdir ennen kansion poistoa
sed -i "s/const FPS = 30;/const FPS = 24;/; s/'-crf', '18'/'-crf', '12'/"' ; s/`w${slot}`)/`w${slot}${process.env.OMA || ""}`)/' $W/render/render.mjs
cd $W
p() { [ -f patkat/$1.mp4 ] || OMA=$4 node render/render.mjs --data build/kullervo1 --koko 3414x1920 --start $2 --end $3 --quality 96 --out patkat/$1.mp4 > patkat/$1.log 2>&1; }
( p laituri 13.0 15.2 a; p juna 77.6 79.6 a; p pysakki 310.2 311.6 a ) &
( p tuuli 206.0 207.6 b; p yo 223.4 224.8 b; p ovi 655.2 656.8 b ) &
( p kirjoittaa 730.2 731.8 c; p laituri2 24.0 26.2 c ) &
( p tunturi 174.5 176.7 d; p huuto 679.0 681.2 d ) &
wait; ls patkat/*.mp4 | wc -l
