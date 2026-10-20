Archiwum: pliki wyjete z moda, gra ich nie wczytuje (tools/ nie jest ladowany).

decisions_vanilla/ (2026-10-20, prosba autora): GER.txt, SOV.txt i ich kategorie to byly kopie
plikow gry z 1936 (~41 tys. linii). Nic w modzie z nich nie korzystalo, a gra liczyla je co tick
dla GER i SOV i dawaly wiekszosc bledow walidatora. Zmiany moda w nich: drobne id stanow w GER.txt
(1071/1057/1072) i zakomentowany prototyp SOV_rebel.
Przywrocenie: git mv z powrotem do common/decisions/ (i categories/).
