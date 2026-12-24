# Refresh the generated parts of index.html and conferences.html (papers, background, robots, hobbies, conferences, shared CSS) from parts.py.  usage: python3 _tools/build.py
# Each page marks a shared part with <!--name-->...<!--/name--> (or /*name*/.../*/name*/ inside CSS and JS).
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import parts as P
# A missing brace in the shared CSS silently drops every rule after it on every page.
assert P.CSS.count('{') == P.CSS.count('}'), 'unbalanced braces in parts.CSS'
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the site root
R = {r['key']: r for r in P.ROBOTS}
SHARED = {
    'papers': P.papers(), 'background': P.background(), 'robots': P.robots(), 'hobbies': P.hobbies(), 'conferences': P.conferences(), 'css': P.CSS,
}
def build(name):
    path = f'{D}/{name}'; s = open(path).read(); done = []
    for key, html in SHARED.items():
        for a, b in ((f'<!--{key}-->', f'<!--/{key}-->'), (f'/*{key}*/', f'/*/{key}*/')):
            if a in s:
                i = s.index(a) + len(a); s = s[:i] + html + s[s.index(b, i):]; done.append(key)
    for css in re.findall(r'<style>(.*?)</style>', s, re.S):
        assert css.count('{') == css.count('}'), f'unbalanced braces in the <style> of {name}'
    open(path, 'w').write(s); print(name, *done)
if __name__ == '__main__':
    build('index.html'); build('conferences.html')
