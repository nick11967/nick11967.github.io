# Lineup stills of RB-Y1 and UR10e seen from the other side, so they face right (towards the person in the middle).
from motion import *
P = 460
def save(im, name):
    b = im.getbbox(); im.crop(b).save(f'out/{name}-r.webp', quality=88, method=6); print(name, b[2] - b[0], b[3] - b[1])
m, d = build('rby1'); sv = rig('rby1', m, d); sv((C['rby1'][0], C['rby1'][1]), C['rby1'][4]); sv((.4, .95), .24)
save(Shot(m, (2.2, 2.1), P, (.05, 0, .9), theta=-232, elev=-5)(d), 'rby1')
s = mujoco.MjSpec(); w = s.worldbody
s.attach(load('mm/universal_robots_ur10e/ur10e.xml'), prefix='', frame=w.add_frame(pos=[0, 0, 0], quat=[0, 0, 0, 1]))
s.attach(load('mm/robotiq_2f85/2f85.xml'), prefix='g_', site=s.site('attachment_site'))
m, d = finish(s)
for k, v in zip(J(m, 'shoulder') + ['elbow_joint', 'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint'], [0, -1.75, 1.9, -1.72, -1.57, 0]): d.joint(k).qpos[0] = v
mujoco.mj_forward(m, d)
save(Shot(m, (2.2, 2.1), P, (.05, 0, .9), theta=-232, elev=-5)(d), 'ur')
