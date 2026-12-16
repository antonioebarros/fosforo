"""Pacote de reinstalação independente do usuário e da pasta do projeto."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZIP_DEFLATED

import tema

ARQUIVOS = ('tema.py','fosforo.py','decoracao.py','janelas.py','previa.py',
            'instalar.py','backup.py','reinstalar.sh','LEIA-ME.txt')


def exportar(destino, preferencias):
    destino = Path(destino)
    with NamedTemporaryFile(dir=destino.parent, delete=False) as arquivo:
        tmp = Path(arquivo.name)
    try:
        with ZipFile(tmp,'w',compression=ZIP_DEFLATED) as pacote:
            for nome in ARQUIVOS:
                pacote.write(Path(__file__).with_name(nome),'Fosforo/'+nome)
            pacote.writestr('Fosforo/preferencias.json',json.dumps(preferencias,indent=2))
        with ZipFile(tmp) as pacote:
            if pacote.testzip():
                raise OSError('Falha ao verificar o pacote.')
        os.replace(tmp,destino)
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == '__main__':
    nome,brilho = tema.ler()
    exportar('Fosforo-Debian13.zip',dict(cor=nome,brilho=brilho,**tema.opcoes()))
