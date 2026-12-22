from lib import *
import json,sys
B=mujoco.mjtGeom
PPM=340
def smooth(t): return t*t*(3-2*t)
def build(name):
    if name=='g1': return finish(load('mm/unitree_g1/g1.xml'))
    if name=='rby1': return finish(load('mm/rainbow_robotics_rby1/rby1a_1.2.xml'))
    if name=='ffw': return finish(load('rm/robotis_ffw/ffw_sg2.xml'))
    s=mujoco.MjSpec();w=s.worldbody
    def box(p,h,c,t=B.mjGEOM_BOX,**k): w.add_geom(type=t,pos=p,size=h,rgba=[*c,1],**k)
    dark,al=(.13,.14,.15),(.72,.74,.76)
    def wheel(x,y,r=.075): box([x,y,r],[r,.022,0],(.2,.21,.22),B.mjGEOM_CYLINDER,quat=[.7071,.7071,0,0])
    if name=='ur':
        box([0,0,.17],[.24,.24,.035],(.24,.27,.3))
        for x in(-.17,.17):
            for y in(-.22,.22): wheel(x,y)
        box([0,0,.38],[.1,.19,.1],al,B.mjGEOM_CYLINDER);box([0,0,.575],[.15,.15,.015],(.3,.33,.36),B.mjGEOM_CYLINDER)
        u=load('mm/universal_robots_ur10e/ur10e.xml');s.attach(u,prefix='',frame=w.add_frame(pos=[0,0,.59],quat=[0,0,0,1]))
        g=load('mm/robotiq_2f85/2f85.xml');s.attach(g,prefix='g_',site=s.site('attachment_site'))
    else:
        box([-.12,0,.24],[.36,.25,.1],dark);box([-.12,0,.35],[.34,.23,.012],(.3,.32,.34))
        for x in(-.36,.12):
            for y in(-.25,.25): wheel(x,y,.09)
        for x in(-.42,.2):
            for y in(-.21,.21): box([x,y,.55],[.016,.016,.2],al)
        for y in(-.21,.21): box([-.11,y,.735],[.33,.016,.016],al)
        for x in(-.42,.2): box([x,0,.735],[.016,.21,.016],al)
        box([.1,0,.757],[.14,.3,.01],(.3,.32,.34))
        for y in(-.21,.21): box([-.42,y,1.0],[.016,.016,.26],al)
        box([-.42,0,1.25],[.016,.21,.016],al)
        for p,y in(('l_',.2),('r_',-.2)): s.attach(load('mm/trossen_vx300s/vx300s.xml'),prefix=p,frame=w.add_frame(pos=[.08,y,.768]))
    return finish(s)
def J(m,p): return [m.joint(i).name for i in range(m.njnt) if m.joint(i).name.startswith(p)]
def rig(name,m,d):
    """Returns solve(hand_xz, grip half width, **gait) for one robot."""
    if name=='g1':
        legs=[j for j in J(m,'left_')+J(m,'right_') if any(k in j for k in('hip','knee','ankle'))]
        arms=[j for j in J(m,'left_')+J(m,'right_') if any(k in j for k in('shoulder','elbow','wrist'))]+['waist_pitch_joint']
        rest={'left_knee_joint':.5,'right_knee_joint':.5,'left_hip_pitch_joint':-.3,'right_hip_pitch_joint':-.3,'left_elbow_joint':.9,'right_elbow_joint':.9,'left_shoulder_roll_joint':.15,'right_shoulder_roll_joint':-.15}
        for k,v in rest.items(): d.joint(k).qpos[0]=v
        az=.036
        def solve(h,w,phase=None,z=.735,lean=0,**k):
            f={'left':[0,az],'right':[0,az]};sway=roll=bob=0
            if phase is not None:
                for s,o in(('left',0),('right',.5)):
                    u=(phase+o)%1
                    f[s]=[.09-.36*u,az] if u<.5 else [-.09+.18*smooth(2*u-1),az+.055*np.sin(np.pi*(2*u-1))]
                q=np.sin(2*np.pi*phase);sway=.035*q;roll=-.075*q;bob=.008*np.cos(4*np.pi*phase)
            d.qpos[:7]=[0,sway,z+bob,np.cos(roll/2),np.sin(roll/2),0,0];rest['waist_pitch_joint']=lean;d.joint('waist_pitch_joint').qpos[0]=lean
            e=ik(m,d,[('b',s+'_ankle_roll_link',[f[s][0],y,f[s][1]],[0,0,0],[((0,0,1),(0,0,1)),((1,0,0),(1,0,0))]) for s,y in(('left',.115),('right',-.115))],legs,rest)
            e2=ik(m,d,[('b',s+'_wrist_yaw_link',[h[0],y+sway,h[1]],[.12,0,0],[((1,0,0),(1,0,0)),((0,0,1),(0,0,1))]) for s,y in(('left',w),('right',-w))],arms,rest)
            return max(e,e2)
        return solve
    if name=='rby1':
        t=J(m,'torso_');arms=J(m,'left_arm')+J(m,'right_arm')
        def solve(h,w,bend=0,**k):
            a=.35+bend;d.joint('torso_1').qpos[0]=a;d.joint('torso_2').qpos[0]=-2*a+bend*.1;d.joint('torso_3').qpos[0]=a+bend*.35
            rest={'left_arm_3':-1.6,'right_arm_3':-1.6,'left_arm_1':.15,'right_arm_1':-.15}
            if not k.get('warm') and d.joint('left_arm_3').qpos[0]>-.05:
                for q,v in rest.items(): d.joint(q).qpos[0]=v
            return ik(m,d,[('b','EE_BODY_'+s,[h[0],y,h[1]],[0,0,-.13],[((0,0,-1),(1,0,0))]) for s,y in(('L',w),('R',-w))],arms,rest)
        return solve
    if name=='ffw':
        arms=J(m,'arm_l')+J(m,'arm_r');lo,hi=m.joint('lift_joint').range
        def solve(h,w,lift=1,**k):
            d.joint('lift_joint').qpos[0]=hi-np.clip(1.05-h[1],0,hi-lo)
            rest={'arm_l_joint4':-1.6,'arm_r_joint4':-1.6}
            return ik(m,d,[('b',f'arm_{s}_link7',[h[0],y,h[1]],[0,0,-.2],[((0,0,-1),(1,0,0))]) for s,y in(('l',w),('r',-w))],arms,rest)
        mujoco.mj_forward(m,d);d.qpos[2]-=.15
        return solve
    if name=='ur':
        js=J(m,'shoulder')+['elbow_joint','wrist_1_joint','wrist_2_joint','wrist_3_joint'];rest=dict(zip(js,[0,-2.0,2.2,-.2,1.57,0]))
        for k,v in rest.items(): d.joint(k).qpos[0]=v
        def solve(h,w,**k): return ik(m,d,[('b','wrist_3_link',[h[0]-.15,0,h[1]],[0,.1,0],[((0,1,0),(1,0,0))])],js,rest)
        return solve
    arms=[p+j for p in('l_','r_') for j in('waist','shoulder','elbow','forearm_roll','wrist_angle','wrist_rotate')];rest={}
    for p in('l_','r_'): rest|={p+'shoulder':-.6,p+'elbow':.9}
    for k,v in rest.items(): d.joint(k).qpos[0]=v
    def solve(h,w,**k): return ik(m,d,[('b',p+'gripper_link',[h[0],y,h[1]],[.1,0,0],[((1,0,0),(1,0,0)),((0,0,1),(0,0,1))]) for p,y in(('l_',w),('r_',-w))],arms,rest)
    return solve
