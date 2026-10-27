# lata technologii 1936-1950 -> 2026-2050 (liniowo, starsze techy przesuwają się proporcjonalnie, np. 1918 -> 1995)
# bierze pliki z gry, więc po patchu gry wystarczy odpalić ponownie
# użycie: python -I gen_tech_years.py <folder moda>
import sys, re, pathlib

GAME = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV")
MOD = pathlib.Path(sys.argv[1])

def year(y):
	return int(2026 + (int(y) - 1936) * 24 / 14 + 0.5)

def convert(src, dst, pattern):
	t = src.read_bytes().decode("utf-8")
	t, n = re.subn(pattern, lambda m: m.group(1) + str(year(m.group(2))), t)
	dst.parent.mkdir(parents=True, exist_ok=True)
	dst.write_bytes(t.encode("utf-8"))
	print(f"{dst.relative_to(MOD)}: {n}")

for f in sorted((GAME / "common/technologies").glob("*.txt")):
	convert(f, MOD / "common/technologies" / f.name, r"(start_year\s*=\s*)(1[89]\d\d)\b")
# podpisy lat w oknie technologii
convert(GAME / "interface/countrytechtreeview.gui", MOD / "interface/countrytechtreeview.gui", r'(text\s*=\s*")(1[89]\d\d)(?=")')
