import os
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PyQt5.QtTest import QTest
from fosforo import QApplication, Qt, janela, t


def luminancia(c):
    def linear(v):
        return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return sum(w*linear(int(v)/255) for w, v in zip((.2126,.7152,.0722), t.rgb(c).split(',')))


def contraste(a,b):
    x,y = sorted((luminancia(a), luminancia(b)))
    return (y+.05)/(x+.05)


class Teste(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication([])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr,t,'DATA',t.DATA)
        self.addCleanup(setattr,t,'PREF',t.PREF)
        t.DATA = Path(tmp.name)
        t.PREF = t.DATA/'preferencias'
        self.win = janela()
        self.addCleanup(self.win.close)
        self.win.show()
        self.app.processEvents()
        self.a = self.win.widget()

    def test_cores(self):
        self.assertEqual(t.ler(), ('Menta',50))
        for n,b in zip(t.CORES,self.a.botoes):
            b.setFocus()
            QTest.keyClick(b,Qt.Key_Space)
            self.assertTrue(b.isChecked())
            self.assertEqual(sum(w.isChecked() for w in self.a.botoes),1)
            for v in (0,50,100):
                self.a.slider.setValue(v)
                self.assertEqual(t.ler(),(n,v))
                self.assertEqual(self.a.pct.text(),f'{v}%')
                self.assertIn(t.CORES[n],self.a.styleSheet())
                for solid in (True,False):
                    svg = t.moldura(t.CORES[n],v,solid)
                    ElementTree.fromstring(svg)
                    self.assertEqual(svg.count(t.CORES[n]), int(bool(v)))
                    if v:
                        self.assertIn(f'fill-opacity="{.16*v/50}"',svg)
                self.win.grab()
        self.a.slider.setFocus()
        QTest.keyClick(self.a.slider,Qt.Key_Left)
        self.assertEqual(t.ler(),('Prata',99))

    def test_restaurar(self):
        self.a.escolher('Lavanda')
        self.a.slider.setValue(35)
        self.win.close()
        w = janela()
        self.assertEqual((w.widget().nome,w.widget().slider.value()),('Lavanda',35))
        w.close()
        t.PREF.write_text('{"cor":"Rosa","brilho":true}')
        self.assertEqual(t.ler(),('Menta',50))
        t.PREF = t.DATA
        self.a.escolher('Gelo')
        self.assertEqual(self.a.nome,'Gelo')
        self.assertIn('Falha',self.a.status.text())

    def test_estreita(self):
        self.win.resize(320,580)
        QTest.qWait(30)
        self.assertLess(self.a.largura,7)
        self.assertEqual(self.win.horizontalScrollBar().maximum(),0)
        self.a.botoes[0].setFocus()
        QTest.keyClick(self.a.botoes[0],Qt.Key_Tab)
        self.assertTrue(self.a.botoes[1].hasFocus())

    def test_pacote(self):
        t.gerar('Prata',0)
        for n,c in t.CORES.items():
            self.assertIn('DecorationFocus='+t.rgb(c),(t.DATA/f'color-schemes/Fosforo{n}.colors').read_text())
            self.assertGreater(contraste(c,t.TINTA),4.5)
            self.assertGreater(contraste(c,t.PAINEL),3)
        for c in (t.TEXTO,t.AUX,t.ERRO):
            self.assertGreater(contraste(c,t.PAINEL),4.5)
        self.assertGreater(contraste('#747579',t.PAINEL),3)
    def test_moldura_isolada(self):
        import subprocess
        from PyQt5.QtGui import QImage
        root = ElementTree.fromstring(t.moldura(t.CORES['Gelo'],50,False))
        self.assertIsNotNone(root.find(".//*[@id='hint-stretch-borders']"))
        # Simula a extração dos IDs pelo Plasma, descartando os ancestrais.
        for prefix in ('','mask-'):
            frame = ElementTree.Element(root.tag,
                                        width='96', height='96', viewBox=f'{96 if prefix else 0} 0 96 96')
            for part in ('center','top','right','bottom','left','topleft','topright','bottomleft','bottomright'):
                frame.append(root.find(f".//*[@id='{prefix}{part}']"))
            svg, png = t.DATA/'frame.svg', t.DATA/'frame.png'
            ElementTree.register_namespace('', 'http://www.w3.org/2000/svg')
            ElementTree.ElementTree(frame).write(svg)
            subprocess.run(['ksvgtopng','96','96',svg,png],check=True)
            img = QImage(str(png))
            self.assertFalse(img.isNull())
            for x in (0,95):
                for y in (0,95):
                    self.assertEqual(img.pixelColor(x,y).alpha(),0)
            for y in range(20):
                for edge in ((img.pixel(x,y) for x in range(20,76)),
                             (img.pixel(95-y,x) for x in range(20,76)),
                             (img.pixel(x,95-y) for x in range(20,76)),
                             (img.pixel(y,x) for x in range(20,76))):
                    self.assertEqual(len(set(edge)),1)
                self.assertGreater(img.pixelColor(48,y).alpha(),200)
                self.assertGreater(img.pixelColor(y,48).alpha(),200)
                if y >= 1:
                    for point in ((48,y),(48,95-y),(y,48),(95-y,48)):
                        self.assertEqual(img.pixel(*point), img.pixel(48,48))

    def test_decoracao(self):
        import configparser
        import decoracao
        t.gerar('Gelo', 50)
        pasta = t.DATA/'aurorae/themes/Fosforo'
        cfg = configparser.ConfigParser()
        cfg.read(pasta/'Fosfororc')
        for lado in ('Left','Right','Bottom'):
            self.assertEqual(cfg.getint('Layout','Border'+lado),6)
        for lado in ('Left','Right','Bottom','Top'):
            self.assertEqual(cfg.getint('Layout','Padding'+lado),16)
        self.assertEqual(cfg.get('General','ActiveTextColor'), t.rgb(t.TEXTO))
        svg = ElementTree.parse(pasta/'decoration.svg')
        for prefix in ('decoration','decoration-inactive'):
            for parte in ('top','right','bottom','left','topleft','topright','bottomleft','bottomright','center'):
                self.assertIsNotNone(svg.find(f".//*[@id='{prefix}-{parte}']"))
        for nome in decoracao.ICONES:
            botao = ElementTree.parse(pasta/(nome+'.svg'))
            for estado in ('active','inactive','pressed','hover'):
                self.assertIsNotNone(botao.find(f".//*[@id='{estado}-center']"))

    def test_botoes_compactos(self):
        import decoracao
        for nome in ('minimize','maximize','restore','close'):
            svg = ElementTree.fromstring(decoracao.botao(nome,t))
            for estado in svg:
                fundo, icone = estado[0]
                self.assertEqual((fundo.get('width'),fundo.get('height')),('24','24'))
                self.assertEqual(icone.get('stroke-width'),'1.2')
                vermelho = nome == 'close' and estado.get('id').startswith('hover')
                self.assertEqual(icone.get('stroke') == t.ERRO, vermelho)

    def test_selecao(self):
        import configparser
        for nome, cor in t.CORES.items():
            cfg = configparser.ConfigParser()
            cfg.read_string(t.esquema(nome))
            sel = cfg['Colors:Selection']
            bg = t.sobre_fundo(cor, 25)
            self.assertEqual(sel['BackgroundNormal'], t.rgb(bg))
            self.assertEqual(sel['ForegroundNormal'], t.rgb(t.TEXTO))
            self.assertEqual(sel['DecorationFocus'], t.rgb(t.sobre_fundo(cor, 55)))
            self.assertEqual(cfg['Colors:View']['DecorationHover'], t.rgb(t.sobre_fundo(cor, 10)))
            self.assertGreaterEqual(contraste(t.TEXTO,bg),4.5)
        self.assertEqual(t.sobre_fundo(t.CORES['Gelo'],25),'#32424E')

    def test_gerenciador(self):
        self.a.pastas.setCurrentText('Lavanda')
        self.a.escolher('Gelo')
        for k,(controle,_,_) in self.a.controles.items():
            controle.setValue(12 if k=='raio' else controle.minimum())
        self.assertEqual(t.opcoes(),self.a.valores())
        for i in range(3):
            self.a.tabs.setCurrentIndex(i)
            self.win.resize(320,590)
            QTest.qWait(30)
            self.assertEqual(self.win.horizontalScrollBar().maximum(),0)
            self.assertTrue(all(w.isVisible() for w in self.a.paginas[i]))
            self.win.grab()
        t.gerar(*t.ler())
        svg = (t.DATA/'aurorae/themes/Fosforo/decoration.svg').read_text()
        self.assertIn('A12 12',svg)
        self.assertNotIn('stop-opacity=".36"',svg)
        self.assertIn('scale(0.875)',(t.DATA/'aurorae/themes/Fosforo/close.svg').read_text())
        for n in t.CORES.values():
            self.assertGreaterEqual(contraste(t.TEXTO,t.sobre_fundo(n,40)),4.5)

    def test_icone_independente(self):
        nome = t.gerar_icones(t.nome_pasta('Gelo',{'pasta':'Mel'}))
        pasta = t.DATA/'icons'/nome
        self.assertIn('Inherits=breeze-dark',(pasta/'index.theme').read_text())
        for tamanho in (32,48,64,96):
            for icone in ('folder','folder-documents','folder-music'):
                svg = (pasta/f'places/{tamanho}/{icone}.svg').read_text()
                ElementTree.fromstring(svg)
                self.assertIn(t.CORES['Mel'],svg)
                self.assertNotIn('current-color-scheme',svg)
        self.assertEqual(t.nome_pasta('Gelo',{'pasta':t.SEGUIR}),'Gelo')

    def test_restauracao_zip(self):
        import backup
        import subprocess
        import zipfile
        pacote = t.DATA/'tema.zip'
        opcoes = dict(cor='Mel', brilho=53, **t.opcoes())
        backup.exportar(pacote,opcoes)
        with zipfile.ZipFile(pacote) as z:
            self.assertIsNone(z.testzip())
            z.extractall(t.DATA)
        config = t.DATA/'config'
        dados = t.DATA/'local'
        env = dict(os.environ, XDG_CONFIG_HOME=str(config), XDG_DATA_HOME=str(dados))
        cmd = ['/usr/bin/python3',str(t.DATA/'Fosforo/instalar.py')]
        subprocess.run(cmd,env=env,check=True,capture_output=True)
        import json
        prefs = config/'fosforo/aparencia.v1.json'
        self.assertEqual(json.loads(prefs.read_text()),opcoes)
        for f in backup.ARQUIVOS:
            self.assertTrue((dados/'fosforo'/f).is_file())
        prefs.write_text('{"cor":"Gelo","brilho":10}')
        subprocess.run(cmd,env=env,check=True,capture_output=True)
        self.assertEqual(json.loads(prefs.read_text())['cor'],'Gelo')

    def test_pasta_comum(self):
        raiz = t.DATA/'icons'/t.gerar_icones('Mel')
        for tamanho in (16,22,24,32,48,64,96):
            pasta = raiz/f'places/{tamanho}/folder.svg'
            mime = raiz/f'mimetypes/{tamanho}/inode-directory.svg'
            self.assertEqual(mime.read_bytes(),pasta.read_bytes())
            self.assertIn(t.CORES['Mel'],mime.read_text())
            self.assertIn(f'mimetypes/{tamanho}',(raiz/'index.theme').read_text())

    def test_marca(self):
        from fosforo import icone_janela
        for nome, cor in t.CORES.items():
            identificador = t.instalar_marca(nome)
            arq = t.DATA/'icons/hicolor/scalable/apps'/(identificador+'.svg')
            svg = ElementTree.parse(arq).getroot()
            self.assertEqual(svg.get('fill'),cor)
            self.assertEqual(tuple(int(r.get('height')) for r in svg),t.BARRAS)
            self.assertIn('Icon='+identificador+'\n',(t.DATA/'applications/org.fosforo.desktop').read_text())
            imagem = icone_janela(nome).pixmap(48,48).toImage()
            self.assertFalse(imagem.isNull())
            self.assertEqual(imagem.pixelColor(imagem.width()//2,imagem.height()//2).name(),cor.lower())
