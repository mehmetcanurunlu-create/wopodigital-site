# Wopo: Drive'daki ek yazıları posts.json'a katar ve blogu yeniden üretir.
import json, glob, re, os, sys, subprocess
W = sys.argv[1] if len(sys.argv) > 1 else 'w'
EK = sys.argv[2] if len(sys.argv) > 2 else 'ek'
bo = os.path.join(W, 'blog-otomasyon')
p = os.path.join(bo, 'posts.json')
posts = json.load(open(p, encoding='utf8'))
slugs = {x['slug'] for x in posts}
ekl = 0
for f in sorted(glob.glob(os.path.join(EK, '*.json'))):
    try:
        data = json.load(open(f, encoding='utf8'))
    except Exception as e:
        print('ATLANDI (bozuk json):', f, e); continue
    if isinstance(data, dict):
        data = data.get('posts', [data])
    for x in data:
        if not isinstance(x, dict) or not all(x.get(k) for k in ('slug', 'title', 'body', 'date', 'cat')):
            print('ATLANDI (eksik alan):', f); continue
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', x['slug']) or len(x['slug']) > 90:
            print('ATLANDI (slug):', x.get('slug')); continue
        if x['slug'] in slugs:
            continue
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(x['date'])):
            print('ATLANDI (tarih):', x['slug']); continue
        if 'order' not in x:
            x['order'] = 1 + sum(1 for y in posts if y.get('date') == x['date'])
        posts.append(x); slugs.add(x['slug']); ekl += 1
json.dump(posts, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('eklenen yazı:', ekl, 'toplam:', len(posts))
fonts = os.path.abspath(os.path.join(bo, 'fonts')) + '/'
for fn in ('blog_gorsel.py', 'kapak2.py'):
    q = os.path.join(bo, fn); s = open(q, encoding='utf8').read()
    open(q, 'w', encoding='utf8').write(s.replace('/usr/share/fonts/truetype/google-fonts/', fonts))
r = subprocess.run([sys.executable, 'blog_uret.py', '../site'], cwd=bo)
sys.exit(r.returncode)
