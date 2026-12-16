#!/usr/bin/python3
from pathlib import Path
import tema as t
from backup import ARQUIVOS

preferencias = Path(__file__).with_name('preferencias.json')
if preferencias.is_file() and not t.PREF.exists():
    t.salvar(t.PREF, preferencias.read_text())

t.gerar(*t.ler())
dest = t.DATA/'fosforo'
for filename in ARQUIVOS:
    t.salvar(dest/filename, Path(__file__).with_name(filename).read_text())
t.instalar_marca(t.ler()[0])
print('Fósforo instalado em', t.DATA)
