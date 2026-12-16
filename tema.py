"""Recursos compartilhados pelo Plasma e pela janela de Aparência."""
import configparser
import decoracao
import io
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

CORES = dict(Menta='#96E6BC', Gelo='#99D5FF', Lavanda='#C6B4FF',
             Rosa='#FFADCA', Damasco='#FFBE93', Mel='#F1D581', Prata='#DEDDE0')
FUNDO, PAINEL, VIDRO = '#101113', '#1C1D20', '#1B1C1F'
TEXTO, AUX, TINTA = '#F5F3ED', '#B3B3B6', '#111315'
ERRO = '#FF9494'
DATA = Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')
PREF = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'fosforo/aparencia.v1.json'
GLOBAL = 'org.fosforo.desktop'


def salvar(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        try:
            tmp.write(data.encode())
            tmp.close()
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


def ler():
    try:
        p = json.loads(PREF.read_text())
        if isinstance(p, dict) and p.get('cor') in list(CORES):
            b = p.get('brilho')
            if type(b) is int and 0 <= b <= 100:
                return p['cor'], b
    except (OSError, ValueError):
        pass
    return 'Menta', 50


def rgb(hexcode):
    return ','.join(str(int(hexcode[i:i+2], 16)) for i in (1, 3, 5))


def sobre_fundo(cor, percentual):
    # O KDE espera cores sólidas. Componha o destaque sobre o grafite.
    canais = (1, 3, 5)
    return '#' + ''.join(f'{round((int(cor[i:i+2],16)*percentual + int(FUNDO[i:i+2],16)*(100-percentual))/100):02X}'
                         for i in canais)


# Limites em unidades lógicas. O teto da seleção preserva o texto claro.
AJUSTES = {
    'selecao': ('Intensidade da seleção', 10, 40, 25, '%'),
    'raio': ('Cantos', 0, 16, 16, ' px'),
    'sombra': ('Sombra', 0, 100, 50, '%'),
    'botao': ('Ícones dos botões', 7, 12, 8, ' px'),
    'painel': ('Transparência do painel', 0, 32, 17, '%'),
    'menu': ('Transparência dos menus', 0, 32, 17, '%'),
    'vidro': ('Desfoque global do KWin', 1, 15, 15, ' / 15'),
}
SEGUIR = 'Seguir destaque'


def opcoes():
    try:
        p = json.loads(PREF.read_text())
    except (OSError, ValueError):
        p = {}
    if not isinstance(p, dict):
        p = {}
    resultado = {}
    for k, (_, minimo, maximo, padrao, _) in AJUSTES.items():
        v = p.get(k)
        resultado[k] = v if type(v) is int and minimo <= v <= maximo else padrao
    resultado['pasta'] = p.get('pasta') if p.get('pasta') in list(CORES) else SEGUIR
    return resultado


def nome_pasta(nome, ajustes):
    return nome if ajustes['pasta'] == SEGUIR else ajustes['pasta']


def gerar_icones(nome):
    # O KDE substitui o CSS current-color-scheme pela paleta do aplicativo.
    # Preserve o desenho local do Breeze e fixe só as cores das pastas.
    import re
    origem = Path('/usr/share/icons/breeze-dark/places')
    destino = DATA/'icons'/('Fosforo'+nome)
    tamanhos = (16, 22, 24, 32, 48, 64, 96)
    diretorios = []
    for tamanho in tamanhos:
        sub = f'places/{tamanho}'
        for arq in (origem/str(tamanho)).glob('folder*.svg'):
            svg = arq.read_text()
            pequeno = tamanho < 32
            if 'class="ColorScheme-Highlight"' not in svg and not (
                    pequeno and 'class="ColorScheme-Text"' in svg):
                continue
            svg = svg.replace('id="current-color-scheme"', 'id="fosforo"')
            for classe, cor in [('Highlight',CORES[nome]), ('Text',CORES[nome] if pequeno else TINTA)]:
                svg = re.sub(r'(\.ColorScheme-'+classe+r'\s*\{\s*color:\s*)#[a-fA-F0-9]+',
                             r'\g<1>'+cor, svg)
            salvar(destino/sub/arq.name,svg)
        if not (destino/sub/'folder.svg').is_file():
            raise OSError('Instale os ícones Breeze Dark.')
        # O Dolphin procura inode-directory nas pastas sem ícone especial.
        mime = f'mimetypes/{tamanho}'
        salvar(destino/mime/'inode-directory.svg', (destino/sub/'folder.svg').read_text())
        diretorios.extend((sub,mime))
    indice = f'[Icon Theme]\nName=Fósforo · {nome}\nInherits=breeze-dark\nDirectories='+','.join(diretorios)+'\n'
    for sub in diretorios:
        tipo, tamanho = sub.split('/')
        contexto = 'Places' if tipo == 'places' else 'MimeTypes' 
        indice += f'\n[{sub}]\nContext={contexto}\nType=Fixed\nSize={tamanho}\n'
    salvar(destino/'index.theme',indice)
    return destino.name


def esquema(nome, selecao=25):
    c = CORES[nome]
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.optionxform = str
    cfg.read('/usr/share/color-schemes/BreezeDark.colors')
    cfg['General'] = dict(Name='Fósforo '+nome, ColorScheme='Fosforo'+nome)
    for s in cfg:
        if not s.startswith('Colors:'):
            continue
        sel = s == 'Colors:Selection'
        bg = sobre_fundo(c, selecao) if sel else FUNDO if s == 'Colors:View' else PAINEL
        roles = dict(BackgroundNormal=bg, BackgroundAlternate=bg if sel else '#25262A',
                     DecorationFocus=sobre_fundo(c, 55) if sel else c,
                     DecorationHover=sobre_fundo(c, 10) if s == 'Colors:View' else c,
                     ForegroundNormal=TEXTO, ForegroundInactive=TEXTO if sel else AUX,
                     ForegroundActive=c, ForegroundLink=c, ForegroundVisited=TEXTO if sel else AUX,
                     ForegroundNegative=ERRO, ForegroundNeutral='#FFD38A',
                     ForegroundPositive='#91E4AE')
        cfg[s].update({key: rgb(value) for key, value in roles.items()})
    for estado, cor in [('active', TEXTO), ('inactive', AUX)]:
        cfg['WM'].update({estado+'Background': rgb(PAINEL), estado+'Foreground': rgb(cor),
                          estado+'Blend': rgb(cor)})
    out = io.StringIO()
    cfg.write(out, space_around_delimiters=False)
    return out.getvalue()


def moldura(c, brilho, solida, transparencia=17):
    # FrameSvg estica as bordas e mantém o raio dos quatro cantos.
    base = PAINEL if solida else VIDRO
    alpha = 1 if solida else (100-transparencia)/100
    luz = .16 * brilho / 50
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="192" height="96">']
    # O Plasma renderiza cada ID isoladamente. A rotação precisa ficar
    # dentro da peça, inclusive na máscara usada pelo desfoque do KWin.
    svg.append('<rect id="hint-stretch-borders" width="1" height="1" fill="none"/>')
    for prefix, x in [('', 0), ('mask-', 96)]:
        fill = 'black' if prefix else base
        opacity = 1 if prefix else alpha
        svg.append(f'<rect id="{prefix}center" x="{x+20}" y="20" width="56" height="56" '
                   f'fill="{fill}" fill-opacity="{opacity}"/>')
        for i, side in enumerate(['top', 'right', 'bottom', 'left']):
            corner = ['topleft', 'topright', 'bottomright', 'bottomleft'][i]
            for name, d, line in [
                (side, 'M20 0H76V20H20Z', 'M20 0H76V1H20Z'),
                (corner, 'M0 20A20 20 0 0 1 20 0V20Z',
                 'M0 20A20 20 0 0 1 20 0V1A19 19 0 0 0 1 20Z')]:
                svg.append(f'<g id="{prefix}{name}"><g transform="translate({x} 0) rotate({90*i} 48 48)">')
                svg.append(f'<path d="{d}" fill="{fill}" fill-opacity="{opacity}"/>')
                if not prefix:
                    # Restrinja a cor ao reflexo de 1 px, sem tingir o vidro.
                    svg.append(f'<path d="{line}" fill="white" fill-opacity="{.18 if name=="top" else .13}"/>')
                    if name == 'top' and luz:
                        svg.append(f'<path d="{line}" fill="{c}" fill-opacity="{luz}"/>')
                svg.append('</g></g>')
    for side in ['top', 'right', 'bottom', 'left']:
        svg.append(f'<rect id="hint-{side}-margin" width="12" height="12" fill="none"/>')
    return ''.join(svg)+'</svg>'


def gerar_cores(selecao=25):
    for n in CORES:
        salvar(DATA/f'color-schemes/Fosforo{n}.colors', esquema(n, selecao))


def gerar(nome, brilho, estilo='fosforo', ajustes=None):
    ajustes = ajustes or opcoes()
    decoracao.gerar(ajustes)
    kwin = "\n".join(f"{k}={v}" for k,v in decoracao.KWIN.items())
    gerar_cores(ajustes["selecao"])
    folder = DATA/'plasma/desktoptheme'/estilo
    plugin = dict(Id=estilo, Name='Fósforo' if estilo=='fosforo' else 'Fósforo · Prévia',
                  Version='1.0', License='MIT')
    salvar(folder/'metadata.json', json.dumps({"KPlugin": plugin, "X-Plasma-API": "5.0"}))
    salvar(folder/'plasmarc', '[ContrastEffect]\nenabled=false\n[AdaptiveTransparency]\nenabled=true\n')
    for variant in ('', 'translucent', 'opaque', 'solid'):
        for file, chave in [('dialogs/background.svg','menu'), ('widgets/panel-background.svg','painel')]:
            svg = moldura(CORES[nome], brilho, variant in ('opaque','solid'), ajustes[chave])
            salvar(folder/variant/file, svg)
    pacote = DATA/'plasma/look-and-feel'/GLOBAL
    plugin.update(Id=GLOBAL, Name='Fósforo')
    salvar(pacote/'metadata.json', json.dumps(dict(KPlugin=plugin, KPackageStructure='Plasma/LookAndFeel')))
    salvar(pacote/'contents/defaults', f'''[kdeglobals][General]
ColorScheme=Fosforo{nome}

[kdeglobals][KDE]
widgetStyle=Breeze

[plasmarc][Theme]
name={estilo}

[kwinrc][org.kde.kdecoration2]
{kwin}
''')


def aplicador_icones():
    import sysconfig
    return f"/usr/lib/{sysconfig.get_config_var('MULTIARCH')}/libexec/plasma-changeicons"


BARRAS = (6, 12, 18, 12, 6)


def simbolo(nome):
    barras = ''.join(f'<rect x="{3+4*i}" y="{12-h//2}" width="2" height="{h}" rx="1"/>'
                     for i,h in enumerate(BARRAS))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" '
            f'viewBox="0 0 24 24" fill="{CORES[nome]}">{barras}</svg>')


