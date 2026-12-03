import sys,glob
from PIL import Image
for f in glob.glob(sys.argv[1]+'/20*/*.png'):
    Image.open(f).convert('RGB').quantize(256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG).save(f,optimize=True)
