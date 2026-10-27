# lata technologii 1936-1950 -> 2026-2046: początek prawie jak w grze, koniec rozciągnięty (1947 -> 2040); sprzed 1936 = +90
# bierze pliki z gry, więc po patchu gry wystarczy odpalić ponownie
# użycie: python -I gen_tech_years.py <folder moda>
import sys, re, pathlib

GAME = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV")
MOD = pathlib.Path(sys.argv[1])

B = 9.5 / 168      # krzywa: 1938 -> 2028, 1950 -> 2046
A = 0.75 - 2 * B

def year(y):
	d = int(y) - 1936
	if d < 0:
		return int(y) + 90
	return int(2026 + A * d + B * d * d + 0.5)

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
