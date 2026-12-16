# Fósforo para KDE Plasma 6

![Janela de Aparência em Gelo a 50%](previa-aparencia.png)

## Usar no Debian 13

O ambiente de desenvolvimento já tem os requisitos. Em outro Debian 13 com Plasma, instale os pacotes ausentes com `sudo apt install python3-pyqt5 libqt5svg5 libkf6service-bin plasma-workspace breeze kf6-breeze-icon-theme qdbus-qt6`.

No diretório do projeto, execute como usuário comum.

```sh
/usr/bin/python3 instalar.py
/usr/bin/python3 fosforo.py
```

A instalação registra o tema global, o estilo do Plasma, sete esquemas e o atalho **Fósforo — Aparência** no menu de aplicativos. Repita a instalação após editar o código. Para ver apenas a prévia, basta executar o segundo comando.

Escolha a cor com Tab e Espaço, ajuste o brilho com as setas e use **Aplicar ao Plasma** para atualizar o esquema de cores e o estilo do desktop. A prévia muda imediatamente. O brilho atua no reflexo superior de 1 px dos painéis e pop-ups e na luz da prévia. As preferências ficam em `~/.config/fosforo/aparencia.v1.json`. A janela continua funcionando em memória se a gravação falhar.

O tema global também aparece nas Configurações do Sistema e inclui o estilo de aplicativos Breeze. A aplicação pela janela Fósforo preserva o estilo de aplicativos atual. O gerenciador preserva o papel de parede e a disposição dos painéis. Para recuperar os ícones originais, selecione Breeze Dark nas configurações de ícones. Para voltar, selecione o esquema de cores e o estilo do Plasma anteriores nas Configurações do Sistema.

## Gerenciador

- **Aparência** permite escolher um dos sete destaques e ajustar a seleção entre 10% e 40%. Em **Cor das pastas**, escolha uma cor fixa ou **Seguir destaque** para que as pastas acompanhem a paleta sem escurecer junto com a seleção.
- **Janelas** permite escolher cantos de 0 a 16 px, intensidade da sombra e tamanho dos símbolos da barra de título. O KWin alterna entre Fosforo e FosforoAlt para recarregar os recursos.
- **Plasma** ajusta separadamente a transparência do painel e dos menus do Plasma, além do desfoque global do KWin. O painel em modo opaco tem prioridade. A miniatura em `previa.py` simula o vidro e a sombra.
- **Aplicar ao Plasma** aplica as três abas juntas. A seleção manual do tema global pelo KDE não executa as etapas extras de ícones e desfoque.

A variante local de ícones em `~/.local/share/icons/Fosforo<cor>` deriva as pastas de 16 a 96 px dos SVGs do Breeze Dark instalado e herda os demais ícones desse tema. Aplicativos com ícones próprios ou miniaturas personalizadas podem usar outras cores.

## Como funciona

- `tema.py` concentra paleta, preferências, geração dos esquemas a partir do Breeze Dark instalado e molduras SVG do Plasma. O Plasma escolhe variantes translúcidas ou sólidas conforme o compositor e a configuração do painel. O KWin controla o desfoque. Ao aplicar, o gerenciador ativa o efeito de desfoque e configura sua intensidade global.
- `fosforo.py` usa Qt 5 no processo independente de configuração e os utilitários do Plasma 6 para aplicar as mudanças. A prévia usa superfície sólida e luz estática. A aplicação alterna entre os identificadores `fosforo` e `fosforo-alt` para o Plasma recarregar os SVGs mesmo quando só o brilho muda. O segundo aparece como “Fósforo · Prévia”. A entrada global referencia a última geração.
- O esquema acompanha aplicativos que respeitam as cores do KDE. A geometria dos controles nativos, a tipografia dos outros aplicativos e as decorações de janela continuam sob controle dos respectivos estilos.
- `instalar.py` escreve em `~/.local/share` nos diretórios `fosforo`, `applications/org.fosforo.desktop`, `color-schemes/Fosforo*.colors`, `plasma/desktoptheme/fosforo` e `plasma/look-and-feel/org.fosforo.desktop`. Os caminhos respeitam XDG_DATA_HOME e XDG_CONFIG_HOME.

## Verificar

```sh
/usr/bin/python3 -m unittest -v
QT_SCALE_FACTOR=1.5 /usr/bin/python3 -m unittest -v
```

Os testes usam Qt fora da tela e diretórios temporários. Exercitam cor, brilho, teclado, janela estreita, persistência, falha de gravação, contraste de cores sólidas e geração dos recursos. Para avaliar o vidro no monitor, compare o painel e o calendário sobre papéis de parede claros e escuros, com o efeito de desfoque do KWin ligado e desligado. Confira também o modo opaco do painel e a seleção no Dolphin.

## Decoração de janelas

![Janela de teste no KWin X11](previa-janela.png)

O instalador registra a decoração Aurorae em `~/.local/share/aurorae/themes/Fosforo`. O tema global inclui essa decoração. Para ativá-la separadamente sem alterar o estilo do Plasma, execute `/usr/bin/python3 janelas.py`. O utilitário salva as quatro opções anteriores em `~/.config/fosforo/decoracao-anterior.json`. Para restaurá-las, execute `/usr/bin/python3 janelas.py --desfazer` no mesmo diretório. A escolha manual pelo KDE não cria essa cópia.

A moldura usa o compositor do KWin para exibir a sombra e os cantos de até 16 px. Mantenha o tamanho de borda **Normal** para reservar 6 px ao redor da área do aplicativo. As janelas maximizadas ficam retas. Aplicativos que desenham a própria barra de título ou dispensam a decoração do KWin podem manter os cantos originais. Não há efeito de recorte global instalado.

Por padrão, a seleção combina 25% da cor escolhida com o grafite da área de arquivos. O KDE usa uma cor sólida equivalente. Ao aplicar o Fósforo, o programa passa a usar o destaque do esquema em vez da substituição personalizada do KDE. A mudança vale para todos os aplicativos que seguem a paleta. O estilo de cada aplicativo determina se usa as cores de foco e de passagem do mouse.

## Backup e reinstalação

Clique em **Backup** para salvar um ZIP com o gerenciador, o gerador de temas, o instalador e as preferências exibidas. Escolha um volume que será preservado na formatação. O arquivo é uma cópia daquele momento. Gere outro depois de mudar ajustes que queira guardar.

No Debian 13 com Plasma 6, extraia o ZIP, abra a pasta Fosforo no Dolphin, pressione F4 e execute `sh reinstalar.sh` como usuário comum. O script verifica os pacotes necessários e usa o APT apenas para os ausentes. Depois clique em **Aplicar ao Plasma**. O arquivo LEIA-ME.txt dentro do pacote detalha a restauração.

## Símbolo no painel

Ao usar **Aplicar ao Plasma**, o gerenciador atualiza o ícone do atalho e os lançadores Kickoff e Kicker dos painéis com as cinco barras na cor de destaque. A instalação registra o atalho. A aplicação pelo gerenciador configura o painel, inclusive após restaurar o ZIP. Para voltar ao símbolo original do Kickoff, escolha o ícone padrão nas configurações do lançador. Uma nova aplicação pelo gerenciador volta a usar as barras.
