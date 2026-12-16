#!/usr/bin/python3
"""Ativa ou desfaz apenas a decoração Fósforo."""
import json
import subprocess
import sys
import decoracao
import tema

grupo = 'org.kde.kdecoration2'
backup = tema.PREF.with_name('decoracao-anterior.json')
args = ['--file', 'kwinrc', '--group', grupo, '--key']


def gravar(valores):
    for chave, valor in valores.items():
        subprocess.run(['kwriteconfig6', *args, chave, valor if valor else '--delete'],check=True)
    subprocess.run(['qdbus6','org.kde.KWin','/KWin','reconfigure'],check=True)


TEMAS = (decoracao.KWIN['theme'], decoracao.KWIN['theme']+'Alt')


def configurar_vidro(nivel):
    for grupo_kwin, chave, valor in [('Effect-blur','BlurStrength',str(nivel)), ('Plugins','blurEnabled','true')]:
        subprocess.run(['kwriteconfig6','--file','kwinrc','--group',grupo_kwin,'--key',chave,valor],check=True)


def main():
    anterior = {k:subprocess.check_output(['kreadconfig6', *args, k],text=True).strip()
                for k in decoracao.KWIN}
    gerenciador = len(sys.argv)==3 and sys.argv[1]=='--gerenciador'
    if sys.argv[1:] == ['--desfazer']:
        if anterior['theme'] not in TEMAS:
            raise SystemExit('A decoração Fósforo já está desativada.')
        destino = json.loads(backup.read_text())
        if destino.keys() != anterior.keys():
            raise SystemExit('Cópia de segurança inválida.')
    elif not sys.argv[1:] or gerenciador:
        ajustes = json.loads(sys.argv[2]) if gerenciador else tema.opcoes()
        alternar = gerenciador and anterior['theme']==TEMAS[0]
        decoracao.gerar(ajustes, 'FosforoAlt' if alternar else 'Fosforo')
        if anterior['theme'] not in TEMAS:
            tema.salvar(backup, json.dumps(anterior))
        destino = dict(decoracao.KWIN, theme=TEMAS[int(alternar)])
    else:
        raise SystemExit('Uso: janelas.py [--desfazer]')
    try:
        if gerenciador:
            configurar_vidro(ajustes['vidro'])
        gravar(destino)
        if gerenciador:
            subprocess.run(['qdbus6','org.kde.KWin','/Effects','reconfigureEffect','blur'],check=True)
    except subprocess.CalledProcessError:
        gravar(anterior)
        raise
    print('Decoração configurada:', destino['theme'])


if __name__ == '__main__':
    main()
