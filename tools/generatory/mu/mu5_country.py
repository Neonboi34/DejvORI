"""Mu, krok 5: panstwo testowe MUU (tag, kraj, historia, OOB, flagi, lokalizacja)."""
import os, json, math
import numpy as np
from PIL import Image, ImageDraw
from common import *
M = lambda *p: os.path.join(MOD, *p)
j2 = json.load(open('mu2.json')); states = j2['states']
names = json.load(open('mu_names.json'))
cap = next(s for s in states if s['capital'])

def w(path, text, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = text.encode('utf-8')
    open(path, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + data)

w(M('common', 'country_tags', '04_MU_countries.txt'), '# Mu (kontynent mityczny, panstwo testowe)\nMUU = "countries/Mu.txt"\n')
w(M('common', 'countries', 'Mu.txt'), 'graphical_culture = asian_gfx\ngraphical_culture_2d = asian_2d\n\ncolor = { 38 166 154 }\n')
w(M('history', 'countries', 'MUU - Mu.txt'), '''# Mu: panstwo testowe na kontynencie Mu, pozniej podzial na kraje
capital = %d
oob = "MUU_2026"
set_research_slots = 3
set_stability = 0.6
set_war_support = 0.2
set_technology = {
	infantry_weapons = 1
	infantry_weapons1 = 1
	tech_support = 1
	tech_engineers = 1
	tech_recon = 1
	gw_artillery = 1
	tech_trucks = 1
	fuel_silos = 1
	early_fighter = 1
	early_submarine = 1
	early_destroyer = 1
}
set_politics = {
	ruling_party = neutrality
	last_election = "2025.1.1"
	election_frequency = 60
	elections_allowed = no
}
set_popularities = {
	democratic = 10
	fascism = 5
	communism = 5
	neutrality = 80
}
''' % cap['id'])
units = ['''division_template = {
	name = "Sun Guard"
	regiments = {
		infantry = { x = 0 y = 0 }
		infantry = { x = 0 y = 1 }
		infantry = { x = 0 y = 2 }
		infantry = { x = 1 y = 0 }
		infantry = { x = 1 y = 1 }
		infantry = { x = 1 y = 2 }
	}
	support = {
		engineer = { x = 0 y = 0 }
		recon = { x = 0 y = 1 }
	}
}

units = {
''']
locs = [cap['vp']] + [s['vp'] for s in sorted(states, key=lambda s: -s['manpower'])[:11]]
for i, loc in enumerate(locs):
    units.append('''	division = {
		name = "%d. Sun Guard"
		location = %d
		division_template = "Sun Guard"
		start_experience_factor = 0.2
		start_equipment_factor = 1
	}
''' % (i + 1, loc))
units.append('}\n')
w(M('history', 'units', 'MUU_2026.txt'), ''.join(units))

# flaga: granat, zlote slonce z osmioma promieniami (symbol Mu u Churchwarda)
S = 8
im = Image.new('RGBA', (82 * S, 52 * S), (16, 42, 92, 255)); d = ImageDraw.Draw(im)
d.rectangle((0, 40 * S, 82 * S, 52 * S), fill=(32, 150, 140, 255))
cx, cy, r = 41 * S, 21 * S, 9 * S
for k in range(8):
    a = k * math.pi / 4
    pts = [(cx + math.cos(a) * 17 * S, cy + math.sin(a) * 17 * S),
           (cx + math.cos(a + 0.22) * r, cy + math.sin(a + 0.22) * r),
           (cx + math.cos(a - 0.22) * r, cy + math.sin(a - 0.22) * r)]
    d.polygon(pts, fill=(236, 186, 60, 255))
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(246, 204, 80, 255))
d.ellipse((cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45), fill=(16, 42, 92, 255))
def tga(img, path):
    a = np.array(img.convert('RGBA'))[::-1][..., [2, 1, 0, 3]]
    hdr = bytes([0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0]) + img.size[0].to_bytes(2, 'little') + img.size[1].to_bytes(2, 'little') + bytes([32, 8])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(hdr + a.tobytes())
for sub, size in (('', (82, 52)), ('medium', (41, 26)), ('small', (10, 7))):
    small = im.resize(size, Image.LANCZOS)
    for suf in ('', '_neutrality', '_democratic', '_communism', '_fascism'):
        tga(small, M('gfx', 'flags', sub, 'MUU%s.tga' % suf) if sub else M('gfx', 'flags', 'MUU%s.tga' % suf))
im.resize((328, 208), Image.LANCZOS).save('flaga_mu.png')

# lokalizacja (ASCII)
def append(fname, lines):
    p = M('localisation', 'english', fname)
    b = open(p, 'rb').read().decode('utf-8-sig')
    keys = {l.split(':')[0].strip() for l in b.split('\n') if ':' in l}
    add = [l for l in lines if l.split(':')[0].strip() not in keys]
    b = b.rstrip('\n') + '\n' + ''.join(' %s\n' % l for l in add)
    open(p, 'wb').write(b'\xef\xbb\xbf' + b.encode('utf-8'))
    return len(add)
cl = ['MUU: "Mu"', 'MUU_DEF: "the Empire of Mu"', 'MUU_ADJ: "Muvian"']
for ide, nm in (('neutrality', 'Empire of Mu'), ('democratic', 'Commonwealth of Mu'), ('communism', "Mu People's Sunland"), ('fascism', 'Solar Dominion of Mu')):
    cl += ['MUU_%s: "%s"' % (ide, nm), 'MUU_%s_DEF: "the %s"' % (ide, nm), 'MUU_%s_ADJ: "Muvian"' % ide]
print('kraj loc', append('countries_l_english.yml', cl))
print('stany loc', append('state_names_l_english.yml', ['STATE_%d: "%s"' % (sid, nm) for sid, nm, vp, vpn in names]))
print('VP loc', append('victory_points_l_english.yml', ['VICTORY_POINTS_%d: "%s"' % (vp, vpn) for sid, nm, vp, vpn in names]))
for sid, nm, vp, vpn in names:
    assert all(ord(c) < 128 for c in nm + vpn)
