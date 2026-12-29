# novi materijal se siri od prsta, samo po izabranoj povrsini; odsjaj ostatka sobe prelazi postepeno
import cv2,numpy as np,sys
def talas(a,b,maska,kanal,px,py,R,out):
    A,B,m=[cv2.imread(f).astype('f4')/255 for f in(a,b,maska)]; h,w=A.shape[:2]; m=np.clip(m[...,2-kanal],0,1)[...,None]
    rng=np.random.default_rng(6); S=lambda n:cv2.resize(rng.random((max(2,h*n//w)+1,n)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)-.5
    y,x=np.mgrid[:h,:w]; d=np.hypot(x-px*w,y-py*h)/w+S(6)*.060+S(22)*.012
    t=np.clip((R-d)/.016,0,1)[...,None]; t=t*t*(3-2*t); rub=np.exp(-((d-R)/.0022)**2)[...,None]*.42+np.exp(-(np.maximum(R-d,0)/.03)**2)[...,None]*(d<R)[...,None]*.10
    kr=np.array([174,217,255])/255; o=A*(1-t)+B*t; o=o+(kr-o)*np.clip(rub,0,1)*.85; ost=A*.55+B*.45
    cv2.imwrite(out,np.clip((o*m+ost*(1-m))*255,0,255).astype('u1'))
if __name__=='__main__':
    talas('A.png','B.png','maska.png',0,.165,.40,.215,'AB.png'); talas('T.png','T2.png','maskaT.png',0,.22,.41,.25,'TT.png')
