# II osan oma jono: enintään yksi Blender kerrallaan (sovittu I osan istunnon kanssa 27.12.2026). Sama kutsu kuin elokuva/aja.sh.  osa2/yksi.sh ../osa2/.../skripti.py <ulos> <odotus_s> <arvot>
V=build/osa2/vuoro; while [ -e build/osa2/yoajo ]; do sleep 5; done
until mkdir $V 2>/dev/null; do [ -n "$(find $V -maxdepth 0 -mmin +40 2>/dev/null)" ] && rmdir $V 2>/dev/null; sleep 2; done
trap 'rmdir $V 2>/dev/null' EXIT; BMAX=4 ./elokuva/aja.sh "$@"
