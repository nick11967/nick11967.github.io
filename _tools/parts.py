# Shared content for the drafts. Add a paper, a robot, or a hobby here and rebuild with build.py.
A = 'assets/home/'  # where the site serves this page's pictures and clips (light.py fills it from _src/home)
def img(n, alt, cap='', dir='media', cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<figure{c}><img src="{A}{dir}/{n}.webp" alt="{alt}" loading="lazy">' + (f'<figcaption>{cap}</figcaption>' if cap else '') + '</figure>'
def vid(n, alt, cap='', v='', cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<figure{c}><video class="clip" src="{A}media/{n}.mp4{v}" poster="{A}media/{n}.webp{v}" muted loop playsinline preload="none" aria-label="{alt}"></video>' + (f'<figcaption>{cap}</figcaption>' if cap else '') + '</figure>'
def gal(name, items):
    return f'<div class="gal" role="group" aria-label="{name}"><div class="reel">{"".join(items)}</div></div>'

TOOLS = vid('tools', 'RB-Y1 picks up tools from a tray and hands them to a person', 'Tool on request, 3× speed')
QUEST = vid('quest', 'Jimin teleoperates RB-Y1 with a Meta Quest 3', 'Me, driving with a Quest 3', '?v=3', 'up')
SEAT = img('aloha-seat', 'The view from the driving seat of Mobile ALOHA, facing shelves of groceries', 'From the driving seat')

PAPERS = [
    dict(name='ProBE', figs=[
            vid('probe-rollout', 'A UR10e hangs a roll of tape on a wooden stand after ProBE adapts its policy to a moved camera', 'Real UR10e after ProBE, 15× speed'),
            vid('probe-compare', 'Three views of the tape-hanging task side by side: the original setup, the moved setup without adaptation, and the moved setup with ProBE', 'Original · moved, no adaptation · ProBE'),
            img('probe-setup', 'The same robot task before and after its camera and base are moved. Success falls from 97% to 17%.', 'The problem', 'img'),
            img('probe-result', 'Success rate: 16.5 with no adaptation, 57.5 with new demonstrations, 82.5 with ProBE and no demonstrations.', 'In simulation, hardest changes', 'img'),
            img('probe-method', 'The robot makes random motions, and the policy learns to infer which action was executed.', 'How it works', 'img')],
         title='Demonstration-Free VLA Adaptation by Inferring Actions from Task-Agnostic Probing',
         by='Donghyun Shin*, <b>Jimin Ryu*</b>, Byeonghwi Kim, Yejun Kim, Seongwon Cho, Jonghyun Choi', role='Co-first author*. arXiv, December 2026',
         text='ProBE lets a policy adapt to a moved camera or robot base from simple random motions, without new demonstrations. On a real UR10e, average success rose from 54.2% to 92.4%.',
         links=[('Paper', 'https://arxiv.org/abs/2612.25949'), ('Project page', 'https://donghyun1228.github.io/projects/probe/')]),
    dict(name='PICES', figs=[
            img('pices-robot', 'A UR10e hangs a roll of tape on a wooden stand and stacks a red cube on a green one, four moments each.', 'Real-robot tasks', 'img'),
            img('pices-time', 'Two timelines for the same eight actions. A fixed horizon needs four policy calls; PICES needs two.', 'Fewer policy calls', 'img'),
            img('pices-method', 'PICES in four steps. It adds small perturbations to several noise samples, predicts all the action chunks in one batch, measures how much each action changes, and runs the chunk that stays steady the longest.', 'How it works', 'img'),
            img('pices-tradeoff', 'Success rate against speedup. Both PICES points sit above the fixed-horizon line.', 'Success against speedup', 'img')],
         title='Accelerating VLA Inference with Perturbation Informed Execution',
         by='Jehun Lee, Hajun Lee, <b>Jimin Ryu</b>, Youhan Lee, Beomseok Kang, Jonghyun Choi, Jae-Joon Kim', role='Real-robot experiments. arXiv, October 2026',
         text='PICES decides how many predicted actions to run before calling the policy again. Policy inference gets up to 2.3× faster on Jetson boards, with a higher success rate.',
         links=[('Paper', 'https://arxiv.org/abs/2610.19656'), ('Code', 'https://github.com/JHLee2314/PICES_VLA')]),
]
# The first picture of each robot fills its 4:5 box (check.mjs tests this); later ones can have any shape. Newest work first. `when` says where each robot fits.
ROBOTS = [
    dict(key='rby1', name='RB-Y1', when='SNU MPR Lab, and Tommoro Robotics before', text='A surgical assistant that hands over the instrument you ask for out loud, smoothly and quickly. At Tommoro I set the robot up, ROS included.', media=[
        vid('rby1-moves', 'RB-Y1 swaying its torso and arms', '', '?v=2'), QUEST, TOOLS, img('rby1-banana', 'RB-Y1 reaching for a toy banana'), img('gripper', 'An RB-Y1 gripper with a depth camera on its wrist', 'Wrist camera')]),
    dict(key='ur', name='UR10e', when='SNU MPR Lab, now', text='My main robot for papers. I train VLA policies and test how well they manipulate.', media=[
        vid('ur-cube', 'A UR10e picks up a red cube and stacks it on a green one', 'Cube stacking, 10×', '?v=2'), vid('ur-gello', 'Jimin moves the small GELLO arm and the UR10e behind it copies the motion', 'Me on the GELLO, 2×'), img('ur10e', 'UR10e behind the yellow and white GELLO arm that controls it'), img('gello', 'Close view of the GELLO arm resting on a duster box', 'The GELLO I assembled'), vid('gello-print', 'A 3D printer making yellow parts for the GELLO arm', 'Printing its parts, 2×'), img('both', 'RB-Y1 in front of a UR10e in the lab', 'Sharing a table with RB-Y1')]),
    dict(key='g1', name='Unitree G1 Edu', when='SNU MPR Lab, just started', text='No project together yet. It already dances.', media=[
        vid('g1-dance', 'Unitree G1 dancing'), img('g1', 'Unitree G1 sitting with its face ring lit'), img('g1-reach', 'Seated Unitree G1 reaching out with both hands'), img('g1-fist', 'Seated Unitree G1 raising one hand'), img('g1-cross', 'Seated Unitree G1 with one arm across its chest')]),
    dict(key='sharpa', name='SharpaWave', when='SNU MPR Lab, just started', text='The start of my research on dexterous hands and tactile sensing.', media=[
        img('sharpa', 'SharpaWave robot hand with thumb and index finger almost touching', 'Open-model render'), img('sharpa-side', 'SharpaWave hand from the side'), img('sharpa-back', 'The back of the SharpaWave hand')]),
    dict(key='aloha', name='Mobile ALOHA', when='SNU Biointelligence Lab, intern', text='Logistics tasks, such as picking the right number of items and packing them into boxes.', media=[
        img('aloha', 'Mobile ALOHA with a shopping basket tied to its front'), vid('aloha-pack', 'Mobile ALOHA, driven by a person, puts an item into a cardboard box and closes the flaps', 'Teleop packing, 3×'), vid('aloha-drive', 'Jimin drives Mobile ALOHA with its leader arms to pick things from a shelf', 'Me, teleoperating, 3×', '?v=2'), SEAT, img('aloha-front', 'The front of Mobile ALOHA with its basket', 'Ready to shop')]),
    dict(key='ffw', name='AI Worker', when='SNU Biointelligence Lab, intern', text='Data collection and training.', media=[img('ai-worker', 'AI Worker tilting its head')]),
]
# Posters are in the order they were made.
HOBBIES = [
    dict(key='dance', name='House and capoeira', text='I love house music and dance. I’m also learning capoeira and blending it into my style. Learning to move my own body gives me ideas for physical AI.', media=[
        img('house', 'Jimin dancing house at a street dance battle while others watch', 'At a street dance battle'), img('house-win', 'Jimin cheering with a winner board from the H.I.S. Monthly Battle', 'Won a team battle, February 2026'), img('house-2', 'Jimin with both hands on the floor and one leg kicked high in front of a battle crowd', 'Floorwork at a battle'), img('house-3', 'Jimin in a wide house step, one leg stretched far out, in a studio with a neon sign', 'House dance session'), vid('capoeira', 'Jimin dodges a kick in a capoeira game and leaves with a cartwheel', 'Capoeira batizado', '?v=3'), img('capoeira-group', 'Jimin making a V sign in front of capoeira musicians with berimbaus and a tambourine', 'With my capoeira group'), img('capoeira-pandeiro', 'Jimin holding a tambourine next to a fellow capoeira player, both with thumbs up', 'Holding a pandeiro')]),
    dict(key='design', name='Design', text='I’m into posters and type design, and I love finding good design and making my own.', media=[
        img('poster-upnl', 'Four UPnL recruiting posters in black, white and violet-blue with giant letters, in homage to KONTIKIBBA', 'UPnL recruiting poster, 2024'), img('poster-his', 'Blue poster with neon letters H.I.S.', 'H.I.S. recruiting poster, 2026'),
        img('poster-battle', 'Pink dance battle poster drawn in typed characters', 'SKY Battle vol. 3 poster'), img('upnl-logo', 'UPnL in slanted blue letters over the outline of a looping line', 'UPnL logo design')]),
    dict(key='games', name='Games', text='I was the game designer for <a href="https://nick11967.github.io/finger-yutnori/" title="Play in your browser">Finger Yutnori</a> (<a href="https://github.com/upnl/finger-yutnori" aria-label="Finger Yutnori code on GitHub">code</a>) and a developer on Golden Ring, both at UPnL. Making games still helps me when I design and build systems in my research projects.', media=[
        img('finger-title', 'Finger Yutnori title screen in pixel type, with name fields, pixel hands and a start button', 'Finger Yutnori'), img('finger-rules', 'Finger Yutnori rules. Both players secretly pick 0 to 5 fingers. One beats 5 and 4, two beats 1 and 5, three beats 2 and 1, four beats 3 and 2, five beats 4 and 3, and a fist beats only 4 and 5. The winner moves a piece as many steps as fingers, or one step back with a fist. Pieces that meet travel together. A caught rival restarts and the catcher steps once more. Bring all four pieces home first to win.', 'How to play'), img('golden-ring', 'Golden Ring title screen with four pastel cards', 'Golden Ring')]),
    dict(key='boards', name='Keyboards', text='I’m into keyboards of all shapes and keep trying new layouts.', media=[
        img('keyboard', 'Dark gray split-layout keyboard with orange escape and enter keys', 'Keychron K11 Max'), img('keyboard-65', 'Black compact keyboard with red escape and enter keys', 'Keychron K6 Pro'), img('keyboard-40', 'White 40% keyboard with clear keycaps in front of its blue Luma40 box', 'Epomaker Luma40'),
        img('switches', 'A pile of clear keyboard switches with yellow stems'), img('switches-2', 'Milky white keyboard switches with yellow stems')]),
]

# Newest first. `km` is the straight-line distance from the lab at SNU; the last number of each shot is its width / height.
CONFERENCES = [
    dict(name='ICML 2026', full='International Conference on Machine Learning', url='https://icml.cc/Conferences/2026', place='Seoul, South Korea', when='July 6–11, 2026', km=11, shots=[
        ('icml', 'Jimin giving a thumbs up in front of the ICML 2026 wall', 'At COEX', 3 / 4), ('icml-quiz', 'Jimin pointing at their name on a quiz leaderboard, with 6 of 6 correct', '6 out of 6 on Turing’s ML Intuition Gauntlet', 4 / 3)]),
    dict(name='ICLR 2026', full='International Conference on Learning Representations', url='https://iclr.cc/Conferences/2026', place='Rio de Janeiro, Brazil', when='April 23–27, 2026', km=18160, shots=[
        ('rio-christ', 'Jimin with arms spread like the Christ the Redeemer statue behind', 'Christ the Redeemer', 3 / 4), ('rio-sugarloaf', 'Jimin with arms spread above Rio’s beaches and hills', 'Sugarloaf Mountain', 3 / 4), ('iguazu', 'Jimin in sunglasses with waterfalls and forest behind', 'Iguazu Falls', 3 / 4)]),
]

def papers():
    out = ''
    for p in PAPERS:
        links = ''.join(f'<a href="{u}">{t}</a>' for t, u in p['links'])
        out += f'''<article class="paper-row">{gal(p['name'] + ' figures', p['figs'])}<div><h3>{p['title']}</h3><p class="by">{p['by']}</p><p class="role">{p['role']}</p><p>{p['text']}</p><p class="links">{links}</p></div></article>\n'''
    return out
def robots():
    return ''.join(f'''<li id="r-{r['key']}"><div>{gal(r['name'], r['media'])}</div><h3>{r['name']}</h3><p class="when">{r['when']}</p><p>{r['text']}</p></li>\n''' for r in ROBOTS)
# Study and work, newest first: (years, place, link or '', role, what I did or '').
BACKGROUND = [
    ('2026 – now', 'Seoul National University', '', 'Integrated M.S./Ph.D. student, Artificial Intelligence', 'Machine Perception & Reasoning Lab, advised by Prof. Jonghyun Choi.'),
    ('Mar – Aug 2025', 'Tommoro Robotics', 'https://tommoro.ai/', 'Research intern', 'Set up RB-Y1, built ROS 2 nodes for it, trained policies on it, and managed the models it ran.'),
    ('Jan – Jun 2025', 'SNU Biointelligence Lab', 'https://snu-bi.github.io/', 'Undergraduate research intern', 'Fine-tuned openpi on ALOHA and collected data with Mobile ALOHA.'),
    ('2021 – 2026', 'Seoul National University', '', 'B.S. in Computer Science and Engineering', ''),
]
def background():
    row = lambda when, place, url, role, did: f'<li><p class="years">{when}</p><div><h3>' + (f'<a href="{url}">{place}</a>' if url else place) + f'</h3><p class="when">{role}</p>' + (f'<p>{did}</p>' if did else '') + '</div></li>\n'
    return ''.join(row(*b) for b in BACKGROUND)
def conferences():
    out = ''
    for c in CONFERENCES:
        shots = ''.join(f'<figure style="--r:{r:.4f}"><img src="{A}media/{n}.webp" alt="{alt}" loading="lazy"><figcaption>{cap}</figcaption></figure>' for n, alt, cap, r in c['shots'])
        out += f'''<article class="trip"><div><h2><a href="{c['url']}">{c['name']}</a></h2><p class="full">{c['full']}</p><p class="where">{c['place']}</p><p>{c['when']}</p><p class="km"><b>{c['km']:,} km</b> from my lab</p></div><div class="shots">{shots}</div></article>\n'''
    return out
def hobbies():
    return ''.join(f'''<li id="{h['key']}"><div>{gal(h['name'], h['media'])}</div><h3>{h['name']}</h3><p>{h['text']}</p></li>\n''' for h in HOBBIES)


# Layout every draft shares for papers and hobbies; colours come from each page's own variables.
CSS = '''
.paper-row{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:1.5rem 2.75rem;align-items:center;margin:0 0 3rem}.paper-row:last-child{margin-bottom:0}
.paper-row .gal{height:auto;align-self:start}.paper-row .reel{height:auto;aspect-ratio:2/1;background:#fff;border:1px solid rgb(20 25 30/.16)}.paper-row .reel>figure>img{object-fit:contain;padding:.7rem}.paper-row .reel>figure>video{object-fit:contain;background:#fff}
.paper-row h3{font-size:clamp(1.2rem,1.8vw,1.45rem);line-height:1.25;letter-spacing:-.015em;margin:0 0 .5rem;text-wrap:balance}.paper-row p{margin:0 0 .5rem;max-width:36rem}.paper-row .role{font-weight:500}
.off-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.75rem}.off-grid li>div,.fleet li>div{margin-bottom:.6rem}.off-grid .reel,.fleet .reel{height:auto;aspect-ratio:4/5}.off-grid h3{margin:0 0 .2rem;font-size:1.15rem;line-height:1.3}.off-grid p{margin:0;font-size:1rem}
.past{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2.25rem 2.75rem}.past li{border-top:1px solid rgb(20 25 30/.16);padding-top:1rem}.past h3{margin:0 0 .15rem;font-size:1.15rem;line-height:1.3}.past p{margin:0;font-size:1rem}.past .years{font-size:.95rem;color:var(--soft);margin-bottom:.35rem}
/* Every picture is shown whole: never cropped, no backdrop, centred in its box so neighbours share a middle line. */
.reel>figure>img,.reel>figure>video{object-fit:contain;object-position:50% 50%}
.ico{width:1em;height:1em;vertical-align:-.13em;margin-right:.35em;fill:currentColor;flex:none}.when{font-weight:500;margin:0 0 .3rem!important}
@media(max-width:60rem){.off-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:48rem){.past{grid-template-columns:minmax(0,1fr);gap:1.5rem}.paper-row{grid-template-columns:minmax(0,1fr);gap:1rem;margin-bottom:2.5rem}.off-grid{gap:2rem 1rem}}
'''
