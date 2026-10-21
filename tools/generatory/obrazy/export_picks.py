# kopiuje wybrane propozycje do folderu autora + podglad.html
# użycie: python -I export_picks.py picks.json cands news_vanilla.json out_dir [podglad.html]
import sys, os, re, json, html, shutil
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commons_fetch import crop

picks = json.load(open(sys.argv[1], encoding='utf-8'))
cands = sys.argv[2]
evs = {e['id']: e for e in json.load(open(sys.argv[3], encoding='utf-8')) if e['pic'] != '(brak)'}
out = sys.argv[4]

GROUPS = [('ASIA_', 'Azja'), ('BRM_', 'Azja'), ('CBE_', 'CyberEntropia_Ukraina'), ('UKR', 'CyberEntropia_Ukraina'),
          ('BLS_', 'Bialorus'), ('DEJ_', 'Polska'), ('ORI_', 'Polska'), ('union', 'Unia'), ('USA_', 'USA'), ('USW', 'USA'),
          ('DV_bia', 'Polska'), ('DV_news', 'Newsy_2026-2030'), ('BRA_', 'Brazylia'),
          ('EUR_', 'Aurelistan'), ('POL_cw', 'Polska'), ('YUG', 'Balkany'), ('ROM_', 'Balkany'), ('MEX_', 'USA'), ('DV_world', 'Swiat')]


def group(ev):
    for p, g in GROUPS:
        if ev.startswith(p):
            return g
    return 'Inne'


rows = {}
for ev, nums in picks.items():
    meta = {m['n']: m for m in json.load(open(os.path.join(cands, ev, 'meta.json'), encoding='utf-8'))}
    d = os.path.join(out, 'news_events', group(ev), ev)
    os.makedirs(d, exist_ok=True)
    src = []
    items = []
    for k, n in enumerate(nums, 1):
        m = meta[n]
        full = os.path.join(d, 'propozycja_%d.jpg' % k)
        shutil.copyfile(os.path.join(cands, ev, '%02d.jpg' % n), full)
        crop(Image.open(full).convert('RGB')).save(os.path.join(d, 'propozycja_%d_kadr.png' % k))
        src.append('propozycja_%d: %s\n  autor: %s\n  licencja: %s\n  data: %s\n  link: %s\n' % (k, m['title'], m['artist'], m['license'], m['date'], m['page']))
        items.append((k, m))
    e = evs.get(ev, {})
    with open(os.path.join(d, 'zrodla.txt'), 'w', encoding='utf-8') as f:
        f.write('%s - %s\nteraz: %s\n\n' % (ev, e.get('title', ''), e.get('pic', '')) + '\n'.join(src))
    rows.setdefault(group(ev), []).append((ev, e, items))

# podgląd
h = ['<!doctype html><meta charset="utf-8"><title>Obrazy eventow</title><style>',
     'body{font:14px sans-serif;background:#1d1d1d;color:#ddd;margin:16px}h2{color:#f6c945;border-bottom:1px solid #555}',
     '.ev{margin:18px 0;padding:10px;background:#2a2a2a;border-radius:6px}.ev h3{margin:0 0 4px}.d{color:#aaa;max-width:900px;font-size:13px}',
     '.p{display:inline-block;margin:6px 8px 0 0;vertical-align:top;width:397px}.p img{display:block;width:397px;height:153px;border:2px solid #000}',
     '.p small{color:#999;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}a{color:#8cf}</style>',
     '<h1>Propozycje obrazkow do news eventow</h1><p>Kadr 397x153 jak w grze. Pelne zdjecia i zrodla w folderach.</p>']
