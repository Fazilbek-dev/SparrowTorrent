[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · **Português** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [O‘zbekcha](README.uz.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

# Sparrow Torrent

Um cliente BitTorrent simples para Windows 10/11 (x64), feito com Python, libtorrent e PySide6. O programa fala 11 idiomas. Não precisa de permissões de administrador e só grava em `%APPDATA%\SparrowTorrent\` e em `HKCU`.

Autor: Fazilbek (Fazilbek-dev).

**Sobre o nome.** Antes da versão 0.4.0 o programa se chamava “Vorobey” (“pardal” em russo), e antes da 0.4.1 o arquivo dele se chamava `TorrentClient.exe` e as pastas, `TorrentClient`. Ao atualizar, o programa muda sozinho para a pasta nova, e seus downloads e configurações são mantidos. Só o instalador continua se chamando `TorrentClient-Setup-<versão>.exe`: as versões anteriores encontram a atualização por esse nome.

O que mudou em cada versão: [histórico de mudanças](docs/changelog/CHANGELOG.pt.md).

## Instalação

1. Baixe `TorrentClient-Setup-<versão>.exe` na página de [versões](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest) e execute.
2. Se o Windows mostrar “O Windows protegeu o computador”, clique em “Mais informações” e depois em “Executar assim mesmo”. Isso acontece porque o instalador não tem assinatura digital.
3. O programa é instalado em `%LOCALAPPDATA%\Programs\Sparrow Torrent`. No assistente você pode deixar marcada a caixa “Abrir arquivos .torrent e links magnet com este programa” e criar um atalho na área de trabalho.

O instalador fala o idioma do Windows: inglês, russo, espanhol, português do Brasil, francês, alemão, turco, ucraniano ou japonês. Com outros idiomas do Windows ele aparece em inglês.

**Desinstalação.** “Configurações” do Windows → “Aplicativos” → “Sparrow Torrent” → “Desinstalar”. Se o programa estiver aberto, ele pedirá para fechá-lo. O desinstalador pergunta se deve excluir as configurações e a lista de downloads. Os arquivos baixados nunca são excluídos, qualquer que seja a resposta.

## Atualização

- No programa: botão de engrenagem → “Verificar atualizações…”. Se houver uma versão nova, o programa mostra uma janela com as novidades. “Atualizar agora” baixa o instalador, confere a assinatura da versão e o checksum do instalador, instala a nova versão em silêncio e abre o programa de novo. Downloads e configurações são mantidos.
- Para verificar automaticamente, ative “Verificar atualizações automaticamente” em “Configurações → Geral”. Vem desativado. Quando ativado, a primeira verificação acontece um minuto depois de abrir o programa e depois uma vez por dia.
- O programa se conecta ao GitHub (`github.com` e `*.githubusercontent.com`, para onde os downloads são redirecionados; a API do GitHub não é usada) só quando você clica nesse botão ou com a caixa ativada. Antes de perguntar, ele baixa apenas o manifesto, a assinatura e a lista de mudanças dos arquivos da versão (alguns KB). O instalador não é baixado nem instalado sem a sua permissão.
- As novidades aparecem no idioma do programa (a partir da 0.4.0; a versão 0.3.x mostra em russo).
- A versão 0.1.0 não sabe se atualizar sozinha: uma vez, execute manualmente o novo instalador por cima da versão antiga (se o programa estiver aberto, o instalador vai oferecer fechá-lo). Depois disso, as atualizações chegam pelo programa.
- Na primeira instalação, o Windows pode mostrar “O Windows protegeu o computador” (SmartScreen), porque o instalador não é assinado com um certificado de editor. Clique em “Mais informações” e depois em “Executar assim mesmo”. As atualizações pelo programa são conferidas com uma assinatura de versão separada; o Windows não marca como “da internet” um arquivo que o próprio programa baixou, então essa janela normalmente não aparece ao atualizar.

## Idioma

Botão de engrenagem → “Configurações…” → “Aparência” → “Idioma”. São 11 idiomas, cada um escrito no próprio idioma, e “Igual ao Windows”: o programa usa o idioma do Windows ou, se não tiver esse idioma, o inglês. O novo idioma vale assim que você clica em “Salvar”, sem reiniciar.

Uma instalação nova começa com “Igual ao Windows”. Se você atualizou a partir da 0.3.x, o programa continua em russo até você escolher outro idioma.

Números, tamanhos e tempo seguem as regras do idioma: “0,12×” em português, “0.12×” em inglês, “Mo/s” em francês, “10分23秒” em chinês e japonês.

## Como usar

**Estados.** Cada cartão de torrent diz em palavras simples o que está acontecendo: baixando, compartilhando com outros, na fila, pausado, verificando, erro. Se um torrent parou, o cartão diz por quê e o que fazer.

**Velocidade e tempo.** A velocidade aparece em MB/s (bytes) e, ao lado, aproximadamente em Mbit/s (bits): os provedores de internet costumam contar em bits. O tempo restante mostra os segundos.

**Prioridade do torrent.** A prioridade não acelera nada: ela decide quais torrents baixam agora. Um torrent com prioridade “Alta” ganha uma vaga de download na hora. O mais baixo dos que estão baixando vai para “Na fila” e mostra “Vai continuar depois de ‘…’”. Torrents pausados não são afetados.

**Prioridade dos arquivos.** Na aba “Arquivos” cada arquivo tem “Alta”, “Normal”, “Baixa” ou “Não baixar”. Uma caixa desmarcada significa “Não baixar”.

**Compartilhar com amigos.** “Compartilhar…” na barra de ferramentas: escolha um arquivo ou uma pasta e copie o link para um amigo. O torrent não é anunciado em lugar nenhum, então só quem tem o link recebe os arquivos (abra-o no Sparrow Torrent). O seu computador precisa estar acessível: a porta do roteador é aberta por UPnP. Se o seu endereço mudar, copie o link de novo pelo menu do torrent. Remover o seu próprio compartilhamento não apaga os arquivos.

**Suspensão e desligamento.** Enquanto algo está baixando, o computador não entra em suspensão (dá para desligar isso em “Geral”). “Desligar o computador quando tudo for baixado” fica no menu da engrenagem e na bandeja, com contagem regressiva de 60 segundos e “Cancelar”.

**Categorias.** Filmes, música, programas e livros são baixados cada um para a sua pasta. O aplicativo sugere a categoria na janela de adicionar pelo conteúdo do torrent; dá para mudá-la ali mesmo ou no menu do torrent (o que já foi baixado é movido). A lista de categorias fica à esquerda; as suas próprias categorias e pastas ficam em “Configurações → Categorias”.

**Pasta para o que ainda está baixando.** “Configurações → Categorias → Enquanto baixa, manter os arquivos em uma pasta”: o que não terminou fica à parte, e o que terminou vai para a pasta da categoria.

**Pasta monitorada.** “Adicionar arquivos .torrent de uma pasta”: coloque um .torrent na pasta escolhida e ele é adicionado sozinho; o arquivo é renomeado para “.torrent.added”.

**Adicionar por link.** O botão “Por link” aceita um link magnet ou o endereço de um arquivo .torrent (http:// ou https://); você também pode arrastar um link do navegador. O arquivo é baixado pelo mesmo caminho dos torrents (com “Ocultar meu endereço”, pelo proxy ou só pela VPN). Em sites que exigem login, baixe o .torrent no navegador.

**Trazer torrents do qBittorrent e do uTorrent.** Menu da engrenagem → “Trazer de outro programa…” (na primeira abertura o aplicativo oferece isso sozinho, uma vez). Feche o programa antigo e marque os torrents: eles vêm com as pastas, a pausa, a escolha de arquivos e as categorias; os arquivos ficam onde estão. Do qBittorrent sem nova verificação, do uTorrent depois que os arquivos são verificados. No programa antigo nada muda.

**Modo silencioso.** A tartaruga na parte de baixo da janela liga limites de velocidade silenciosos (por padrão, 1 MB/s de download e 205 KB/s de envio) para que os torrents não atrapalhem quando você precisa da internet. Em “Configurações → Velocidade” você pode definir seus próprios limites e um horário por hora e dias da semana.

**Compartilhar até.** “Configurações → Geral”: sem limite, até eu compartilhar o mesmo tanto, 24 horas ou 7 dias, e depois pausar (“Compartilhamento concluído”) ou remover da lista (os arquivos ficam). Um torrent pode ter seu próprio valor no menu dele.

**Assistir durante o download.** No menu do torrent ou com o botão direito em um arquivo de vídeo na aba “Arquivos”. O arquivo é baixado em ordem; quando o começo está pronto, o botão “Assistir” o abre no seu player. Se o download for mais lento que a reprodução, o player vai esperar.

**Ocultar meu endereço.** “Configurações → Avançado”: “Não ocultar” (padrão), “Pela VPN” (os torrents funcionam só pela conexão escolhida; se ela some, são pausados, e quando volta, continuam) ou “Por um proxy SOCKS5” (a senha é guardada criptografada pelo Windows, há um botão “Verificar”). Se o proxy não deixa passar UDP, torrents sem trackers não encontram pares: para a velocidade total, use uma VPN ou “Não ocultar”.

**Programas em torrents.** Programas (`.exe`, `.msi`, `.bat`, atalhos `.lnk` e assim por diante) dentro de um torrent não são baixados por padrão: acima da lista de arquivos aparece uma barra com o botão “Baixar também”. Arquivos que se passam por outra coisa (por exemplo, `filme.mp4.exe`) aparecem em vermelho e só podem ser marcados à mão. Todo arquivo baixado recebe a marca de “veio da internet”, como os de um navegador, então o Windows pergunta antes de executar um programa.

**Enviado: 0,12× do que foi baixado.** É quanto você enviou aos outros em comparação com o que baixou: 0,12× significa que você enviou 12% do que baixou. Só importa em trackers privados, que exigem manter esse número alto. Em torrents públicos não influencia nada.

**Pasta separada.** Por padrão, cada torrent vai para a própria pasta dentro da escolhida, mesmo que tenha um só arquivo. Para desligar, desmarque “Colocar em uma pasta separada” na janela de adicionar (a escolha é lembrada) ou “Colocar cada torrent em sua própria pasta” em “Configurações → Geral”.

**O espaço livre** aparece na janela de adicionar e na barra de status.

**Erro de pasta.** Em um cartão de erro, o botão “Escolher outra pasta” não move nada: o torrent passa a procurar na pasta nova e verifica os arquivos de novo.

**Aparência.** Botão de engrenagem → “Configurações…” → “Aparência”: tema “Escuro”, “Claro” ou “Igual ao Windows”, cinco cores de destaque, texto “Normal” ou “Grande” e o idioma. A janela lembra o tamanho, a posição e o monitor. Na engrenagem também estão “Verificar atualizações…”, “Sobre” e “Sair”.

**Excluir arquivos.** Ao remover um torrent da lista, você também pode excluir os arquivos baixados: eles vão para a Lixeira. Se a unidade não tiver Lixeira, o programa pergunta de novo e o botão diz “Excluir permanentemente”.

## Trazer downloads de outro cliente

Do qBittorrent, do uTorrent e do BitTorrent, o mais fácil é trazer tudo de uma vez: menu da engrenagem → “Trazer de outro programa…”. De outros programas, manualmente:

1. Adicione ao Sparrow Torrent o mesmo arquivo `.torrent` ou link magnet.
2. Na janela de adicionar, escolha a pasta onde os arquivos baixados já estão.
3. O programa verifica esses arquivos sozinho (estado “Verificando”) e baixa só o que falta. Com um link magnet, a verificação começa quando chegam as informações do torrent.

“Verificar arquivos” no menu do torrent só é necessário se você colocou os arquivos na pasta depois de adicionar o torrent.

## Como conferir que o programa não usa a rede além do necessário

- O teste `tests/test_no_network.py` confere que o código não tem importações de rede proibidas (`socket`, `urllib`, `http`, `ssl`, `requests`, `QtNetwork` e outras). As exceções são `torrentclient/updater.py`: ele pode usar `urllib`, `ssl` e `http`, e o teste confere que todos os endereços nele levam só a `https://github.com/Fazilbek-dev/SparrowTorrent/`; e `torrentclient/link_fetch.py`: ele baixa um .torrent só de um link que você mesmo colou ou arrastou (“Por link”), pelo mesmo caminho dos torrents.
- O módulo `libtorrent` só é importado em `torrentclient/engine.py`.
- No modo “Por um proxy SOCKS5” o aplicativo se conecta ao proxy que você informou, para verificá-lo (`torrentclient/proxy_check.py` e `torrentclient/link_fetch.py` são os únicos módulos aos quais o teste permite usar `socket`).
- No “Monitor de Recursos” do Windows, aba “Rede”, devem aparecer apenas conexões com pares, trackers, DHT e o seu roteador. A verificação de atualizações aparece ali só depois de clicar em “Verificar atualizações…” ou com a verificação automática ativada, e só para o GitHub. Não há estatísticas.

## Como corrigir uma tradução

Todos os textos de um idioma ficam em um único arquivo, `torrentclient/i18n/<código>.py`. Os textos em português estão em [torrentclient/i18n/pt.py](torrentclient/i18n/pt.py).

1. Encontre o texto em `TEXTS` (as formas que dependem de um número ficam em `PLURALS`) e altere. Mantenha como estão os marcadores como `{name}` e as chaves `{{ }}`.
2. Rode os testes: `.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`. Eles pegam uma chave faltando, um marcador quebrado ou jargão técnico na tela principal.

Se não quiser mexer no código, abra uma issue no [GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) com o texto atual, onde você o viu e a sua correção.

## Para desenvolvedores

É preciso Python 3.13: a libtorrent não tem builds para 3.14.

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Executar a partir do código-fonte:

```powershell
.venv\Scripts\python -m torrentclient
```

Testes:

```powershell
.venv\Scripts\python -m pytest -q
```

Os testes rodam sem janelas: `tests/conftest.py` define `QT_QPA_PLATFORM=offscreen` por padrão. Para que as capturas de tela nesse modo mostrem o texto, defina `QT_QPA_FONTDIR=C:/Windows/Fonts`. `tools/demo.py` faz capturas das janelas.

### Organização do código

- `torrentclient/i18n/`: traduções. `__init__.py` guarda o idioma atual e as funções `t()` (texto por chave) e `tp()` (forma conforme o número); se faltar uma chave em um idioma, usa-se o inglês e depois o russo. Cada `<código>.py` é um idioma: `NAME`, `TEXTS`, `PLURALS`, `plural_index`, `NUMBERS` (separador decimal, unidades, tempo) e `FORBIDDEN` (jargão que não pode aparecer na tela principal). `plurals.py` tem as regras de plural comuns. A ordem de `LANGUAGES` é a ordem da lista nas configurações.
- `torrentclient/ui/`: a interface. `theme.py` (temas, cores de destaque, tamanho do texto), `icons.py` e `icons/` (ícones de linha recoloridos conforme o tema), `wording.py` (textos de estados e dicas em palavras simples), `formatting.py` (tamanhos, velocidade e tempo no idioma atual), `qt_translations.py` (botões padrão do Qt no idioma atual), `torrent_list.py` (modelo, filtro e desenho dos cartões), `sidebar.py` (filtros à esquerda), `status_bar.py` (barra de status), `window_geometry.py` (tamanho, posição e monitor), `torrent_actions.py` (ações do menu do torrent), `widgets.py` (widgets comuns).
- Fora da interface: `torrentclient/engine.py` (libtorrent), `torrentclient/disk.py` (espaço livre), `torrentclient/updater.py` (atualizações). Ferramentas: `tools/make_icon.py` (ícone), `tools/version_info.py` (propriedades do exe), `tools/release.py` (assinatura da versão e notas de mudanças).

### Como adicionar um idioma

1. Copie `torrentclient/i18n/en.py` para `torrentclient/i18n/<código>.py` e traduza: `NAME` (o nome do idioma nele mesmo), `TEXTS`, `PLURALS` com quantas formas o idioma precisar, `plural_index`, `NUMBERS` e `FORBIDDEN`.
2. Adicione o código a `LANGUAGES` em `torrentclient/i18n/__init__.py`. Se o Windows informar o idioma com um código incomum, confira `resolve_system()` no mesmo arquivo.
3. Testes: adicione o idioma a `tests/numbers_table.py` (`SPEC`, `PERCENT`, `ETA`) e a `NAMES`, `PLURAL_RULES` e, para um idioma em alfabeto latino, `LATIN_SCRIPT` em `tests/test_i18n_catalogs.py`. Para uma escrita sem espaços entre palavras, adicione-o a `SUBSTRING_LANGUAGES` em `torrentclient/ui/wording.py`.
4. Se o Inno Setup tiver um arquivo de mensagens para o idioma (`compiler:Languages\<Name>.isl`), adicione-o a `[Languages]` e `[CustomMessages]` em `installer/TorrentClient.iss` e a `INSTALLER_LANGUAGES` em `tests/test_build_files.py`. Caso contrário, o instalador fica em inglês para esse idioma.
5. Escreva `docs/changelog/CHANGELOG.<código>.md` com uma seção para a versão atual e `README.<código>.md`, e adicione o idioma à barra de idiomas de cada README (e a `README_BAR` em `tests/test_build_files.py`).
6. Rode todos os testes. O `build.ps1` inclui todos os dicionários sozinho. Os botões padrão do Qt são traduzidos se o PySide6 tiver `qtbase_<código>.qm`; senão, ficam em inglês.

### Build

```powershell
powershell -File build.ps1
```

O script monta a pasta do programa `dist\SparrowTorrent` com o PyInstaller (modo `--onedir`) e depois o instalador `dist\TorrentClient-Setup-<versão>.exe` com o Inno Setup. A versão vem de `torrentclient/__init__.py`.

Só a pasta do programa, sem instalador:

```powershell
powershell -File build.ps1 -NoInstaller
```

O instalador precisa do Inno Setup 6 (só para o build; os usuários não precisam dele). Instale de uma destas formas:

- `choco install innosetup` no PowerShell aberto como administrador;
- o instalador oficial de jrsoftware.org, opção “Install for me only”.

O `build.ps1` procura `ISCC.exe` no `PATH`, em `%LOCALAPPDATA%\Programs\Inno Setup 6`, em `C:\Program Files (x86)\Inno Setup 6` e em `C:\Program Files\Inno Setup 6`.

O ícone `torrentclient/ui/icon.ico` é gerado a partir de `docs/superpowers/specs/assets/vorobey/icon-source.png` com `.venv\Scripts\python.exe -m tools.make_icon` (tamanhos 16, 20, 24, 32, 40, 48, 64, 256). O `build.ps1` pega as propriedades do `SparrowTorrent.exe` (descrição e produto “Sparrow Torrent”) de `tools/version_info.py`.

### Publicar uma nova versão

1. Aumente `__version__` em `torrentclient/__init__.py`.
2. Acrescente uma seção `## <versão>` com as mudanças ao `CHANGELOG.md` (em russo) e a mesma seção a cada tradução `docs/changelog/CHANGELOG.<código>.md` (todos os idiomas do programa).
3. Faça commit de tudo: a pasta de trabalho precisa estar limpa.
4. Envie o commit ao GitHub: `git push`.
5. Execute:

```powershell
powershell -File build.ps1 -Release
```

O repositório no GitHub precisa ser público: com um privado, o programa recebe 404 e diz a todos “Você tem a versão mais recente”. O script se recusa a continuar se o repositório não for público, se o git tiver mudanças sem commit, se o commit atual não estiver no GitHub, se o `gh` não estiver autenticado, se a versão `v<versão>` já existir no GitHub ou se faltar a seção da versão no `CHANGELOG.md` ou em alguma tradução `docs/changelog/CHANGELOG.<código>.md`. Em seguida, ele monta o instalador, assina o manifesto `dist\update.json` (e `dist\update.json.sig`), escreve as notas de mudanças `dist\release-notes.md` (em russo, para a 0.3.x) e `dist\release-notes.<código>.md` em todos os idiomas (o programa mostra o arquivo do seu idioma), o texto da página da versão `dist\release-body.md` (inglês e russo completos, os outros idiomas em blocos recolhidos) e pergunta se deve publicar a versão (y/n). Só depois de `y` ele chama `gh release create`. É preciso ter o GitHub CLI instalado e autenticado (`gh auth login`) e a chave de versões.

Na primeira vez, crie a chave com `.venv\Scripts\python -m tools.release keygen`; a parte pública dela vai em `torrentclient/update_key.py`.

**Faça backup de `%USERPROFILE%\.torrentclient-release\release.key`.** Sem esse arquivo não dá para publicar uma atualização: os programas instalados só aceitam atualizações assinadas com essa chave. Nunca faça commit desse arquivo nem o passe para ninguém.
