# Generator achievementow moda (Playthrough Overview -> Awards)
# uzycie: python -I gen_achievements.py <folder moda>
# pisze: common/achievements/DV_achievements.txt, loc DV_achievements_l_english.yml, ikonki gfx/achievements
import os
import sys
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageOps

MOD = sys.argv[1]
GAME = r"C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV"
FONT = r"C:/Windows/Fonts/arialbd.ttf"
START = "has_start_date < 2026.1.2"


def T(s):
    # wcięcia w blokach triggerow pisane spacjami po 4, tu zamiana na taby
    return textwrap.dedent(s).strip("\n").replace("    ", "\t")


# --- warunki wspolne ---
def beaten_by_root(tag, capital=None):
    # pokonany: marionetka ROOT, skapitulowal w wojnie z ROOT albo zniknal (opcjonalnie ROOT trzyma stolice)
    gone = f"NOT = {{ country_exists = {tag} }}"
    if capital:
        gone = f"AND = {{ NOT = {{ country_exists = {tag} }} controls_state = {capital} }}"
    return T(f"""
    OR = {{
        {tag} = {{ is_subject_of = ROOT }}
        {tag} = {{ has_capitulated = yes has_war_with = ROOT }}
        {gone}
    }}""")


def taken_by_root(tag, capital):
    # przejety: marionetka ROOT albo zaanektowany (ROOT trzyma stolice)
    return T(f"""
    OR = {{
        {tag} = {{ is_subject_of = ROOT }}
        AND = {{ NOT = {{ country_exists = {tag} }} controls_state = {capital} }}
    }}""")


ORI_BEAT_DEJ = T("""
    OR = {
        has_country_flag = ORI_won_rospuda_war
        DEJ = { is_subject_of = ROOT }
        AND = { NOT = { country_exists = DEJ } controls_state = 1083 }
    }""")

DEJ_BEAT_ORI = T("""
    OR = {
        has_country_flag = DEJ_won_rospuda_war
        ORI = { is_subject_of = ROOT }
        AND = { NOT = { country_exists = ORI } controls_state = 97 }
    }""")

# cale USA = kazdy stan z rdzeniem USA nalezy do ROOT
# bylo all_state + is_core_of = USA: po zniknieciu USA (start wojny domowej) warunek byl prawdziwy od razu
#USA_WHOLE = T("""
#    all_state = {
#        OR = {
#            NOT = { is_core_of = USA }
#            is_owned_by = ROOT
#        }
#    }""")
def usa_core_states():
    import re
    files = {}
    for root in (os.path.join(GAME, "history", "states"), os.path.join(MOD, "history", "states")):
        for f in os.listdir(root):
            m = re.match(r"(\d+)", f)
            if m:
                files[int(m.group(1))] = os.path.join(root, f)  # mod nadpisuje gre
    ids = []
    for sid, path in sorted(files.items()):
        txt = open(path, encoding="utf-8-sig", errors="ignore").read()
        txt = "\n".join(l.split("#")[0] for l in txt.splitlines())
        if re.search(r"add_core_of\s*=\s*USA\b", txt):
            ids.append(sid)
    assert len(ids) > 40, ids
    return ids


USA_CORES = usa_core_states()
USA_WHOLE = "\n".join(f"owns_state = {i}" for i in USA_CORES)

NE_TAGS = "IRF NRU KAP NWE VER HRD NEY ALM FRG CHV"  # jak is_NE_warlord

PAC_WON = T("""
    OR = {
        has_global_flag = ASIA_chi_won_pacific_war
        AND = {
            has_global_flag = ASIA_pacific_war_started
            JAP = { OR = { exists = no is_subject_of = ROOT has_capitulated = yes } }
            MON = { OR = { exists = no is_subject_of = ROOT has_capitulated = yes } }
            RAJ = { OR = { exists = no is_subject_of = ROOT has_capitulated = yes } }
        }
    }""")

# --- lista: (id, possible, happened, ikonka, nazwa, opis) ---
# ikonka: (flaga glowna, flaga pokonanego albo None, napis albo None)
A = []


def ach(key, possible, happened, icon, name, desc):
    A.append((key, possible, happened, icon, name, desc))


# testowy, zostaje jako najlatwiejszy
ach("dejvori_test_still_breathing", [START], ["date > 2026.1.8"],
    ("DEJ_neutrality", None, None),
    "Still Breathing",
    "Survive the first week of 2026. Dejv has not annexed you yet. Give him time.")

# 1. ORI wygrywa z DEJ, osobno dla kazdej liderki/lidera
ach("dejvori_ori_beats_dej", [START, "tag = ORI"],
    ["tag = ORI", "NOT = { has_country_flag = ORI_gov_haj }", "NOT = { has_country_flag = ORI_gov_kul }", ORI_BEAT_DEJ],
    ("ORI_democratic", "DEJ_neutrality", None),
    "Grandma Server Wins",
    "As Ori, win the war against Dejvonia. The king is sent back to Olecko with a strongly worded message and a tray of mushrooms from Starobojary.")
