import bpy,sys,numpy as np
for f in sys.argv[sys.argv.index('--')+1:]:
    im=bpy.data.images.load(__import__('os').path.abspath(f)); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a); np.save(f[:-4]+'.npy',a.reshape(h,w,4)[::-1,:,:3].astype('f2'))
