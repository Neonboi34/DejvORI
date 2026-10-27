# lata technologii 1936-1950 -> 2026-2046: do 1945 rok w rok jak w grze (+90), potem rozciągnięty koniec (1947 -> 2040)
# każdy rok z gry musi dostać inny rok, bo kolumny w oknie technologii to kolejne lata
# bierze pliki z gry, więc po patchu gry wystarczy odpalić ponownie
# użycie: python -I gen_tech_years.py <folder moda>
import sys, re, pathlib

GAME = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV")
MOD = pathlib.Path(sys.argv[1])

LATE = {1946: 2037, 1947: 2040, 1948: 2042, 1949: 2044, 1950: 2046}

def year(y):
	return LATE.get(int(y), int(y) + 90)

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