ach("dejvori_komi_beats_dej", [START, "tag = ORI"],
    ["tag = ORI", "has_country_flag = ORI_gov_haj", ORI_BEAT_DEJ],
    ("ORI_neutrality", "DEJ_neutrality", "KOMI"),
    "Last Train to Olecko",
    "As Komi, win the war against Dejvonia. The front arrived on schedule, which nobody in Podlasie has ever seen before. KomiBleh tweeted it before the generals knew.")
ach("dejvori_kulkien_beats_dej", [START, "tag = ORI"],
    ["tag = ORI", "has_country_flag = ORI_gov_kul", ORI_BEAT_DEJ],
    ("ORI_KUL", "DEJ_neutrality", "KUL"),
    "Podlasie for Podlasians",
    "As Kulkien, win the war against Dejvonia. Alone, without Rypin, without Suwalki, without anyone. Just like the movement wanted.")

# 2. DEJ wygrywa z ORI
ach("dejvori_dej_beats_ori", [START, "tag = DEJ"],
    ["tag = DEJ", DEJ_BEAT_ORI],
    ("DEJ_fascism", "ORI_democratic", None),
    "Gloria Dejvoniae",
    "As Dejvonia, win the war over the Rospuda. Bialystok, a metropole where millions live, now pays taxes to Olecko. OriOver.")

# 3. Prawda przejmuje DEJ
ach("dejvori_prawda_takeover", [START, "tag = DEJ"],
    ["tag = DEJ", "has_country_flag = DEJ_prawda_rules"],
    ("DEJ_neutrality", None, "INC."),
    "Dejvonia Incorporated",
    "Let Prawda take over Dejvonia. King Dejv is now Chief Vibes Officer. Nobody told him what it means.")

# 4. zjednoczenie USA przez watazkow (tagi nie istnieja na starcie, wiec w possible tylko data)
USA = [
    ("FED", "USA_democratic", "Federal Reboot",
     "As the Federal Government, own every core state of the old United States. Washington is back and somehow the debt is bigger."),
    ("CSA", "CSA", "The South Did It Again",
     "As the Confederacy, own every core state of the old United States. Nobody expected it to work this time either."),
    ("MID", "USA_democratic", "Flyover Country Strikes Back",
     "As the Midwest, own every core state of the old United States. The coasts finally learned where Iowa is."),
    ("CAL", "USA_democratic", "Silicon Union",
     "As California, own every core state of the old United States. The new constitution has a subscription plan."),
    ("CAS", "USA_democratic", "Cascadian Dream",
     "As Cascadia, own every core state of the old United States. The whole country now smells of rain and overpriced coffee."),
    ("SAN", "USA_democratic", "Grove Street Forever",
     "As San Andreas, own every core state of the old United States. Ah shit, here we go again."),
]
for tag, flag, name, desc in USA:
    ach(f"dejvori_usa_{tag.lower()}", [START],
        [f"original_tag = {tag}", "has_global_flag = usa_civil_war_MOD", USA_WHOLE],
        (flag, None, tag), name, desc)

# 5. zjednoczenie Nowej Anglii
ach("dejvori_new_england", [START],
    ["OR = { " + " ".join(f"original_tag = {t}" for t in NE_TAGS.split()) + " }",
     "has_country_flag = NE_united"],
    ("USA_democratic", None, "NE"),
    "Lobster Unification",
    "Unite New England as one of its warlords. The region finally agrees on something, and it is that you are in charge. For now.")

# 6. Pacyfik
ach("dejvori_chi_pacific", [START, "tag = CHI"],
    ["tag = CHI", PAC_WON],
    ("CHI_neutrality", "JAP_democratic", None),
    "Pacific Vlog",
    "As China, win the Pacific War. Gustaw Chiny uploads the victory parade in 4K. The Patronite goal is reached in eleven minutes.")

# 7. CyberEntropia
ach("dejvori_sov_total", [START, "tag = SOV"],
    ["tag = SOV", taken_by_root("UKS", 202), taken_by_root("BLS", 206),
     beaten_by_root("UKR"), beaten_by_root("ORI", 97), beaten_by_root("DEJ", 1083),
     "controls_state = 89"],
    ("SOV_democratic", None, "ROOT"),
    "sudo rm -rf /poland",
    "As CyberEntropia, take over the Ukrainian and Belarusian republics, defeat Ukraine, Oritopia and Dejvonia, and control Krakow. Entropia has root access to Eastern Europe. The steam boilers are still leaking.")

# 8. wlasne
ach("dejvori_dej_lost_nsp", [START, "tag = DEJ"],
    ["tag = DEJ", "has_country_flag = DEJ_lost_nsp_war"],
    ("DEJ_neutrality", "NSP", None),
    "Welcome to the Crackhouse",
    "As Dejvonia, lose the war against NSP. Elgorolgo sends his regards. The kingdom is now Olecko and a strong opinion.")
ach("dejvori_dej_exorcism", [START, "tag = DEJ"],
    ["tag = DEJ", "has_country_flag = DEJ_evil_dejv_defeated"],
    ("DEJ_communism", None, "EXE"),
    "Ctrl+Z",
    "As Dejvonia, defeat Evil Dejv. The red eye was painted over in MS Paint. Badly. The Instagram password is still unknown.")
