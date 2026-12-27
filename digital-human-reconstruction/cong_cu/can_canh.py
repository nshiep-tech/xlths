"""Ve can canh khong can trinh duyet: squat 4 goc + ban tay 4 goc.  python cong_cu/can_canh.py mo_hinh.glb ra.png"""
import sys; glb,out=sys.argv[1:3]; sys.argv=['x',glb,'-']; sys.path.insert(0,'chuyen_dong')
from xem_vai import *
Z=lambda x=0,y=0,z=0:(Ro.from_euler('z',z,degrees=True)*Ro.from_euler('y',y,degrees=True)*Ro.from_euler('x',x,degrees=True)).as_matrix()
def squat(q):
    L={'pelvis':Z(32*q),'spine_01':Z(4*q),'spine_02':Z(2*q),'spine_03':Z(-4*q),'neck_01':Z(-12*q),'head':Z(-14*q)}; sc={}
    for s,k in(('_l',1),('_r',-1)):
        L['thigh'+s]=Z(-120*q,k*10*q,k*9*q);L['calf'+s]=Z(108*q);L['foot'+s]=Z(-20*q,0,-k*6*q);L['upperarm'+s]=Z(-72*q,0,-k*14*q);L['lowerarm'+s]=Z(-14*q)
        for b in('thigh','calf','upperarm','lowerarm'): r=Ro.from_matrix(L[b+s]).as_rotvec();L[b+'_half'+s]=Ro.from_rotvec(r/2).as_matrix();sc[b+'_half'+s]=1/np.cos(np.linalg.norm(r)/4)
        for i,n in enumerate(('index','middle','ring','pinky')):
            for j,a in((1,62),(2,78),(3,48)): L[f'{n}_0{j}{s}']=Z(0,0,-k*a*.12)
    return L,sc
def cam(parts,yaw,el,c,mm,wh):
    y,e=np.radians(yaw),np.radians(el);f=np.array([np.sin(y)*np.cos(e),-np.cos(y)*np.cos(e),np.sin(e)]);r=np.array([np.cos(y),np.sin(y),0]);u=np.cross(r,-f)*1.; u=u if u[2]>=0 else -u
    return draw(parts,lambda V:(np.c_[(V-c)@r/mm+wh[0]/2,wh[1]/2-(V-c)@u/mm],-(V-c)@f if NEG else (V-c)@f),(wh[1],wh[0]))[0]
NEG=True
if __name__=='__main__':
    P=[p for p in pose(*squat(1.)) if p['n']!='soi'];th=[p for p in P if p['n']=='than'][0]['V'];c=np.array([0,.12,.78]);pc=pose(*squat(1.))
    hz=H[nm.index('thigh_l')];c=np.array([0,.0+.05,hz[1]-.02])
    a=[cam(P,*v,c,.0011,(520,520)) for v in((180,0),(180,-35),(150,-10),(90,0))]
    R=[p for p in pose(*squat(0)) if p['n']!='soi'];h=H[nm.index('middle_01_l')];hc=np.array([h[0],-h[2],h[1]-.03]);b=[cam(R,v,0,hc,.00042,(520,520)) for v in(90,40,0,-90)]
    cv2.imwrite(out,np.vstack([np.hstack(a),np.hstack(b)]))
