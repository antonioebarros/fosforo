#!/usr/bin/python3
import json
from pathlib import Path
import subprocess
import sys

from PyQt5.QtCore import Qt, QProcess
from PyQt5.QtGui import QIcon, QPixmap, QColor, QPainter, QRadialGradient, QFontDatabase
from PyQt5.QtWidgets import (QApplication, QWidget, QGridLayout, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QSlider, QScrollArea, QTabBar, QComboBox, QFileDialog)
from previa import Previa
import tema as t


def icone_janela(nome):
    imagem = QPixmap()
    imagem.loadFromData(t.simbolo(nome).encode(), 'SVG')
    return QIcon(imagem)


class Aparencia(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Fósforo — Aparência')
        self.nome, brilho = t.ler()
        self.process = QProcess(self)
        self.process.finished.connect(self.fim)
        self.process.errorOccurred.connect(self.erro)
        self.fila = []
        self.falha_salvar = False
        self.largura = 0
        self.u = max(1, self.fontMetrics().height()/20)
        px = self.px
        self.mono = QFontDatabase.systemFont(QFontDatabase.FixedFont)
        self.mono.setPixelSize(px(12))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(*[px(24)]*4)
        layout.setSpacing(px(12))
        marca = QLabel('▂ ▅ █ ▅ ▂   FÓSFORO')
        marca.setFont(self.mono)
        marca.setObjectName('led')
        topo = QHBoxLayout()
        topo.addWidget(marca)
        self.exportar = QPushButton('Backup')
        self.exportar.setAccessibleName('Exportar tema e preferências em ZIP')
        self.exportar.setToolTip('Criar uma cópia para reinstalar após a formatação')
        self.exportar.setStyleSheet('QPushButton {background:#34363B;color:#F5F3ED;padding:6px 10px;border:1px solid #63666B;border-radius:8px} QPushButton:hover,QPushButton:focus {border:2px solid white}')
        self.exportar.clicked.connect(self.criar_backup)
        topo.addWidget(self.exportar)
        layout.addLayout(topo)
        self.tabs = QTabBar()
        self.tabs.setDrawBase(False)
        self.tabs.setUsesScrollButtons(True)
        for pagina in ('Aparência','Janelas','Plasma'):
            self.tabs.addTab(pagina)
        layout.addWidget(self.tabs)
        self.previa = Previa(self)
        layout.addWidget(self.previa)
        inicio = layout.count()
        row = QHBoxLayout()
        self.row = row
        row.addWidget(QLabel('Cor de destaque'))
        self.valor = QLabel()
        self.valor.setFont(self.mono)
        row.addWidget(self.valor, alignment=Qt.AlignRight)
        layout.addLayout(row)
        self.grid = QGridLayout()
        self.grid.setSpacing(px(16))
        self.grid.setAlignment(Qt.AlignLeft)
        layout.addLayout(self.grid)
        # Cada amostra recebe Tab individualmente.
        self.botoes = []
        for n, c in t.CORES.items():
            b = QPushButton()
            b.setAccessibleName(n)
            b.setToolTip(n+' · '+c)
            b.setCheckable(True)
            b.setFixedSize(px(44), px(44))
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet(f'''QPushButton {{background:{c};color:{t.TINTA};
                border:2px solid rgba(255,255,255,60); border-radius:{px(22)}px; font-size:{px(22)}px;}}
                QPushButton:hover {{border:3px solid white}}
                QPushButton:checked {{border:3px solid {t.TINTA}}}''')
            self.botoes.append(b)
            b.clicked.connect(lambda _, name=n: self.escolher(name))
        self.organizar(3)
        for left, right in zip(self.botoes, self.botoes[1:]):
            QWidget.setTabOrder(left, right)
        layout.addSpacing(px(8))
        row = QHBoxLayout()
        row.addWidget(QLabel('Brilho ambiente'))
        self.pct = QLabel()
        self.pct.setFont(self.mono)
        row.addWidget(self.pct, alignment=Qt.AlignRight)
        layout.addLayout(row)
        self.slider = QSlider(Qt.Horizontal, self)
        QWidget.setTabOrder(self.botoes[-1], self.slider)
        self.slider.setRange(0, 100)
        self.slider.setAccessibleName('Brilho ambiente')
        self.slider.setValue(brilho)
        self.slider.valueChanged.connect(self.atualizar)
        layout.addWidget(self.slider)
        ajustes = t.opcoes()
        self.pastas = QComboBox()
        self.pastas.setAccessibleName('Cor das pastas')
        self.pastas.addItems([t.SEGUIR,*t.CORES])
        self.pastas.setCurrentText(ajustes['pasta'])
        self.pastas.currentTextChanged.connect(self.atualizar)
        self.pasta_label = QLabel('Cor das pastas')
        self.pasta_label.setBuddy(self.pastas)
        layout.addWidget(self.pasta_label)
        layout.addWidget(self.pastas)
        self.controles = {}
        self.paginas = [[],[],[]]

        def registrar(item):
            if item.widget():
                self.paginas[0].append(item.widget())
            elif item.layout():
                for i in range(item.layout().count()):
                    registrar(item.layout().itemAt(i))
        for i in range(inicio,layout.count()):
            registrar(layout.itemAt(i))
        for k,(nome, minimo, maximo, _, unidade) in t.AJUSTES.items():
            pagina = 0 if k=='selecao' else 1 if k in ('raio','sombra','botao') else 2
            rotulo = QLabel(nome)
            rotulo.setWordWrap(True)
            valor = QLabel()
            valor.setFont(self.mono)
            linha = QHBoxLayout()
            linha.addWidget(rotulo,1)
            linha.addWidget(valor)
            layout.addLayout(linha)
            controle = QSlider(Qt.Horizontal)
            controle.setAccessibleName(nome)
            controle.setRange(minimo,maximo)
            controle.setValue(ajustes[k])
            controle.valueChanged.connect(self.atualizar)
            self.controles[k] = controle,valor,unidade
            layout.addWidget(controle)
            self.paginas[pagina].extend([rotulo,valor,controle])
        for indice, texto in [(1, 'Os cantos se aplicam às janelas com decoração do KWin. Janelas maximizadas continuam retas.'),
                              (2, 'O desfoque afeta todo o KWin. Painéis configurados como opacos permanecem sólidos.')]:
            dica = QLabel(texto)
            dica.setWordWrap(True)
            dica.setObjectName('dica')
            layout.addWidget(dica)
            self.paginas[indice].append(dica)
        self.tabs.currentChanged.connect(self.pagina)
        self.pagina(0)
        layout.addStretch()
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setMinimumHeight(px(44))
        layout.addWidget(self.status)
        self.apply = QPushButton('Aplicar ao Plasma')
        self.apply.clicked.connect(self.aplicar)
        self.apply.setCursor(Qt.PointingHandCursor)
        layout.addWidget(self.apply)
        QApplication.instance().focusChanged.connect(self.update)
        self.atualizar(False)

    def pagina(self, indice):
        for i, widgets in enumerate(self.paginas):
            for w in widgets:
                w.setVisible(i==indice)
        self.previa.update()

    def valores(self):
        return dict(pasta=self.pastas.currentText(), **{
            k:controle.value() for k,(controle,_,_) in self.controles.items()})

    def px(self, v):
        return round(v*self.u)

    def organizar(self, cols):
        if cols == self.largura:
            return
        self.largura = cols
        for i, b in enumerate(self.botoes):
            self.grid.addWidget(b, i//cols, i%cols)

    def adaptar(self, width):
        self.row.setDirection(QHBoxLayout.TopToBottom if width < self.px(400) else QHBoxLayout.LeftToRight)
        self.organizar(max(1, min(7, (width-self.px(32))//self.px(60))))

    def escolher(self, nome):
        self.nome = nome
        self.atualizar()

    def mensagem(self, texto, erro=False):
        self.status.setStyleSheet('color:'+ (t.ERRO if erro else t.AUX))
        self.status.setText(texto)

    def atualizar(self, salvar=True):
        c = t.CORES[self.nome]
        v = self.slider.value()
        for controle,valor,unidade in self.controles.values():
            valor.setText(str(controle.value())+unidade)
        self.previa.update()
        self.pct.setText(f'{v}%')
        self.valor.setText(self.nome+' · '+c)
        for n, b in zip(t.CORES, self.botoes):
            b.setChecked(n == self.nome)
            b.setText('✓' if b.isChecked() else '')
        px = self.px
        self.setStyleSheet(f'''
        QLabel {{color:{t.TEXTO}}}
        QTabBar::tab {{background:{t.FUNDO}; color:{t.AUX}; padding:9px 8px; border-radius:8px}}
        QTabBar::tab:selected {{color:{c}; background:#393B40}}
        QTabBar::tab:hover {{color:white}}
        QComboBox,QComboBox QAbstractItemView {{color:{t.TEXTO};background:{t.FUNDO};
          border:1px solid #66686B; border-radius:8px; padding:7px;selection-background-color:#44464B}}
        QComboBox:focus {{border:2px solid {c}}}
        #led {{color:{c}}}
        #dica {{color:{t.AUX};padding-top:12px}}
        QSlider {{min-height:{px(28)}px}}
        QSlider::groove:horizontal {{height:6px;background:#747579;border-radius:3px}}
        QSlider::sub-page:horizontal {{background:{c};border-radius:3px}}
        QSlider::handle:horizontal {{background:{c};width:20px;margin:-8px 0;
          border:1px solid {t.TINTA};border-radius:11px}}
        QPushButton {{color:{t.TINTA};font-weight:600;padding:12px 0;
          background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {QColor(c).lighter(110).name()},stop:1 {c});
          border-radius:9px;border-bottom:3px solid {QColor(c).darker(125).name()}}}
        QPushButton:hover {{background:{QColor(c).lighter(112).name()}}}
        QPushButton:pressed {{padding-top:13px;padding-bottom:11px}}
        ''')
        self.mensagem('Prévia local · Preferências salvas automaticamente.')
        if salvar is not False:
            try:
                t.salvar(t.PREF, json.dumps(dict(cor=self.nome, brilho=v, **self.valores())))
                self.falha_salvar = False
            except OSError:
                self.falha_salvar = True
                self.mensagem('⚠ Falha ao salvar. Verifique as permissões de '+str(t.PREF.parent), True)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(t.FUNDO))
        r = self.rect().adjusted(4,4,-4,-4)
        p.setBrush(QColor(t.PAINEL))
        p.setPen(QColor(255,255,255,34))
        p.drawRoundedRect(r,20,20)
        c = QColor(t.CORES[self.nome])
        if self.slider.value():
            g = QRadialGradient(self.width()*.95, 4, self.width()*.54)
            glow = QColor(c)
            glow.setAlphaF(.24*self.slider.value()/50)
            g.setColorAt(0,glow)
            glow.setAlpha(0)
            g.setColorAt(1,glow)
            p.setBrush(g)
            p.drawRoundedRect(r,20,20)
        for b in self.botoes+[self.slider,self.apply]+[v[0] for v in self.controles.values()]:
            if b.isHidden():
                continue
            if b.hasFocus() or b in self.botoes and b.isChecked():
                focus = b.hasFocus()
                pen = p.pen()
                pen.setWidth(2 if focus else 1)
                pen.setColor(c if focus else QColor(t.AUX))
                p.setPen(pen)
                p.setBrush(Qt.NoBrush)
                d = 5 if focus else 2
                radius = b.width()/2+d if b in self.botoes else 11
                p.drawRoundedRect(b.geometry().adjusted(-d,-d,d,d),radius,radius)

    def criar_backup(self):
        import backup
        dialogo = QFileDialog(self,'Guardar em outro disco ou pendrive')
        dialogo.setAcceptMode(QFileDialog.AcceptSave)
        dialogo.setNameFilter('Pacote de reinstalação (*.zip)')
        dialogo.setDefaultSuffix('zip')
        dialogo.selectFile('Fosforo-Debian13.zip')
        if not dialogo.exec():
            return
        try:
            backup.exportar(dialogo.selectedFiles()[0],
                            dict(cor=self.nome, brilho=self.slider.value(), **self.valores()))
            self.mensagem('✓ ZIP verificado. Guarde uma cópia fora do disco que será formatado.')
        except OSError as exc:
            self.mensagem('⚠ Não foi possível gravar o ZIP. Verifique o destino. '+str(exc), True)

    def aplicar(self):
        try:
            atual = subprocess.check_output(['kreadconfig6','--file','plasmarc','--group',
                'Theme','--key','name'], text=True, timeout=3).strip()
            estilo = 'fosforo-alt' if atual == 'fosforo' else 'fosforo'
            ajustes = self.valores()
            icones = t.gerar_icones(t.nome_pasta(self.nome, ajustes))
            t.gerar(self.nome, self.slider.value(), estilo, ajustes)
        except (OSError, subprocess.SubprocessError) as exc:
            self.mensagem('⚠ Verifique a instalação e as permissões. '+str(exc), True)
            return
        self.fila = [('plasma-apply-colorscheme','-a','transparent'),
                     ('kwriteconfig6','--file','kdeglobals','--group','General','--key','AccentColor','--delete'),
                     ('plasma-apply-colorscheme','Fosforo'+self.nome),
                     ('plasma-apply-desktoptheme',estilo),
                     (t.aplicador_icones(),icones),
                     (sys.executable,str(Path(__file__).with_name('janelas.py')),'--gerenciador',
                      json.dumps(ajustes)),
                     ('marca',),
                     ('kbuildsycoca6',)]
        for w in [self.apply,self.tabs,*sum(self.paginas,[])]:
            w.setEnabled(False)
        self.mensagem('Aplicando…')
        self.proximo()

    def proximo(self):
        if self.fila:
            cmd, *args = self.fila.pop(0)
            if cmd == 'marca':
                try:
                    icone = t.instalar_marca(self.nome)
                except OSError as exc:
                    self.encerrar('⚠ Falha ao gravar o ícone. '+str(exc), True)
                    return
                self.window().setWindowIcon(icone_janela(self.nome))
                cmd = 'qdbus6'
                args = ['org.kde.plasmashell','/PlasmaShell','org.kde.PlasmaShell.evaluateScript',
                        t.script_lancador(icone)]
            self.process.start(cmd,args)
        else:
            if self.falha_salvar:
                self.encerrar('⚠ Tema aplicado, mas sem salvar. Verifique as permissões da configuração.', True)
            else:
                self.encerrar('✓ Tema aplicado ao Plasma.')

    def fim(self, code, status):
        if code or status:
            self.erro()
        else:
            self.proximo()

    def erro(self, *_):
        self.encerrar('⚠ Falha em '+self.process.program()+'. Verifique a sessão do Plasma e tente novamente.', True)

    def encerrar(self, texto, erro=False):
        for w in [self.apply,self.tabs,*sum(self.paginas,[])]:
            w.setEnabled(True)
        self.mensagem(texto, erro)


class Janela(QScrollArea):
    def closeEvent(self, event):
        if self.widget().process.state() != QProcess.NotRunning:
            event.ignore()
        else:
            super().closeEvent(event)

    def resizeEvent(self, event):
        if self.widget():
            self.widget().adaptar(self.viewport().width())
        super().resizeEvent(event)


def janela():
    app = QApplication.instance()
    app.setStyle('Fusion')
    font = app.font()
    font.setPointSizeF(max(11.25, font.pointSizeF()))
    app.setFont(font)
    win = Janela()
    win.setWindowTitle('Fósforo — Aparência')
    win.setFrameShape(QScrollArea.NoFrame)
    win.setWidgetResizable(True)
    a = Aparencia()
    win.setWidget(a)
    win.setWindowIcon(icone_janela(a.nome))
    app.setDesktopFileName("org.fosforo")
    win.resize(a.px(520),a.px(768))
    return win


if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = janela()
    win.show()
    sys.exit(app.exec())
