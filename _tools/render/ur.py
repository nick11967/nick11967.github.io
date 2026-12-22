# The UR10e and its gripper exactly as the open models ship, standing on their own base.
from motion import *
P = 460
s = mujoco.MjSpec(); w = s.worldbody
s.attach(load('mm/universal_robots_ur10e/ur10e.xml'), prefix='', frame=w.add_frame(pos=[0, 0, 0], quat=[0, 0, 0, 1]))
s.attach(load('mm/robotiq_2f85/2f85.xml'), prefix='g_', site=s.site('attachment_site'))
m, d = finish(s)
for k, v in zip(J(m, 'shoulder') + ['elbow_joint', 'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint'], [0, -1.75, 1.9, -1.72, -1.57, 0]): d.joint(k).qpos[0] = v
mujoco.mj_forward(m, d)
sh = Shot(m, (2.2, 2.1), P, (.05, 0, .9), theta=52, elev=-5); im = sh(d); b = im.getbbox()
im.crop(b).save('out/ur_plain.webp', quality=88, method=6); print(b[2] - b[0], b[3] - b[1])
