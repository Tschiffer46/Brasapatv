import bpy,numpy as np,sys,os
for f in sys.argv[1:]:
    i=bpy.data.images.load(os.path.abspath(f)); i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1][...,[2,1,0,3]]; np.save(f[:-4]+'.npy',a); print(f,a.shape,a[...,3].mean(),a[...,:3].max())
