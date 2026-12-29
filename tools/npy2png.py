import sys,numpy as np; from PIL import Image
for f in sys.argv[1:]: Image.fromarray(np.load(f)).save(f[:-4])