# hand x, carry height, place height, idle hand (x,z), half width, image box, aim
C=dict(g1=(.36,.98,.55,(.2,.86),.13,(1.05,1.45),(.12,0,.68)),
 rby1=(.5,1.0,.62,(.4,.95),.13,(1.35,1.75),(.12,0,.82)),
 ffw=(.52,1.05,.62,(.42,1.05),.14,(1.35,1.9),(.08,0,.9)),
 ur=(.72,1.0,.45,(.5,1.05),0,(1.5,1.6),(.28,0,.76)),
 aloha=(.62,1.0,.68,(.48,1.02),.1,(1.45,1.45),(.08,0,.68)))
def run(name,only=None):
    X,ZC,ZP,ID,W,box,aim=C[name];m,d=build(name);sv=rig(name,m,d);sh=Shot(m,box,PPM,aim);fr=[];grip=[];errs=[]
    def shoot(h,w,**k):
        errs.append(sv(h,w,**k));fr.append(sh(d));grip.append(sh.px([h[0],0,h[1]]))
    G=name=='g1';groups={}
    def group(n): groups[n]=[len(fr),0]
    ncyc=16
    for _ in range(2): sv((X,ZC),W,phase=0 if G else None)
    group('carry')
    for i in range(ncyc if G else 1): shoot((X,ZC),W,phase=i/ncyc if G else None)
    groups['carry'][1]=len(fr);group('place')
    for i in range(9):
        t=smooth(i/8);shoot((X,ZC+(ZP-ZC)*t),W,z=.735-.14*t,lean=.42*t,bend=.45*t,lift=1-t)
    groups['place'][1]=len(fr);group('rise')
    for i in range(1,8):
        t=smooth(i/7);shoot((X+(ID[0]-X)*t,ZP+(ID[1]-ZP)*t),W+.06*np.sin(np.pi*min(1,t*1.5))+.05*t,z=.595+.14*t,lean=.42*(1-t),bend=.45*(1-t),lift=t)
    groups['rise'][1]=len(fr);group('empty')
    for i in range(ncyc if G else 1): shoot(ID,W+.05,phase=i/ncyc if G else None)
    groups['empty'][1]=len(fr)
    w,h=fr[0].size;cols=8;sheet=Image.new('RGBA',(w*cols,h*-(-len(fr)//cols)))
    for i,f in enumerate(fr): sheet.paste(f,(i%cols*w,i//cols*h))
    sheet.save(f'out/{name}.webp',quality=82,method=6);
    meta=dict(w=w,h=h,cols=cols,n=len(fr),ppm=PPM,groups=groups,grip=grip,foot=sh.px([0,0,0]),cycle=round(float(.36*abs(sh.right[0])*PPM),2) if G else 0)
    json.dump(meta,open(f'out/{name}.json','w'));print(name,len(fr),'max ik err',round(max(errs),3),(w,h));
    pick=[0,4,groups['place'][0]+4,groups['place'][1]-1,groups['rise'][0]+3,groups['empty'][0]] ;P=Image.new('RGB',(w*6,h),'#dfe5e8')
    from PIL import ImageDraw
    dr=ImageDraw.Draw(P)
    for k,i in enumerate(pick):
        f=fr[min(i,len(fr)-1)];P.paste(f,(k*w,0),f);g=grip[i];dr.ellipse([k*w+g[0]-5,g[1]-5,k*w+g[0]+5,g[1]+5],fill='red')
    P.resize((w*3,h//2)).save(f'out/p_{name}.png')
if __name__=='__main__':
    for n in sys.argv[1:] or C: run(n)
