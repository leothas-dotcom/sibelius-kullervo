import sys; sys.path.insert(0,'.'); from kit import *
OUT=sys.argv[1]; Q=sys.argv[2] if len(sys.argv)>2 else 'k'
W,H,S=((640,320,12) if Q=='k' else (1200,600,24))
def ikkuna_piilo(o): o.visible_camera=False; return o
