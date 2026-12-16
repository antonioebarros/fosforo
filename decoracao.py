"""Decoração Aurorae. O KWin recorta a sombra nos 16 px de padding."""
import json

KWIN = {
    'library': 'org.kde.kwin.aurorae',
    'theme': '__aurorae__svg__Fosforo',
    'BorderSizeAuto': 'false',
    'BorderSize': 'Normal',
}

ICONES = {
    'minimize': 'M8 14H16',
    'maximize': 'M8 8H16V16H8Z',
    'restore': 'M7 10H14V17H7Z M10 8V7H17V14H16',
    'close': 'M8 8L16 16M16 8L8 16',
    'alldesktops': 'M8 6H16L15 11L18 14H6L9 11Z M12 14V19',
    'keepabove': 'M7 15L12 10L17 15M7 6H17',
    'keepbelow': 'M7 9L12 14L17 9M7 18H17',
    'shade': 'M6 7H18M8 15L12 11L16 15',
    'help': 'M9 9C9 4 17 5 15 10L12 13V14M12 17V18',
    'appmenu': 'M6 8H18M6 12H18M6 16H18',
}


def botao(nome, tema, tamanho=8):
    escala = tamanho/8 if nome in ('minimize','maximize','restore','close') else 1
    estados = ('active','inactive','hover','hover-inactive','pressed',
               'pressed-inactive','deactivated','deactivated-inactive')
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="192" height="24">']
    for i, estado in enumerate(estados):
        pressionado = estado.startswith('pressed')
        realce = pressionado or estado.startswith('hover')
        fundo = tema.ERRO if nome == 'close' and estado.startswith('hover') else tema.TEXTO
        opacidade = (.32 if pressionado else .18) if realce else 0
        cor = tema.AUX if 'inactive' in estado or 'deactivated' in estado else tema.TEXTO
        if nome == 'close' and estado.startswith('hover'):
            cor = tema.ERRO
        svg.append(f'''<g id="{estado}-center"><g transform="translate({24*i} 0)">
          <rect width="24" height="24" rx="8" fill="{fundo}" fill-opacity="{opacidade}"/>
          <path transform="translate(12 {12+int(pressionado)}) scale({escala}) translate(-12 -12)" d="{ICONES[nome]}" fill="none"
            stroke="{cor}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>
        </g></g>''')
    return ''.join(svg)+'</svg>'


def moldura(tema, raio=16, sombra=50):
    def canto(inset):
        r = max(0, raio-inset)
        inicio = 16+inset
        fim = inicio+r
        arco = f'A{r} {r} 0 0 1 {fim} {inicio}' if r else ''
        return f'M{inicio} 32V{fim}{arco}H32V32Z'

    # Cada canto mede 32 px (sombra + raio). As faixas retas usam o
    # mesmo perfil de opacidade dos arcos para evitar emendas.
    svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192">
      <defs>
        <linearGradient id="lateral" x2="0" y2="1">
          <stop stop-opacity="0"/><stop offset=".5" stop-opacity=".08"/>
          <stop offset="1" stop-opacity=".36"/>
        </linearGradient>
        <radialGradient id="canto" cx="1" cy="1" r="1">
          <stop stop-opacity=".36"/><stop offset=".5" stop-opacity=".36"/>
          <stop offset=".75" stop-opacity=".08"/><stop offset="1" stop-opacity="0"/>
        </radialGradient>
      </defs>''']
    for valor in ('.08', '.36'):
        svg[0] = svg[0].replace(f'stop-opacity="{valor}"', f'stop-opacity="{float(valor)*sombra/50}"')
    for inactive in (False, True):
        x = 96 if inactive else 0
        prefix = 'decoration-inactive' if inactive else 'decoration'
        base = tema.FUNDO if inactive else tema.PAINEL
        svg.append(f'<rect id="{prefix}-center" x="{x+32}" y="32" width="32" height="32" fill="{base}"/>')
        for i, side in enumerate(('top','right','bottom','left')):
            corner = ('topleft','topright','bottomright','bottomleft')[i]
            for part, sombra, preenchimento, linha in (
                (side, '<rect x="32" width="32" height="16" fill="url(#lateral)"/>',
                 'M32 16H64V32H32Z', 'M32 16H64V17H32Z'),
                (corner, '<rect width="32" height="32" fill="url(#canto)"/>',
                 canto(0), canto(0)+canto(1))):
                svg.append(f'''<g id="{prefix}-{part}"><g transform="translate({x} 0) rotate({90*i} 48 48)">
                  {sombra}<path d="{preenchimento}" fill="{base}"/>
                  <path d="{linha}" fill-rule="evenodd" fill="white" fill-opacity="{.22 if part=='top' else .13}"/>
                </g></g>''')
        # Sem bordas, o Aurorae usa apenas o centro na janela maximizada.
        suffix = '-inactive' if inactive else ''
        svg.append(f'<rect id="decoration-maximized{suffix}-center" x="{x}" y="96" width="96" height="96" fill="{base}"/>')
    return ''.join(svg)+'</svg>'


def gerar(ajustes=None, pacote="Fosforo"):
    import tema
    ajustes = ajustes or tema.opcoes()
    pasta = tema.DATA/'aurorae/themes'/pacote
    titulo = 'Fósforo' if pacote=='Fosforo' else 'Fósforo · Prévia'
    tema.salvar(pasta/'metadata.desktop', f'''[Desktop Entry]
Name={titulo}
X-KDE-PluginInfo-Name={pacote}
X-KDE-PluginInfo-Version=1.0
X-KDE-PluginInfo-License=MIT
''')
    tema.salvar(pasta/'metadata.json', json.dumps({
        'KPackageStructure':'KWin/Aurorae',
        'KPlugin':dict(Id=pacote, Name=titulo, Version='1.0', License='MIT')}))
    tema.salvar(pasta/(pacote+'rc'), f'''
[Layout]
TitleHeight=24
TitleEdgeLeft=10
TitleEdgeRight=10
TitleEdgeTop=5
TitleEdgeBottom=5
TitleEdgeTopMaximized=4
TitleEdgeBottomMaximized=4
TitleEdgeLeftMaximized=6
TitleEdgeRightMaximized=6
TitleBorderLeft=8
TitleBorderRight=8
BorderLeft=6
BorderRight=6
BorderBottom=6
PaddingLeft=16
PaddingRight=16
PaddingTop=16
PaddingBottom=16
ButtonWidth=24
ButtonHeight=24
ButtonSpacing=4
ButtonMarginTop=0
ExplicitButtonSpacer=4
ButtonMarginTopMaximized=0

[General]
TitleAlignment=Center
ActiveTextColor={tema.rgb(tema.TEXTO)}
InactiveTextColor={tema.rgb(tema.AUX)}
UseTextShadow=false
Shadow=true
Animation=0
''')
    tema.salvar(pasta/'decoration.svg', moldura(tema, ajustes['raio'], ajustes['sombra']))
    for nome in ICONES:
        tema.salvar(pasta/(nome+'.svg'), botao(nome,tema,ajustes['botao']))
