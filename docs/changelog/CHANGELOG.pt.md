# Registro de alterações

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
