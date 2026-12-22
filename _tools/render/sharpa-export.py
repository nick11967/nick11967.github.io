# Pose the SharpaWave model (MuJoCo Menagerie, Apache 2.0) and save its visible parts for sharpa-render.py.
# usage: python sharpa-export.py <right_hand.xml> <out.npz>
import sys
import mujoco, numpy as np
m = mujoco.MjModel.from_xml_path(sys.argv[1]); d = mujoco.MjData(m)
pose = dict(thumb_CMC_FE=.75, thumb_CMC_AA=.35, thumb_MCP_FE=.35, thumb_IP=.35,
            index_MCP_FE=.62, index_PIP=.75, index_DIP=.4, middle_MCP_FE=.42, middle_PIP=.5, middle_DIP=.28,
            ring_MCP_FE=.28, ring_PIP=.36, ring_DIP=.2, pinky_MCP_FE=.16, pinky_PIP=.26, pinky_DIP=.14, pinky_MCP_AA=-.12)
for k, v in pose.items():
    j = m.joint('right_' + k); lo, hi = j.range; d.qpos[j.qposadr[0]] = np.clip(v, lo, hi)
mujoco.mj_forward(m, d)
out = {}; names = []
for g in range(m.ngeom):
    if m.geom_group[g] > 2 or m.geom_type[g] != mujoco.mjtGeom.mjGEOM_MESH: continue
    i = m.geom_dataid[g]; a, n = m.mesh_vertadr[i], m.mesh_vertnum[i]; fa, fn = m.mesh_faceadr[i], m.mesh_facenum[i]
    v = m.mesh_vert[a:a + n] @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g]
    mat = m.material(m.geom_matid[g]).name if m.geom_matid[g] >= 0 else ''
    k = len(names); names.append(f'{m.mesh(i).name}|{mat}'); out[f'v{k}'] = v; out[f'f{k}'] = m.mesh_face[fa:fa + fn]
np.savez(sys.argv[2], names=np.array(names), **out)
P = np.vstack([out[f'v{k}'] for k in range(len(names))])
print(len(names), 'parts', P.min(0).round(3), P.max(0).round(3)); print(*names, sep='\n')
