from motion import *
P=460
def crop(im,name,foot):
    b=im.getbbox();im.crop(b).save(f'out/s_{name}.webp',quality=88,method=6);return dict(w=b[2]-b[0],h=b[3]-b[1],foot=[round(foot[0]-b[0]),round(foot[1]-b[1])])
meta={}
pose=dict(g1=((.16,.72),.24),rby1=((.4,.95),.24),ffw=((.42,1.0),.24),ur=((.62,1.15),0),aloha=((.55,1.05),.17))
for n,(h,w) in pose.items():
    m,d=build(n);sv=rig(n,m,d);sv((C[n][0],C[n][1]),C[n][4]);
    e=sv(h,w)
    sh=Shot(m,(2.2,2.1),P,(.05,0,.9),theta=52,elev=-5);im=sh(d);meta[n]=crop(im,n,sh.px([0,0,0]));print(n,round(e,3),meta[n])
m,d=finish(load('mm/sharpa_wave/right_hand.xml'))
for i in range(m.nsite): pass
for g in range(m.ngeom):
    c=m.geom_rgba[g] if m.geom_matid[g]<0 else m.mat_rgba[m.geom_matid[g]]
    if c[1]>.8 and c[0]<.5: c[:3]=[.2,.23,.27]
    elif c[2]>c[0]+.05: c[:3]=[.8,.82,.84]
for j,v in dict(index_MCP_FE=.5,index_PIP=.6,middle_MCP_FE=.3,middle_PIP=.4,ring_MCP_FE=.2,ring_PIP=.3,thumb_CMC_FE=.6,thumb_MCP_FE=.3).items(): d.joint('right_'+j).qpos[0]=v
mujoco.mj_forward(m,d);sh=Shot(m,(.3,.3),2400,(0,.03,.1),theta=70,elev=-5);meta['sharpa']=crop(sh(d),'sharpa',sh.px([0,0,0]))
json.dump(dict(ppm=P,robots=meta),open('out/lineup.json','w'))
S=Image.new('RGB',(2600,900),'#dfe5e8');x=20
for n in meta:
    i=Image.open(f'out/s_{n}.webp');S.paste(i,(x,880-i.height),i);x+=i.width+20
S.save('out/L.png')
