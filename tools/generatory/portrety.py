"""Klasyczne generyczne portrety przywodcow z gry zamiast GFX_portrait_generic_* (portrety naukowcow)."""
import re
L = 'gfx/leaders/'
EUROPE = ['Europe/Portrait_Europe_Generic_1.dds', 'Europe/Portrait_Europe_Generic_2.dds', 'Europe/Portrait_Europe_Generic_3.dds',
          'Europe/portrait_europe_generic_4.dds', 'Europe/portrait_europe_generic_5.dds', 'Europe/portrait_europe_generic_6.dds',
          'Europe/Portrait_Europe_Generic_land_1.dds', 'Europe/Portrait_Europe_Generic_land_2.dds', 'Europe/Portrait_Europe_Generic_land_3.dds',
          'Europe/Portrait_Europe_Generic_land_4.dds', 'Europe/Portrait_Europe_Generic_land_5.dds', 'Europe/portrait_europe_generic_land_13.dds',
          'Europe/portrait_europe_generic_land_19.dds']
AFRICA = ['Africa/Portrait_Africa_Generic_%s.dds' % s for s in ('1', '2', '3', 'land_1', 'land_2', 'land_3')]
ARABIA = ['SAU/Portrait_Arabia_Generic_%s.dds' % s for s in ('1', '2', '3', 'land_1', 'land_2', 'land_3')]
ASIA = ['Asia/Portrait_Asia_Generic_%s.dds' % s for s in ('1', '2', '3', 'land_1', 'land_2', 'land_3')]
FEMALE = 'Asia/Portrait_Asia_Generic_female_1.dds'
POOL = {'europe': EUROPE, 'africa': AFRICA, 'arabia': ARABIA, 'asia': ASIA}

def klasyczny(sprite):
    """'GFX_portrait_generic_africa_male_07' albo 'africa_male_07' -> '"gfx/leaders/..."'"""
    m = re.search(r'(europe|africa|arabia|asia)_(male|female)_(\d+)', sprite)
    if not m: raise ValueError(sprite)
    reg, sex, n = m.group(1), m.group(2), int(m.group(3))
    path = FEMALE if sex == 'female' else POOL[reg][(n - 1) % len(POOL[reg])]
    return '"%s%s"' % (L, path)

def zamien(text):
    return re.sub(r'GFX_portrait_generic_(?:europe|africa|arabia|asia)_(?:male|female)_\d+', lambda m: klasyczny(m.group(0)), text)
