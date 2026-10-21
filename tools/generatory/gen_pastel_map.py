# pastelowa mapa w klimacie ~2008-2012 (inspiracja: Twilight of the Anthropocene)
# bierze pliki z gry i nakłada poprawki, więc po patchu gry wystarczy odpalić ponownie
# użycie: python -I gen_pastel_map.py <folder moda>
import sys, os, re
import numpy as np
from PIL import Image

GAME = "C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV"
MOD = sys.argv[1]

# --- strojenie (najważniejsze gałki) ---
PASTEL_SATURATION = 1.08   # nasycenie kolorów krajów (1 = jak w grze)
PASTEL_LIGHTEN = 0.10      # ile koloru kraju idzie w stronę kremowej bieli
PASTEL_TINT = (1.0, 0.98, 0.94)
OUTLINE_DARKEN = 0.60      # krawędź kraju (gra: 0.5, ciemniejsza)

CONSTANTS = {
    # jak w TotA: pełne wypełnienie krajów, ostre granice
    'GB_CAM_MIN': '60.0f', 'GB_CAM_MAX': '330.0f', 'GB_CAM_MAX_FILLING_CLAMP': '1.0f',
    'GB_OPACITY_NEAR': '0.99f', 'GB_OPACITY_FAR': '1.00f',
    'BORDER_LIGHT_REMOVAL_FACTOR': '0.99f', 'GB_STRENGTH_CH2': '0.4', 'GB_FIRST_LAYER_PRIORITY': '0.5',
    # pastel: jaśniejsza woda, lżejsza mgła i fog of war, mniej szarej nocy
    'WATER_COLOR_LIGHTNESS': '0.95',
    'FOG_COLOR': 'float3( 0.35, 0.58, 0.85 )', 'FOG_MAX': '0.2f',
    'FOW_MAX': '0.4f',
    'BORDER_NIGHT_DESATURATION_MAX': '0.1f',
    'SNOW_COLOR': 'float3( 0.78, 0.82, 0.92 )',
}


def rd(p):
    return open(p, 'rb').read().decode('utf-8')


def wr(rel, t):
    p = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(t.encode('utf-8'))


def constants():
    t = rd(GAME + '/gfx/FX/constants.fxh')
    for k, v in CONSTANTS.items():
        t, n = re.subn(r'(?m)^(static const float3?\s+%s\s*=\s*)[^;]+;' % k, lambda m: m.group(1) + v + ';', t)
        assert n == 1, k
    # komentarz w środku Code [[ ]], poza blokiem plik czyta parser skryptów
    t = t.replace('[[', '[[\n// DejvORI: pastelowa mapa, gen_pastel_map.py', 1)
    wr('gfx/FX/constants.fxh', t)


def border_shader():
    t = rd(GAME + '/gfx/FX/standardfuncsgfx.fxh')
    old = 'float4 vGBDist = gradient_border_multisample_alpha( tex2D( gbTex, uv ), gbTex, uv );'
    new = old + (
        '\n\t\t// DejvORI: pastelowe kolory krajow'
        '\n\t\tfloat vGBLum = dot( vGBDist.rgb, LUMINANCE_VECTOR );'
        '\n\t\tvGBDist.rgb = saturate( lerp( float3( vGBLum, vGBLum, vGBLum ), vGBDist.rgb, %.2ff ) );'
        '\n\t\tvGBDist.rgb = lerp( vGBDist.rgb, float3( %.2ff, %.2ff, %.2ff ), %.2ff );'
        % ((PASTEL_SATURATION,) + PASTEL_TINT + (PASTEL_LIGHTEN,)))
    # dwie wersje gradient_border_process_channel, obie dostają poprawkę
    assert t.count(old) == 2
    t = t.replace(old, new)
    old = 'vCh = lerp( vCh, vCh * .5, vThick );'
    assert t.count(old) == 2
    t = t.replace(old, 'vCh = lerp( vCh, vCh * %.2f, vThick ); // DejvORI: miekka krawedz' % OUTLINE_DARKEN)
    wr('gfx/FX/standardfuncsgfx.fxh', t)


def lum(c):
    return (c * [0.2125, 0.7154, 0.0721]).sum(-1, keepdims=True)


def water(c):
    # jasny akwamaryn jak mapy z ~2009, głębia zostaje
    l = lum(c)
    out = np.array([0.22, 0.70, 1.00]) * (0.80 + 0.90 * l)
    return np.clip(out * 0.88 + c * 0.12, 0, 1)


def land(c):
    l = lum(c)
    c = l + (c - l) * 1.10
    c = c * 0.93 + 0.06
    return np.clip(c * [1.0, 0.99, 0.95], 0, 1)


def texture(name, fn, fmt):
    im = Image.open(GAME + '/map/terrain/' + name).convert('RGBA')
    a = np.asarray(im).astype(np.float32) / 255
    a[..., :3] = fn(a[..., :3])  # alfa (np. maska świateł miast) bez zmian
    out = Image.fromarray((a * 255 + 0.5).astype('uint8'), 'RGBA')
    p = os.path.join(MOD, 'map/terrain', name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if fmt:
        out.save(p, pixel_format=fmt)
    else:
        out.save(p)


constants()
border_shader()
for i in range(3):
    texture('colormap_water_%d.dds' % i, water, 'DXT5')
texture('colormap_rgb_cityemissivemask_a.dds', land, None)
print('ok')