def instalar_marca(nome):
    # Um nome por cor impede que o cache do lançador retenha a cor anterior.
    icone = 'org.fosforo.' + nome.lower()
    salvar(DATA/'icons/hicolor/scalable/apps'/(icone+'.svg'), simbolo(nome))
    salvar(DATA/'applications/org.fosforo.desktop', f'''[Desktop Entry]
Type=Application
Name=Fósforo — Aparência
GenericName=Gerenciador do tema Fósforo
Keywords=Fosforo;Fósforo;Tema;Pastas;Janelas;Plasma;
Comment=Personalize cores, pastas, janelas e vidro do Plasma
Exec=/usr/bin/python3 "{DATA/'fosforo'}/fosforo.py"
Icon={icone}
Categories=Settings;DesktopSettings;
Terminal=false
''')
    return icone


def script_lancador(icone):
    # Não dependa do ID do painel, que muda a cada instalação.
    return """
    var ps = panels();
    for (var i = 0; i < ps.length; ++i) {
        var lista = ps[i].widgets();
        for (var j = 0; j < lista.length; ++j) {
            var menu = lista[j];
            if (menu.type !== "org.kde.plasma.kickoff" &&
                menu.type !== "org.kde.plasma.kicker") continue;
            menu.currentConfigGroup = ["General"];
            menu.writeConfig("icon", %s);
        }
    }
    """ % json.dumps(icone)
