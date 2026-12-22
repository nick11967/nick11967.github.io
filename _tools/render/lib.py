import mujoco, numpy as np
from PIL import Image
M='../models/'
def load(path):
    s=mujoco.MjSpec.from_file(M+path)
    for k in list(s.keys): s.delete(k)
    return s
def finish(s):
    v=s.visual
    v.global_.offwidth=v.global_.offheight=2400
    v.headlight.ambient=[.3]*3; v.headlight.diffuse=[.38]*3; v.headlight.specular=[.15]*3
    for l in list(s.lights): s.delete(l)
    s.worldbody.add_light(pos=[3,3,6],dir=[-.45,-.5,-1],type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,diffuse=[.55]*3,castshadow=True)
    s.worldbody.add_light(pos=[3,-3,3],dir=[-.6,.6,-.5],type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,diffuse=[.2]*3,castshadow=False)
    m=s.compile(); m.vis.global_.orthographic=1; m.vis.map.znear=.01; return m,mujoco.MjData(m)
class Shot:
    """Orthographic camera: box=(w,h) metres, ppm output px per metre, aim = world point at the image centre."""
    def __init__(s,m,box,ppm,aim,theta=30,elev=-8,ss=3):
        s.m=m;s.size=(round(box[0]*ppm),round(box[1]*ppm));s.ppm=ppm;s.ss=ss;s.aim=np.array(aim,float)
        k=min(ss,2390/max(s.size)); s.W,s.H=int(s.size[0]*k),int(s.size[1]*k)
        m.vis.global_.fovy=2*np.degrees(np.arctan(box[1]/12)); s.r=mujoco.Renderer(m,s.H,s.W)
        c=s.c=mujoco.MjvCamera();c.type=mujoco.mjtCamera.mjCAMERA_FREE;c.lookat[:]=aim;c.orthographic=1;c.distance=6;c.azimuth=-90-theta;c.elevation=elev
        a,e=np.radians(c.azimuth),np.radians(elev);f=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
        s.right=np.cross(f,[0,0,1]);s.right/=np.linalg.norm(s.right);s.up=np.cross(s.right,f)
    def px(s,p): d=np.array(p)-s.aim; return [round(float(s.size[0]/2+d@s.right*s.ppm),1),round(float(s.size[1]/2-d@s.up*s.ppm),1)]
    def __call__(s,d):
        s.r.disable_segmentation_rendering();s.r.update_scene(d,s.c);rgb=s.r.render().astype(np.float32)
        s.r.enable_segmentation_rendering();s.r.update_scene(d,s.c);a=(s.r.render()[...,0]>=0).astype(np.float32)
        f=lambda x:np.asarray(Image.fromarray(x).resize(s.size,Image.BOX))
        A=f(a);C=np.stack([f(rgb[...,i]*a) for i in range(3)],-1)/np.maximum(A,1e-4)[...,None]
        return Image.fromarray(np.dstack([np.clip(C,0,255),A*255]).astype(np.uint8),'RGBA')
def ik(m,d,targets,joints,rest,iters=250,reg=.02):
    """targets: (kind,name,pos,local axis or None,world axis). Damped least squares, pulled towards `rest`."""
    dof=np.array([m.joint(j).dofadr[0] for j in joints]);qa=np.array([m.joint(j).qposadr[0] for j in joints])
    lo=np.array([m.joint(j).range[0] if m.joint(j).limited[0] else -9 for j in joints]);hi=np.array([m.joint(j).range[1] if m.joint(j).limited[0] else 9 for j in joints])
    r=np.array([rest.get(j,0) for j in joints])
    for _ in range(iters):
        mujoco.mj_kinematics(m,d);mujoco.mj_comPos(m,d);E=[];J=[]
        for kind,name,pos,off,axes in targets:
            b=m.body(name).id;R=d.xmat[b].reshape(3,3);p=d.xpos[b]+R@np.array(off)
            jp=np.zeros((3,m.nv));jr=np.zeros((3,m.nv));mujoco.mj_jac(m,d,jp,jr,p,b)
            E.append(np.array(pos)-p);J.append(jp[:,dof])
            for l,w in axes: E.append(.25*np.cross(R@np.array(l,float),np.array(w,float)));J.append(.25*jr[:,dof])
        E=np.concatenate(E);J=np.vstack(J);g=reg*(r-d.qpos[qa])
        dq=np.linalg.solve(J.T@J+(reg**2+1e-5)*np.eye(len(dof)),J.T@E+reg*g*.2)
        d.qpos[qa]=np.clip(d.qpos[qa]+np.clip(dq,-.2,.2),lo,hi)
    mujoco.mj_forward(m,d);return float(np.abs(np.concatenate([np.array(t[2])-(d.xpos[m.body(t[1]).id]+d.xmat[m.body(t[1]).id].reshape(3,3)@np.array(t[3])) for t in targets])).max())
