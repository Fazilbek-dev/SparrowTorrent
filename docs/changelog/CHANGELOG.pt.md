# Registro de alterações

## 0.6.4

Os últimos detalhes pendentes depois da 0.6.1–0.6.3.

- A pasta monitorada só pega um .torrent depois que ele foi totalmente copiado, em vez de marcar como danificado um arquivo copiado pela metade. Ela pode ser a mesma pasta dos seus downloads: um .torrent salvo pelo navegador é adicionado sozinho, mas um .torrent dentro dos seus próprios downloads não. Se a pasta for desconectada, isso vai para o registro. A configuração se chama “Adicionar arquivos .torrent de uma pasta”.
- Os nomes padrão das categorias seguem o idioma, e as pastas delas não mudam mais: depois de trocar o idioma, “Filmes” leva à mesma pasta de antes. As categorias que você renomeou continuam como estão.
- A dica depois de uma movimentação que falhou diz como repetir nesse caso: pelo item de menu “Mover para a pasta de destino” ou escolhendo a categoria mais uma vez.
- Na janela de importação, “Verificar novamente” não desmarca mais as suas caixas.
- Um torrent iniciado à força no uTorrent chega em execução. Um torrent incompleto do qBittorrent com gerenciamento automático sabe para onde ir quando terminar.

## 0.6.3

Acabamento depois de 0.6.1 e 0.6.2: mensagens claras e pequenas correções.

- Os erros ao baixar por link e ao mover arquivos agora aparecem no idioma do aplicativo: “o site respondeu com o erro 404”, “o arquivo é grande demais”, “já há arquivos com os mesmos nomes na pasta”, “o disco está cheio” e outros.
- Se a mudança de um torrent concluído para fora da pasta temporária falhou, dá para tentar de novo: “Mover para a pasta de destino” no menu do torrent.
- Um link magnet na pasta temporária não vai mais para a pasta de destino cedo demais, só quando terminar de baixar. Se não foi encontrada categoria para ele, o que ficou pronto vai para a pasta que a janela de adicionar mostrava.
- A janela de adicionar lembra apenas a pasta que você mesmo escolheu: a pasta de uma categoria não é mais sugerida para “Sem categoria”.
- A janela de adicionar por link mostra o nome do torrent e o site, e não um nome de arquivo interno.
- A busca pelo qBittorrent e pelo uTorrent acontece em segundo plano: a janela não trava, mesmo que as pastas do programa antigo estejam em um disco desconectado. O resumo diz com franqueza quando nada novo foi trazido.
- Um torrent trazido do uTorrent e pausado ou retomado durante a verificação não pausa mais sozinho.
- Os links magnet do qBittorrent seguem a configuração “Colocar em uma pasta separada”.

## 0.6.2

Traga seus torrents de outros programas: do qBittorrent e do uTorrent de uma vez, sem baixar nada de novo. E adicione um .torrent só colando o link dele.

