"""Португальский (бразильский) словарь.

Устройство — как в `ru.py`. Переведён смысл русских и английских текстов простыми словами, на
«você» (как в бразильской Windows), без жаргона на главном экране: «Compartilhando», а не
«Semeando». Термины: torrent, link magnet, compartilhar (раздача), fila, prioridade, pessoas
(участники), Pausar/Retomar, Remover (из списка) и Excluir (файлы), Lixeira, download/upload
(как привычно в Бразилии).
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import one_other

NBSP = " "

NAME = "Português (Brasil)"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("O {app} já está em execução, mas ainda não responde — talvez "
                           "ainda esteja iniciando. Aguarde um pouco e tente de novo."),
    "app.crash": "Algo deu errado:\n{error}\n\nOs detalhes foram salvos no log.",
    "app.mutex_failed": "Não foi possível criar o mutex (código {code})",
    "app.pipe_failed": "Não foi possível abrir o pipe: {error}",
    "app.about": "{app} {version}\n\nAutor: {author}\nCódigo-fonte: {url}",

    # Общие кнопки.
    "button.cancel": "Cancelar",
    "button.browse": "Procurar…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "Obtendo dados",
    "state.checking": "Verificando",
    "state.downloading": "Baixando",
    "state.seeding": "Concluído",
    "state.paused": "Pausado",
    "state.queued": "Na fila",
    "state.error": "Erro",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "Obtendo os dados do torrent…",
    "status.checking": "Verificando os arquivos baixados…",
    "status.searching": "Procurando de quem baixar…",
    "status.stalled": "Aguardando outras pessoas…",
    "status.downloading": "Baixando",
    "status.seeding": "Compartilhando com outros",
    "status.paused": "Pausado por você",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "Vai começar a compartilhar quando chegar a vez",
    "status.queued_after": "Vai continuar depois de “{name}”",
    "status.queued": "Vai começar quando os outros terminarem",
    "size.of": "{done} de {total}",
    "status.remaining": "Faltam {eta}",

    # Ошибка торрента.
    "error.no_access": "Sem acesso à pasta {path}",
    "error.not_found": "Pasta não encontrada: {path}",
    "error.disk_full": "O disco está cheio",
    "error.other": "Erro: {error}",

    # Строка размера карточки.
    "size.unknown": "Tamanho ainda desconhecido",
    "size.done": "Concluído · {size}",

    # Торрент потерял папку.
    "relocate.note": ("Não é possível acessar os arquivos da pasta antiga. Escolha uma nova "
                      "pasta: se você moveu os arquivos para lá, eles serão encontrados; senão, "
                      "o download começa do zero."),
    "relocate.button": "Escolher outra pasta",
    "relocate.choose": "Escolher pasta…",

    # Кнопки на карточке торрента.
    "action.pause": "Pausar",
    "action.resume": "Retomar",
    "action.folder": "Abrir pasta",
    "action.more": "Mais",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "Baixar primeiro",
    "menu.priority": "Prioridade",
    "add.category": "Categoria",
    "category.auto": "Decidir automaticamente",
    "category.none": "Sem categoria",
    "sidebar.categories": "Categorias",
    "status.moving": "Movendo arquivos…",
    "move.failed": "Não foi possível mover “{name}”: {error}. O torrent ficou onde estava.",
    "move.hint.menu": "Você pode tentar de novo pelo menu do torrent: “Mover para a pasta de destino”.",
    "move.hint.category": "Para tentar de novo, escolha a categoria mais uma vez.",
    "move.reason.exists": "já há arquivos com os mesmos nomes na pasta",
    "move.reason.disk_full": "o disco está cheio",
    "move.reason.no_access": "sem acesso à pasta",
    "move.reason.not_found": "a pasta não foi encontrada",
    "menu.category": "Categoria",
    "menu.move_to_target": "Mover para a pasta de destino",
    "settings.section.categories": "Categorias",
    "settings.incomplete": "Enquanto baixa, manter os arquivos em uma pasta",
    "settings.incomplete_hint": "Ao terminar, o aplicativo os move para a pasta da categoria",
    "settings.watch": "Adicionar arquivos .torrent de uma pasta",
    "settings.watch_hint": "Um novo .torrent nesta pasta é adicionado automaticamente",
    "categories.hint": "O aplicativo sugere uma categoria pelo conteúdo do torrent e guarda os arquivos na pasta dela.",
    "categories.add": "Adicionar categoria",
    "categories.name": "Nome",
    "categories.folder": "Pasta",
    "categories.remove": "Remover",
    "category.default.video": "Filmes",
    "category.default.audio": "Música",
    "category.default.programs": "Programas",
    "category.default.books": "Livros",
    "category.default.other": "Outros",
    "share.action": "Compartilhar…",
    "share.title": "Compartilhar com amigos",
    "share.intro": "Escolha um arquivo ou uma pasta: o programa cria um torrent com eles e gera um link para um amigo.",
    "share.pick_file": "Escolher arquivo…",
    "share.pick_folder": "Escolher pasta…",
    "share.create": "Criar e compartilhar",
    "share.preparing": "Preparando para compartilhar… {percent}%",
    "share.copy": "Copiar",
    "share.close": "Fechar",
    "share.failed": "Não foi possível criar o torrent: {error}",
    "share.hint": "Só quem tiver este link poderá obter os arquivos. Abra-o no Sparrow Torrent. Enquanto o torrent estiver na lista e o programa estiver em execução, seu amigo pode baixar. Se o provedor mudar seu endereço, copie o link de novo.",
    "share.no_proxy": "Ninguém consegue se conectar a você por um proxy: no modo “Por um proxy” não é possível compartilhar.",
    "share.vpn_hint": "Seu amigo só consegue se conectar se a sua VPN permitir conexões de entrada.",
    "share.address_unknown": "Seu endereço ainda não é conhecido — aguarde um minuto.",
    "share.home_only": "Seu endereço na internet ainda não é conhecido: por enquanto o link só funciona para amigos na sua rede doméstica.",
    "share.port_open": "Endereço {address}, a porta {port} está aberta no roteador.",
    "share.port_closed": "Endereço {address}. Não foi possível abrir a porta {port} no roteador — seu amigo pode não conseguir se conectar. Ative o UPnP no roteador ou redirecione a porta {port}.",
    "share.address": "Endereço {address}, porta {port}.",
    "menu.copy_share_link": "Copiar link para um amigo",
    "status.link_only": "Compartilhado só por link",
    "menu.watch": "Assistir",
    "menu.watch_start": "Assistir durante o download",
    "status.stream_preparing": "Preparando para assistir… {percent}",
    "status.stream_ready": "Pronto para assistir",
    "watch.failed": "Não foi possível abrir o arquivo: {error}",
    "menu.seed_limit": "Compartilhar até",
    "seed.title": "Compartilhar até",
    "seed.default": "Como nas configurações",
    "seed.none": "Sem limite",
    "seed.ratio1": "Até eu compartilhar o mesmo tanto",
    "seed.24h": "24 horas",
    "seed.7d": "7 dias",
    "seed.after": "Depois:",
    "seed.after_pause": "pausar",
    "seed.after_remove": "remover da lista (os arquivos ficam)",
    "status.seed_done": "Compartilhamento concluído",
    "menu.copy_magnet": "Copiar link magnet",
    "menu.recheck": "Verificar arquivos",
    "menu.remove": "Remover…",
    "menu.open_folder_failed": "Não foi possível abrir a pasta {path}: {error}",

    # Приоритет торрента и файла.
    "priority.high": "Alta",
    "priority.normal": "Normal",
    "priority.low": "Baixa",
    "priority.skip": "Não baixar",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "Mista",
    "programs.program_tip": "Programa: é executado com um clique duplo",
    "programs.disguised_tip": "Este arquivo finge ser outro, mas na verdade é um programa",
    "programs.found": "Este torrent contém programas: {names}. Eles não serão baixados.",
    "programs.will_download": "Os programas deste torrent serão baixados.",
    "programs.download": "Baixar também",
    "programs.more": "{names} e mais {count}",
    "programs.disguised": "Cuidado: há programas disfarçados de outros arquivos: {names}. Só é possível marcá-los manualmente.",
    "priority.hint.high": "Alta — começa na hora; os outros esperam",
    "priority.hint.normal": "Normal — espera a sua vez",
    "priority.hint.low": "Baixa — começa quando outro terminar",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "Todos",
    "filter.downloading": "Baixando",
    "filter.seeding": "Compartilhando",
    "filter.paused": "Pausados",
    "filter.queued": "Na fila",
    "filter.error": "Com erro",
    "sidebar.title": "Torrents",
    "sidebar.speed_now": "Velocidade agora",
    "sidebar.speed_in": "download",
    "sidebar.speed_out": "upload",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "Adicionar torrent…",
    "main.add_magnet": "Adicionar por link…",
    "main.settings": "Configurações…",
    "main.check_updates": "Verificar atualizações…",
    "main.about": "Sobre",
    "main.exit": "Sair",
    "main.add_button": "Adicionar torrent",
    "main.magnet_button": "Por link",
    "main.remove_button": "Remover",
    "main.search": "Pesquisar por nome",
    "main.menu": "Configurações e menu",
    "main.sort": "Ordenar:",
    "main.settings_save_failed": "Não foi possível salvar as configurações no disco.",
    "main.open_failed": "Não foi possível abrir o torrent: {error}",
    "main.already_added": "Este torrent já está na lista",
    "main.file_filter": "Arquivos torrent (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "Adicionar por link",
    "magnet.label": "Link magnet ou endereço .torrent:",
    "link.not_link": "Isto não é um link. Cole um link magnet ou um endereço .torrent que comece com http:// ou https://",
    "link.fetching": "Baixando o torrent…",
    "link.not_torrent": "O link não leva a um torrent. Se o site exigir login, baixe o arquivo no navegador e abra-o no Sparrow Torrent.",
    "link.failed": "Não foi possível baixar o torrent: {error}",
    "link.vpn_missing": "A VPN não está conectada — o Sparrow Torrent não baixa por link sem ela.",
    "link.reason.http": "o site respondeu com o erro {code}",
    "link.reason.too_big": "o arquivo é grande demais",
    "link.reason.timeout": "o site não respondeu a tempo",
    "link.reason.redirects": "o site redirecionou para outro endereço vezes demais",
    "link.reason.bad_redirect": "o site redirecionou para um endereço que o Sparrow Torrent não abre",
    "link.reason.proxy_unreachable": "o proxy não responde",
    "link.reason.proxy_login": "o proxy não aceitou o login ou a senha",
    "link.reason.proxy_refused": "o proxy não conseguiu se conectar ao site",
    "link.reason.not_socks5": "isto não é um proxy SOCKS5",
    "link.reason.cut_short": "o download foi interrompido",
    "link.reason.bad_link": "o link está errado",
    "link.reason.not_found": "o site não foi encontrado — verifique a conexão com a internet",
    "link.reason.certificate": "o site apresentou um certificado em que não se pode confiar",
    "import.action": "Trazer de outro programa…",
    "import.title": "Trazer torrents de outro programa",
    "import.nothing": "qBittorrent, uTorrent e BitTorrent não foram encontrados neste computador",
    "import.close_program": "Feche o {program} para trazer os torrents",
    "import.sqlite": "Esta versão do {program} guarda os torrents em um banco de dados — o Sparrow Torrent ainda não consegue lê-lo",
    "import.recheck": "Verificar novamente",
    "import.button": "Trazer ({count})",
    "import.state.seeding": "compartilhando",
    "import.state.paused": "pausado",
    "import.state.downloading": "baixando",
    "import.present": "já está no Sparrow Torrent",
    "import.missing": "arquivos não encontrados",
    "import.broken": "não pode ser lido",
    "import.done": "Torrents trazidos: {count}. Eles continuam no {program} — remova-os de lá quando confirmar que está tudo no lugar.",
    "import.failed_some": "Não foi possível trazer: {count} (os detalhes estão no log).",
    "import.nothing_new": "Nada foi trazido: esses torrents já estão no Sparrow Torrent",
    "import.offer": "Foram encontrados torrents no {program}: {count}. Trazê-los para o Sparrow Torrent?",
    "import.offer_yes": "Trazer…",
    "import.offer_no": "Agora não",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "Mais recentes primeiro",
    "sort.name": "Por nome",
    "sort.size": "Por tamanho",
    "sort.progress": "Por progresso",
    "sort.priority": "Por prioridade",

    # Пустой список.
    "empty.title": "Seus downloads vão aparecer aqui",
    "empty.hint": "ou arraste um arquivo .torrent para a janela",
    "empty.nothing_found": "Nada encontrado",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "Conectando…",
    "connection.online": "Conectado",
    "connection.no_incoming": "Sem conexões de entrada — os downloads podem ficar mais lentos",
    "connection.offline": "Sem conexão",
    "connection.no_incoming_tip": ("A velocidade pode ser menor. Ative o UPnP no roteador ou "
                                   "redirecione a porta {port} manualmente."),
    "connection.offline_tip": ("Não foi possível se conectar a ninguém. Verifique sua conexão "
                               "com a internet."),
    "limit.tip": "Clique para mudar o limite",
    "quiet.title": "Modo silencioso",
    "quiet.schedule": "Por agendamento: das",
    "quiet.until": "às",
    "quiet.hint": "A tartaruga na parte de baixo da janela liga e desliga o modo silencioso manualmente, até a próxima mudança do agendamento.",
    "quiet.tip_on": "Modo silencioso ativado: ↓ {down}, ↑ {up}. Clique para desativar.",
    "quiet.tip_off": "Modo silencioso: ↓ {down}, ↑ {up}. Clique para ativar.",
    "limit.none": "Sem limite",
    "limit.current": "(limite {speed})",
    # «412 GB livres em D:»; без буквы диска — «412 GB livres no disco» (в «{place}» уже
    # предлог: «em + o» по-португальски — «no»).
    "space.free_drive": "{size} livres em {drive}",
    "space.free_place": "{size} livres {place}",
    "space.disk": "no disco",
    "space.enough": "{free} — suficiente",
    "space.short": "Espaço insuficiente: faltam {size}",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "Arquivos",
    "details.details": "Detalhes",
    "details.column.name": "Nome",
    "details.column.size": "Tamanho",
    "details.column.done": "Progresso",
    "details.column.priority": "Prioridade",
    "details.location": "Local",
    "details.advanced": "Avançado",
    "details.copy": "Copiar",
    "details.peers": "Pessoas",
    "details.column.address": "Endereço",
    "details.column.state": "Status",
    "details.column.client": "Programa",
    "details.column.have": "Eles têm",
    "details.added": "Adicionado: {date}",
    "details.added_unknown": "Adicionado: —",
    "details.ratio": "Enviado: {ratio} do que foi baixado",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "Só importa em trackers privados",
    "details.advanced_hint": "hash, trackers, pessoas",
    "details.hash": "Hash",
    "details.trackers": "Trackers",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "Atualizando",
    "tracker.working": "Funcionando",
    "tracker.error": "Erro: {error}",
    "tracker.error_code": "código {code}",
    "tracker.not_contacted": "Ainda não contatado",

    # Окно «Добавить торрент».
    "add.title": "Adicionar torrent",
    "add.magnet_title": "Link magnet",  # вместо названия, если в ссылке его нет
    "add.save_to": "Salvar em",
    "add.subfolder": "Colocar em uma pasta separada",
    "add.subfolder_named": "Colocar em uma pasta separada “{name}”",
    "add.subfolder_hint": "Se desativado, os arquivos vão direto para a pasta escolhida",
    "add.select_all": "Selecionar tudo",
    "add.clear_all": "Desmarcar tudo",
    "add.start": "Começar agora",
    "add.first": "Baixar primeiro",
    "add.button": "Adicionar",
    "add.no_files_yet": ("A lista de arquivos vai aparecer quando o programa obtiver os dados "
                         "do torrent"),
    "add.selected": "Selecionados: {selected} de {total}",

    # Окно «Настройки».
    "settings.title": "Configurações",
    "settings.section.general": "Geral",
    "settings.section.speed": "Velocidade",
    "settings.section.appearance": "Aparência",
    "settings.section.expert": "Avançado",
    "settings.save": "Salvar",
    # «Основные».
    "settings.dir": "Pasta de downloads",
    "settings.subfolder": "Colocar cada torrent em sua própria pasta",
    "settings.subfolder_hint": "Dá para mudar isso para cada torrent ao adicioná-lo",
    "settings.tray": "O botão Fechar minimiza para a área de notificação",
    "settings.tray_hint": ("Os downloads continuam; para sair, use o menu do ícone perto do "
                           "relógio"),
    "settings.assoc": "Abrir arquivos .torrent e links magnet com este programa",
    "settings.updates": "Verificar atualizações automaticamente",
    "settings.updates_hint": "Uma vez por dia; a atualização só é instalada se você concordar",
    "shutdown.action": "Desligar o computador quando tudo for baixado",
    "shutdown.title": "Desligando o computador",
    "shutdown.countdown": "Tudo foi baixado. O computador será desligado em {seconds} s.",
    "shutdown.nothing": "Nada está sendo baixado no momento.",
    "settings.keep_awake": "Não deixar o computador entrar em suspensão durante os downloads",
    "settings.keep_awake_hint": "Compartilhar e torrents pausados não impedem a suspensão",
    # «Скорость».
    "settings.limits": "Limites de velocidade",
    "settings.limit_down": "Limitar o download a",
    "settings.limit_up": "Limitar o upload a",
    "settings.no_limit": "sem limite",
    "settings.queue": "Quantos torrents funcionam ao mesmo tempo",
    "settings.max_down": "Baixar ao mesmo tempo",
    "settings.max_seed": "Compartilhar ao mesmo tempo",
    "settings.max_total": "Ativos no total",
    "settings.queue_hint": ("Os outros esperam “Na fila” e começam sozinhos quando outro "
                            "terminar"),
    # «Внешний вид».
    "settings.language": "Idioma",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Igual ao Windows — {name}",
    "theme.dark": "Escuro",
    "theme.light": "Claro",
    "theme.system": "Igual ao Windows",
    "settings.accent": "Cor de destaque",
    "accent.teal": "Verde-azulado",
    "accent.blue": "Azul",
    "accent.purple": "Roxo",
    "accent.orange": "Laranja",
    "accent.pink": "Rosa",
    "settings.text_size": "Tamanho do texto",
    "text_size.normal": "Normal",
    "text_size.large": "Grande",
    "settings.appearance_hint": ("As mudanças aparecem na hora; “Cancelar” volta à aparência "
                                 "anterior"),
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "Porta",
    "settings.port_placeholder": "escolhida automaticamente",
    "settings.port_hint": "0 — escolher automaticamente",
    "settings.port_error": "Porta: 0 ou um número de {low} a {high}",
    "settings.encryption": "Criptografia",
    "encryption.prefer": "Preferir",
    "encryption.require": "Exigir",
    "settings.encryption_hint": "“Exigir” — só conexões criptografadas, mas com menos pessoas",
    "settings.dht": "DHT",
    "settings.dht_hint": "Encontrar pessoas sem tracker",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "Encontrar pessoas na sua rede doméstica",
    "settings.upnp": "UPnP e NAT-PMP",
    "settings.upnp_hint": "Abrir a porta no roteador automaticamente",
    "hide.title": "Ocultar meu endereço",
    "hide.intro": "Outras pessoas e os trackers verão o endereço da VPN ou do proxy, não o seu.",
    "hide.off": "Não ocultar",
    "hide.vpn": "Pela VPN",
    "hide.proxy": "Por um proxy SOCKS5",
    "hide.vpn_label": "Conexão",
    "hide.vpn_missing": "{name} — não conectada",
    "hide.vpn_none": "Escolha a conexão VPN",
    "hide.vpn_hint": "Se a conexão cair, os torrents ficam pausados e continuam quando ela voltar. A maioria das VPNs também passa o DNS por elas; se a sua não faz isso, seu provedor pode ver os nomes dos trackers.",
    "hide.proxy_host": "Endereço",
    "hide.proxy_port": "Porta",
    "hide.proxy_user": "Login",
    "hide.proxy_password": "Senha",
    "hide.proxy_password_again": "Não foi possível ler a senha salva — digite-a novamente",
    "hide.proxy_error": "Digite o endereço do proxy e uma porta de 1 a 65535",
    "hide.check": "Verificar",
    "hide.checking": "Verificando…",
    "hide.result.ok": "O proxy funciona",
    "hide.result.no_udp": "Este proxy não repassa UDP: torrents sem tracker não encontrarão pessoas, e os outros podem encontrar menos. Para a velocidade máxima, use uma VPN ou “Não ocultar”.",
    "hide.result.auth_failed": "Login ou senha incorretos",
    "hide.result.unreachable": "O proxy não responde: {error}",
    "hide.result.not_socks5": "Este endereço não é um proxy SOCKS5",
    "hide.after_save": "As configurações foram salvas, mas há algo errado com o proxy. {result}",
    "hide.mapping_off": "UPnP e a busca na rede doméstica ficam desativados enquanto seu endereço estiver oculto",
    "hide.anonymous": "Modo anônimo: não revelar o nome e a versão do aplicativo",
    "hide.anonymous_hint": "Alguns trackers privados não gostam de clientes sem nome",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("Pronto. Se os arquivos .torrent abrirem em outro programa, o Windows vai "
                   "pedir para você escolher um — escolha “{app}”."),
    "assoc.already": ("Pronto. Os arquivos .torrent abrem com “{app}”. Na primeira vez que "
                      "você clicar em um link magnet, o navegador vai pedir permissão — é "
                      "normal."),
    "assoc.failed": "Não foi possível registrar o programa: {error}",
    "assoc.settings_failed": "Não foi possível abrir as configurações do Windows: {error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "Arquivo torrent ({app})",

    # Удаление торрентов.
    "remove.checkbox": "Excluir também os arquivos baixados (para a Lixeira)",
    "remove.no_bin": ("Esta unidade não tem Lixeira, então os arquivos serão excluídos para "
                      "sempre. Excluir?"),
    "remove.button": "Remover",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "Excluir permanentemente",
    "remove.more": "… e mais {n}",
    "remove.recycle_failed": "Não foi possível mover para a Lixeira",
    "remove.delete_failed": "Não foi possível excluir",
    "remove.shared": ("Outros torrents da lista precisam destes arquivos, então eles ficaram "
                      "no lugar:"),
    "remove.left": "{failure} ({error}). Os arquivos ficaram no lugar:",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "Caminho não encontrado: {path}",
    "recycle.no_bin": "{path} não tem Lixeira; exclusão cancelada",
    "recycle.busy": ("Os arquivos estão em uso; não foi possível movê-los para a Lixeira "
                     "(código {code})"),
    "recycle.failed_code": "Não foi possível mover para a Lixeira (código {code})",
    "recycle.aborted": "A movimentação para a Lixeira foi interrompida",
    "recycle.failed_path": "Não foi possível mover para a Lixeira: {path}",

    # Обновление программы.
    "update.no_network": ("Não foi possível verificar atualizações: sem conexão com o GitHub. "
                          "Tente mais tarde."),
    "update.up_to_date": "Você tem a versão mais recente ({version}).",
    "update.not_authentic": ("A atualização não passou na verificação de autenticidade e não "
                             "será instalada."),
    "update.download_failed": "Não foi possível baixar a atualização. Tente mais tarde.",
    "update.launch_failed": "Não foi possível iniciar o instalador da atualização.",
    "update.available": "Atualização disponível",
    "update.version": "A versão {version} está disponível (você tem a {current}).",
    "update.now": "Atualizar agora",
    "update.later": "Mais tarde",
    "update.downloading": "Baixando a atualização…",

    # Значок в трее.
    "tray.open": "Abrir",
    "tray.pause_all": "Pausar tudo",
    "tray.resume_all": "Retomar tudo",
    "tray.finished": "Baixado: {name}",
    "tray.watch_added": "Adicionado da pasta: {names}",
    "privacy.vpn": "Pela VPN",
    "privacy.vpn_down": "VPN desconectada — torrents pausados",
    "privacy.proxy": "Pelo proxy",
    "privacy.proxy_down": "O proxy não responde",
    "tray.vpn_down": "VPN desconectada: os torrents ficam pausados até ela voltar.",
    "tray.vpn_up": "A VPN voltou: os torrents continuam.",
    "tray.finished_programs": "Baixado: {name}. Os programas dele não foram baixados — clique para vê-los.",
    "tray.programs": "“{name}” contém programas, que não estão sendo baixados. Clique para vê-los.",
    "tray.update": "{app} {version}. Clique para atualizar.",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «Conectado a 1 pessoa», «Conectado a 5 pessoas».
    "people.count": ("Conectado a {n} pessoa", "Conectado a {n} pessoas"),
    # «5,7 GB (2 arquivos)».
    "add.files_summary": ("{size} ({n} arquivo)", "{size} ({n} arquivos)"),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("Remover {n} torrent da lista?", "Remover {n} torrents da lista?"),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path} — {n} arquivo deste torrent (o resto da pasta não é alterado)",
                        "{path} — {n} arquivos deste torrent (o resto da pasta não é "
                        "alterado)"),
}


# Две формы: 1 / остальные (и 0).
plural_index = one_other


NUMBERS = {
    "decimal": ",",
    "units": ("B", "KB", "MB", "GB", "TB", "PB"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": "{n}%",
    # Время до конца: «8 s», «10 min 23 s», «2 h 41 min 05 s», «3 d 4 h».
    "eta": {
        "s": f"{{s}}{NBSP}s",
        "ms": f"{{m}}{NBSP}min {{s:02d}}{NBSP}s",
        "hms": f"{{h}}{NBSP}h {{m:02d}}{NBSP}min {{s:02d}}{NBSP}s",
        "dh": f"{{d}}{NBSP}d {{h}}{NBSP}h",
    },
}

# Слова, которых не должно быть на главном экране (запрещено слово с любым окончанием):
# semear/semeando/semeador, semente(s), pares, DHT, hash, proporção, tracker, rastreador.
FORBIDDEN: tuple[str, ...] = ("semea", "semente", "pares", "dht", "hash", "proporção",
                              "tracker", "rastreador")
