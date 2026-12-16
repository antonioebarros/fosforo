"""Miniatura local das opções do gerenciador."""
from PyQt5.QtCore import Qt, QRectF
from PyQt5.QtGui import QColor, QPainter, QPen, QPainterPath, QLinearGradient
from PyQt5.QtWidgets import QWidget
import tema as t


class Previa(QWidget):
    def __init__(self, pai):
        super().__init__(pai)
        self.setFixedHeight(pai.px(196))
        self.setAccessibleName('Prévia da janela e do painel')

    def paintEvent(self, _):
        a = self.parentWidget()
        v = a.valores()
        cor = t.CORES[a.nome]
        pasta = t.CORES[t.nome_pasta(a.nome,v)]
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.scale(a.u,a.u)
        w = self.width()/a.u
        font = self.font()
        font.setPixelSize(13)
        p.setFont(font)

        def caixa(x,y,l,h,r,fundo,borda=Qt.transparent):
            p.setPen(QPen(QColor(borda),1))
            p.setBrush(fundo if isinstance(fundo,QLinearGradient) else QColor(fundo))
            p.drawRoundedRect(QRectF(x,y,l,h),r,r)

        def texto(x,y,l,s):
            p.setPen(QColor(t.TEXTO))
            p.drawText(QRectF(x,y,l,22),Qt.AlignCenter,s)

        def vidro(chave):
            c = QColor(t.VIDRO if v[chave] else t.PAINEL)
            c.setAlphaF(1-v[chave]/100)
            return c

        fundo = QLinearGradient(0,0,w,196)
        fundo.setColorAt(0,QColor(t.sobre_fundo(cor,22)))
        fundo.setColorAt(.7,QColor(t.sobre_fundo(cor,48)))
        fundo.setColorAt(1,QColor(t.sobre_fundo(cor,15)))
        caixa(0,0,w,196,14,fundo)
        x = max(16,(w-336)/2)
        largura = w-2*x
        r = v['raio']
        for i in range(10,0,-1):
            caixa(x-i,15-i,largura+2*i,130+2*i,r+i,QColor(0,0,0,round(v['sombra']*.26)))
        caixa(x,12,largura,130,r,t.PAINEL,QColor(255,255,255,45))
        texto(x+12,18,66,'Arquivos')
        p.setPen(QPen(QColor(t.TEXTO),1.2))
        p.setBrush(Qt.NoBrush)
        b = v['botao']/2
        j = w-x-20
        for dy in (-b,b):
            p.drawLine(int(j-b),int(29-dy),int(j+b),int(29+dy))
        p.drawRect(QRectF(j-26-b,29-b,2*b,2*b))
        p.drawLine(int(j-52-b),31,int(j-52+b),31)
        caixa(x+6,46,largura-12,90,4,t.FUNDO)
        for i,label in enumerate(('Projetos','Fotos','Música') if largura>272 else ('Projetos','Fotos')):
            centro = x+largura*(i+.5)/(3 if largura>272 else 2)
            if not i:
                caixa(centro-42,52,84,78,8,t.sobre_fundo(cor,v['selecao']),t.sobre_fundo(cor,55))
            caixa(centro-21,65,18,13,3,QColor(pasta).darker(150))
            caixa(centro-21,69,42,27,3,QColor(pasta).darker(150))
            caixa(centro-22,73,44,24,3,pasta,QColor(255,255,255,64))
            texto(centro-40,101,80,label)
        if a.tabs.currentIndex()==2:
            # Simule a difusão do conteúdo atrás do menu sem capturar a tela.
            p.save()
            clip = QPainterPath()
            clip.addRoundedRect(QRectF(x+12,48,144,98),12,12)
            p.setClipPath(clip)
            p.fillRect(QRectF(x+12,48,144,98),QColor(t.sobre_fundo(cor,15)))
            from PyQt5.QtGui import QRadialGradient
            raio = 18+v["vidro"]*3
            for cx in (x+44,x+128):
                g = QRadialGradient(cx,87,raio)
                g.setColorAt(0,QColor(pasta))
                g.setColorAt(15/raio,QColor(pasta))
                g.setColorAt(1,QColor(t.sobre_fundo(cor,15)))
                p.setBrush(g)
                p.setPen(Qt.NoPen)
                p.drawEllipse(QRectF(cx-raio,87-raio,2*raio,2*raio))
            p.restore()
            caixa(x+12,48,144,98,12,vidro('menu'),QColor(255,255,255,55))
            texto(x+16,61,132,'Aplicativos')
            texto(x+16,96,132,'Configurações')
        caixa(12,157,w-24,29,10,vidro('painel'),QColor(255,255,255,42))
        for i,h in enumerate(t.BARRAS):
            caixa(26+i*4,171-h/2,2,h,1,cor)
        for i in (-1,0,1):
            caixa(w/2+i*26-7,164,14,14,4,cor if i==0 else '#85888E')
        texto(w-78,160,60,'09:41')