- “Trazer de outro programa…” no menu da engrenagem: o programa encontra os torrents do qBittorrent, do uTorrent e do BitTorrent neste computador e os mostra em uma lista com caixas de seleção. Os arquivos ficam onde estão; pastas, pausa, escolha de arquivos e categorias vêm junto com os torrents. Os torrents do qBittorrent ficam prontos na hora, sem nova verificação; os do uTorrent, depois que os arquivos são verificados.
- Feche o programa antigo antes de trazer os torrents: o Sparrow Torrent pede isso por conta própria. Nada nos dados dele é alterado ou apagado — remova os torrents de lá você mesmo quando conferir que está tudo no lugar.
- Na primeira abertura, o Sparrow Torrent pergunta uma vez se deve trazer os torrents encontrados. Se você recusar, ele não pergunta mais; o item do menu continua lá.
- “Compartilhar até…” conta a partir do momento em que o torrent é trazido: torrents que já compartilharam muito no programa antigo não param de imediato.
- O botão “Por link” (antes “Link magnet”) aceita tanto um link magnet quanto o endereço de um arquivo .torrent (http:// ou https://). Você também pode arrastar um link do navegador para a janela. O programa baixa só esse arquivo, e pelo mesmo caminho dos torrents: com “Ocultar meu endereço”, pelo proxy ou só pela VPN.
- Sites que exigem login, quando abertos por link sem login, devolvem a página de login em vez do torrent, e o programa avisa isso. Baixe esse .torrent no navegador e abra com um clique duplo.

## 0.6.1

Ordem nos seus arquivos: filmes, música, programas e livros vão sozinhos para as suas pastas.

- Categorias: “Filmes”, “Música”, “Programas”, “Livros” e “Outros”, cada uma com a sua pasta dentro da pasta de downloads. Na janela de adicionar, o aplicativo sugere uma categoria pelo conteúdo do torrent (conforme os arquivos que ocupam mais espaço), e os arquivos são baixados direto para a pasta dela. Você pode mudar a sugestão ou escolher a pasta manualmente: aí o torrent é baixado para lá.
- O conteúdo de um link magnet ainda não é conhecido, por isso o padrão é “Decidir automaticamente”: a categoria é escolhida quando chegam os dados do torrent.
- As categorias ficam à esquerda, abaixo dos filtros, com o número de torrents. Você pode mudar a categoria de um torrent no menu dele: os arquivos baixados vão para a pasta da nova categoria. Se lá já houver arquivos com os mesmos nomes, o aplicativo não mexe neles e avisa que não foi possível mover.
- As suas próprias categorias, com nomes e pastas, ficam em “Configurações → Categorias”.
- “Enquanto baixa, manter os arquivos em uma pasta”: o que ainda não terminou fica em uma pasta separada, e o aplicativo move o que terminou para a pasta da categoria.
- “Adicionar arquivos .torrent de uma pasta”: um .torrent novo que aparece na pasta escolhida é adicionado sozinho, sem janela, com a categoria sugerida. O arquivo adicionado é renomeado para “.torrent.added” para não ser adicionado duas vezes.

## 0.6.0

Você pode compartilhar seus arquivos com amigos de forma que só quem tem o link consiga pegá-los. E o computador não entra mais em suspensão no meio de um download e pode se desligar sozinho quando tudo for baixado.

- “Compartilhar…” na barra de ferramentas e no menu da engrenagem: escolha um arquivo ou uma pasta, o aplicativo cria um torrent com eles, começa a compartilhar e dá um link para um amigo. Esse torrent não é anunciado em lugar nenhum: nem na busca de pares, nem para os trackers, nem na rede doméstica. Por isso só quem recebeu o link consegue encontrar e baixar os arquivos. O amigo abre o link no Sparrow Torrent e se conecta diretamente a você.
- Para o amigo se conectar, o seu computador precisa estar acessível pela internet: em geral isso é o redirecionamento de porta no roteador (UPnP), que vem ligado por padrão. A janela “Compartilhar com amigos” mostra se foi possível abrir a porta. Se o provedor mudar o seu endereço, copie o link de novo: “Copiar link para um amigo” no menu do torrent. No modo “Por um proxy” não é possível compartilhar.
- Remover o seu próprio compartilhamento não apaga os seus arquivos: eles são os originais.
- “Não deixar o computador entrar em suspensão durante os downloads” em “Configurações → Geral”, ligado por padrão. Compartilhamento e torrents pausados não impedem a suspensão.
- “Desligar o computador quando tudo for baixado” no menu da engrenagem e na bandeja. Quando tudo termina, aparece uma janela com contagem regressiva de 60 segundos e o botão “Cancelar”. Torrents pausados porque a VPN caiu atrasam o desligamento.
- Quando um link magnet tem só uma fonte, o aplicativo se reconecta a ela após 10 segundos, e não após um minuto.

## 0.5.2

Os torrents atrapalham menos: um modo silencioso para quando você precisa da internet, compartilhamento pelo tempo que você decidir, e dá para assistir a um filme sem esperar o fim do download.

- Modo silencioso: uma tartaruga na parte de baixo da janela, ao lado das velocidades. Enquanto ela está ligada, valem os limites silenciosos (por padrão, 1 MB/s de download e 205 KB/s de envio). Em “Configurações → Velocidade” você pode mudá-los e ligar um horário: hora e dias da semana, por exemplo dias úteis das 9 às 18. Um clique na tartaruga vale até a próxima mudança do horário.
- “Compartilhar até…” em “Configurações → Geral”: sem limite (como antes), até eu compartilhar o mesmo tanto, 24 horas ou 7 dias. Depois o torrent é pausado com “Compartilhamento concluído” ou removido da lista; os arquivos ficam. Um torrent específico pode ter seu próprio valor no menu dele. “Retomar” nesse torrent tira o limite, e “Retomar tudo” não mexe nele.
- “Assistir durante o download” no menu do torrent e na aba “Arquivos” (clique com o botão direito em um arquivo de vídeo). O arquivo é baixado em ordem, começo e fim primeiro. Quando o começo está pronto, o cartão mostra “Pronto para assistir”, e o botão “Assistir” abre o arquivo no seu player. Se o download for mais lento que a reprodução, o player vai parar e esperar.

## 0.5.1

Agora você pode ocultar seu endereço de outros pares e de trackers: por uma VPN ou por um proxy SOCKS5. Por padrão tudo funciona como antes; ative em “Configurações → Avançado → Ocultar meu endereço”.

- “Pela VPN”: escolha a conexão VPN na lista do Windows. Os torrents funcionam só por ela. Se a VPN cair, todos os torrents são pausados e nada sai fora da VPN. Quando ela volta, continuam exatamente os torrents que estavam em andamento, mesmo que o aplicativo tenha sido reiniciado. Na parte de baixo da janela aparece “Pela VPN” ou “VPN desconectada — torrents pausados”.
- “Por um proxy SOCKS5”: endereço, porta, login e senha. A senha é guardada criptografada pelo Windows. O botão “Verificar” e a verificação depois de salvar dizem se o proxy funciona. Se o proxy não deixa passar UDP, torrents sem trackers não encontram pares: para a velocidade total, uma VPN é melhor.
- Enquanto o endereço está oculto, o UPnP e a busca de pares na rede doméstica ficam desativados: eles poderiam revelar o endereço.
- O “Modo anônimo” não informa aos pares e aos trackers o nome e a versão do aplicativo. Ele não oculta o endereço e vem desativado por padrão.
- As atualizações continuam sendo verificadas diretamente no GitHub.

## 0.5.0

Programas dentro de torrents não são mais baixados por conta própria: um “filme” falso não consegue colocar um programa nocivo no seu computador.

- Se um torrent contém programas (`.exe`, `.msi`, `.bat`, atalhos `.lnk` e outros), eles não são baixados por padrão. Na janela de adicionar, uma barra amarela acima da lista de arquivos nomeia esses arquivos e tem o botão “Baixar também”: se você quer um jogo ou um instalador, basta um clique.
- Em um link magnet a lista de arquivos chega depois. Os programas são desmarcados assim que ela chega, e uma notificação aparece na bandeja: clique nela para abrir a aba “Arquivos” desse torrent. Um torrent que contém só programas é pausado.
- Arquivos que se passam por outra coisa (`filme.mp4.exe`, inversão oculta de letras no nome, muitos espaços antes da extensão) aparecem em vermelho. Nem “Baixar também” nem a caixa de uma pasta os ativam: só a caixa do próprio arquivo.
- Todo arquivo baixado recebe a mesma marca de “veio da internet” que os arquivos de um navegador. O Windows pergunta antes de executar um programa, e o Word e o Excel abrem o documento no Modo de Exibição Protegido. Em versões enxutas do Windows sem SmartScreen essa pergunta pode não aparecer: aí o que protege você são as caixas desmarcadas.
- Os torrents que já estavam na sua lista não mudam.
- “Sobre”, a lista de aplicativos do Windows e as propriedades do arquivo do programa agora mostram o autor: Fazilbek (Fazilbek-dev).

## 0.4.1

O arquivo do programa agora se chama `SparrowTorrent.exe`, e a pasta do programa, “Sparrow Torrent”. A atualização move tudo sozinha: seus downloads e configurações são mantidos.

- O programa é instalado na pasta “Sparrow Torrent”, ao lado da antiga pasta “TorrentClient”, e os arquivos da versão anterior são removidos de lá. Se você mesmo escolheu uma pasta com outro nome, o programa continua nela.
- Na primeira execução, seus downloads e configurações passam de `%APPDATA%\TorrentClient` para `%APPDATA%\SparrowTorrent`.
- A abertura de arquivos .torrent e links magnet e o ícone fixado na barra de tarefas passam para o novo arquivo.
- O Windows pode perguntar uma vez se deve permitir que o `SparrowTorrent.exe` acesse a rede (firewall). Permita: assim outros pares poderão se conectar a você.
- O projeto no GitHub agora se chama [SparrowTorrent](https://github.com/Fazilbek-dev/SparrowTorrent). Os links antigos continuam funcionando.
- O ícone de engrenagem fica exatamente no centro do botão.

## 0.4.0

O programa agora se chama Sparrow Torrent (antes, “Vorobey”). Os arquivos, as pastas, o `TorrentClient.exe` e o instalador continuam se chamando `TorrentClient`, então a atualização funciona como sempre e seus downloads e configurações são mantidos.

- O programa fala 11 idiomas: English, Русский, Español, Português (Brasil), Français, Deutsch, Türkçe, Українська, O‘zbekcha, 简体中文, 日本語. Escolha em “Configurações → Aparência → Idioma”; o idioma muda ao clicar em “Salvar”, sem reiniciar.
- “Igual ao Windows” usa o idioma do Windows ou, se o programa não tiver esse idioma, o inglês. Depois de atualizar a partir da 0.3.x, o programa continua em russo até você escolher outro idioma.
- Números, tamanhos, velocidade e tempo seguem as regras do idioma escolhido: por exemplo, “0,12×” em português e “0.12×” em inglês.
- A partir da próxima atualização, a janela “Atualização disponível” mostra as novidades no idioma do programa.
- O instalador fala o idioma do Windows (9 idiomas; com o Windows em uzbeque ou chinês ele aparece em inglês). No menu Iniciar e na área de trabalho fica um único atalho “Sparrow Torrent”: os antigos são removidos.
- Se a unidade não tiver Lixeira, o botão para excluir arquivos agora diz claramente “Excluir permanentemente”.

## 0.3.1

- A janela não trava mais quando a pasta de downloads está em uma unidade de rede desconectada: o espaço livre agora é verificado em segundo plano.
- Adicionar um link magnet a uma pasta em uma unidade de rede também não segura mais a janela.
- Enquanto a janela está minimizada, a barra de baixo não é atualizada à toa. Quando a janela é restaurada, ela mostra os dados atualizados na hora.

## 0.3.0

O programa agora se chama “Vorobey” (“pardal” em russo). Os arquivos, as pastas, o `TorrentClient.exe` e o instalador continuam se chamando `TorrentClient`, então a atualização a partir da 0.2.1 funciona normalmente e os downloads e as configurações são mantidos.

- Nome e ícone novos.
- Visual novo: os torrents aparecem como cartões, com filtros à esquerda e uma barra de status embaixo. O menu da janela foi trocado por um botão de engrenagem: “Configurações”, “Verificar atualizações”, “Sobre”, “Sair”.
- Temas “Escuro”, “Claro” e “Igual ao Windows”, cinco cores de destaque e tamanho de texto “Normal” ou “Grande”. As configurações estão divididas em seções, e a aparência muda na hora.
- A janela lembra o tamanho, a posição e o monitor.
- Estados claros em vez de técnicos: o que está acontecendo com o torrent e o que fazer se ele parou.
- A velocidade aparece em MB/s (bytes) e aproximadamente em Mbit/s (bits). O tempo restante inclui os segundos.
- Em vez de uma simples “proporção”, o cartão mostra “Enviado: 0,12× do que foi baixado”. Isso só importa em trackers privados.
- Prioridade do torrent: “Alta” ganha lugar no download na hora, e o mais baixo dos que estão baixando espera na fila e mostra “Vai continuar depois de ‘…’”. Torrents pausados não são afetados. A prioridade não acelera nada: ela decide quem baixa agora.
- Prioridade dos arquivos: “Alta”, “Normal”, “Baixa”, “Não baixar”. Desmarcar um arquivo significa “Não baixar”.
- Opção “Colocar em uma pasta separada” na janela de adicionar (fica lembrada) e em “Configurações → Geral”. Ligada por padrão; torrents de um arquivo só também ganham uma pasta.
- O espaço livre em disco aparece na janela de adicionar e na barra de status.
- No cartão de erro, o botão “Escolher outra pasta” não move nada: o torrent passa a procurar na nova pasta e verifica os arquivos de novo.

## 0.2.1

- Corrigido: a verificação de atualizações podia dizer “sem conexão com o GitHub” quando saíam do seu endereço (VPN, endereço compartilhado do provedor) acessos demais à API do GitHub. Agora o programa lê os dados da versão direto dos arquivos dela, sem a API.

## 0.2.0

- Atualização do programa pelo menu “Ajuda → Verificar atualizações”; a verificação automática é uma opção nas configurações (desligada por padrão).

## 0.1.0

- Primeira versão.