ach("dejvori_union_exit", [START],
    ["has_country_flag = UNION_left"],
    ("EUR_democratic", None, "EXIT"),
    "Unsubscribe",
    "Leave the Union. Bartek Lin is very disappointed and writes a 40 page report about it. Nobody reads it.")
ach("dejvori_ukr_total", [START, "tag = UKR"],
    ["tag = UKR", "has_global_flag = UKR_total_victory"],
    ("UKR_communism", "SOV_democratic", None),
    "Boilers Hate Water",
    "As Ukraine, achieve total victory over CyberEntropia. It turns out steam tanks really cannot cross the Dnieper.")
ach("dejvori_bls_neutral", [START, "tag = BLS"],
    ["tag = BLS", "has_global_flag = BLS_independence_secured"],
    ("BLS_democratic", None, None),
    "Nobody Wanted Us Anyway",
    "As Belarus, stay independent until mid 2029, without CyberEntropia or Oritopia taking you. Minsk declares itself non-aligned. Hajnowka is not impressed.")

ach("dejvori_sov_afghanistan", [START, "tag = SOV"],
    ["tag = SOV", "has_country_flag = CBE_afg_won"],
    ("SOV_democratic", "AFG_democratic", None),
    "Graveyard With Wi-Fi",
    "As CyberEntropia, conquer the whole of Afghanistan and proclaim the Afghan Steam Republic. The first empire to leave the graveyard alive. The toll booths stay.")


# --- ikonki ---
def load_flag(name):
    for base in (os.path.join(MOD, "gfx/flags"), os.path.join(GAME, "gfx/flags")):
        p = os.path.join(base, name + ".tga")
        if os.path.exists(p):
            return Image.open(p).convert("RGBA")
    raise SystemExit("brak flagi: " + name)


def make_icon(flag, loser, text):
    im = Image.new("RGBA", (64, 64), (28, 28, 30, 255))
    d = ImageDraw.Draw(im)
    im.paste(load_flag(flag).resize((54, 36), Image.LANCZOS), (5, 10))
    d.rectangle([4, 9, 59, 46], outline=(15, 15, 15, 255))
    if loser:
        # pokonany: mala flaga w rogu, przekreslona
        small = load_flag(loser).resize((24, 16), Image.LANCZOS)
        im.paste(small, (36, 40))
        d.rectangle([35, 39, 60, 56], outline=(10, 10, 10, 255))
        d.line([37, 41, 58, 54], fill=(200, 30, 30, 255), width=2)
        d.line([58, 41, 37, 54], fill=(200, 30, 30, 255), width=2)
    if text:
        f = ImageFont.truetype(FONT, 11)
        w = d.textlength(text, font=f)
        x = 4 if loser else (64 - w) / 2
        d.text((x + 1, 50), text, font=f, fill=(0, 0, 0, 255))
        d.text((x, 49), text, font=f, fill=(235, 200, 90, 255))
    d.rectangle([0, 0, 63, 63], outline=(90, 90, 90, 255))
    d.rectangle([1, 1, 62, 62], outline=(10, 10, 10, 255))
    return im


def variants(im):
    grey = ImageOps.grayscale(im.convert("RGB")).convert("RGBA")
    ne = grey.copy()
    d = ImageDraw.Draw(ne)
    d.line([10, 10, 53, 53], fill=(170, 30, 30, 255), width=6)
    d.line([53, 10, 10, 53], fill=(170, 30, 30, 255), width=6)
    return im, grey, ne


def block(name, lines):
    out = [f"\t{name} = {{"]
    for ln in lines:
        out += ["\t\t" + x for x in ln.split("\n")]
    out.append("\t}")
    return out


def main():
    os.makedirs(os.path.join(MOD, "common/achievements"), exist_ok=True)
    os.makedirs(os.path.join(MOD, "gfx/achievements"), exist_ok=True)
    txt = ["# wygenerowane przez gen_achievements.py (generatory), nie edytuj recznie",
           "unique_id = dejvori", ""]
    loc = ["l_english:"]
    sheet = Image.new("RGBA", (68 * 3, 68 * len(A)), (0, 0, 0, 0))
    for i, (key, pos, hap, icon, name, desc) in enumerate(A):
        txt.append(f"{key} = {{")
        txt += block("possible", pos)
        txt += block("happened", hap)
        txt += ["}", ""]
        loc.append(f' {key}_NAME:0 "{name}"')
        loc.append(f' {key}_DESC:0 "{desc}"')
        for j, (suf, im) in enumerate(zip(("", "_grey", "_not_eligible"), variants(make_icon(*icon)))):
            im.save(os.path.join(MOD, "gfx/achievements", key + suf + ".dds"))
            sheet.paste(im, (j * 68, i * 68))
    with open(os.path.join(MOD, "common/achievements/DV_achievements.txt"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(txt))
    with open(os.path.join(MOD, "localisation/english/DV_achievements_l_english.yml"), "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write("\n".join(loc) + "\n")
    if len(sys.argv) > 2:
        sheet.save(sys.argv[2])
    print(len(A), "achievementow")


main()