for g in sorted(rows):
    h.append('<h2>%s</h2>' % g)
    for ev, e, items in sorted(rows[g], key=lambda r: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', r[0])]):
        h.append('<div class="ev"><h3>%s - %s</h3><div class="d">%s</div><div class="d">teraz: %s</div>' % (
            ev, html.escape(e.get('title', '')), html.escape(e.get('desc', '')[:400].replace('\\n', ' ')), e.get('pic', '')))
        for k, m in items:
            rel = 'news_events/%s/%s/propozycja_%d' % (g, ev, k)
            h.append('<div class="p" data-ev="%s" data-k="%d"><img src="%s_kadr.png" title="klik: wybierz / archiwum / nic"><small>%d. <a href="%s.jpg">pelne</a> | <a href="%s">%s</a> (%s)</small><b></b></div>' % (
                ev, k, rel, k, rel, m['page'], html.escape(m['title'][5:]), html.escape(m['license'])))
        h.append('</div>')
# wybór klikiem: 1x wybrane (złote), 2x archiwum (niebieskie), 3x nic; przycisk kopiuje JSON dla apply_choices.py
h.append('''<style>.p{cursor:pointer;position:relative}.p.pick img{border-color:#f6c945;box-shadow:0 0 0 3px #f6c945}.p.arch img{border-color:#5aa0ff;box-shadow:0 0 0 3px #5aa0ff}
.p b{position:absolute;top:6px;left:6px;background:#000c;padding:2px 6px;border-radius:4px;font-size:12px;pointer-events:none}.p b:empty{display:none}
#bar{position:sticky;top:0;z-index:9;background:#111;padding:8px;border-bottom:1px solid #555}#bar button{font:inherit;padding:6px 12px;margin-right:8px;cursor:pointer}
#out{width:100%;height:90px;margin-top:6px;display:none;background:#000;color:#cfc}</style>
<div id="bar"><button id="cp">Kopiuj wybor (JSON)</button><button id="clr">Wyczysc</button><span id="cnt"></span>
<div style="color:#999;font-size:12px">Klik w obrazek: 1x = WYBRANE (zloty), 2x = archiwum (niebieski), 3x = nic. Wybor zapamietuje sie w przegladarce.</div><textarea id="out" readonly></textarea></div>
<script>
const K='dv_obrazy_'+location.pathname;let S={};try{S=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
const P=[...document.querySelectorAll('.p[data-ev]')];const EV=new Set(P.map(p=>p.dataset.ev));
function draw(){P.forEach(p=>{const s=S[p.dataset.ev]||{},k=+p.dataset.k,pk=s.pick===k,ar=(s.archive||[]).includes(k);
p.classList.toggle('pick',pk);p.classList.toggle('arch',ar);const b=p.querySelector('b');b.textContent=pk?'WYBRANE':ar?'archiwum':'';b.style.color=pk?'#f6c945':'#5aa0ff'});
let n=0;EV.forEach(e=>{if(S[e]&&S[e].pick)n++});document.getElementById('cnt').textContent=n+' / '+EV.size+' eventow wybranych';
try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}}
P.forEach(p=>p.querySelector('img').onclick=()=>{const e=p.dataset.ev,k=+p.dataset.k,s=S[e]=S[e]||{};s.archive=s.archive||[];
if(s.pick===k){delete s.pick;s.archive.push(k)}else if(s.archive.includes(k)){s.archive=s.archive.filter(x=>x!==k)}
else{if(s.pick)s.archive.push(s.pick);s.pick=k}
if(!s.archive.length)delete s.archive;if(!s.pick&&!s.archive)delete S[e];draw()});
document.getElementById('cp').onclick=()=>{const o={};Object.keys(S).forEach(e=>{if(S[e].pick)o[e]=S[e]});const t=JSON.stringify(o,null,1);
const a=document.getElementById('out');a.style.display='block';a.value=t;a.select();try{navigator.clipboard.writeText(t)}catch(e){};try{document.execCommand('copy')}catch(e){}};
document.getElementById('clr').onclick=()=>{if(confirm('Wyczyscic wybor?')){S={};draw()}};draw();
</script>''')
open(os.path.join(out, sys.argv[5] if len(sys.argv) > 5 else 'podglad.html'), 'w', encoding='utf-8').write('\n'.join(h))
print('ok', sum(len(v) for v in picks.values()), 'obrazkow,', len(picks), 'eventow')
