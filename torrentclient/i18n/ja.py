"""Японский словарь.

Устройство — как в `ru.py`. Переведён смысл русских и английских текстов простыми словами,
вежливо и коротко (как в японской Windows: «～します», «～できませんでした»), без жаргона на
главном экране: «ほかの人と共有中», а не «シード». Термины: トレント, マグネットリンク, 共有
(раздача), 待機中 (очередь), 優先度, 接続相手 (участники), 一時停止/再開, 一覧から削除 (из
списка) и ファイルを削除 / 完全に削除 (файлы), ごみ箱, 設定, 参照…, キャンセル, 保存, 通知領域
(трей), フォルダー. Кавычки 「…」, знаки препинания полноширинные («、», «。», «：», «（）»).
Составные слова из катаканы — через пробел, как в Microsoft («トレント ファイル», «ソース
コード», «アクセント カラー»); исключение — привычное «マグネットリンク».

Форма по числу одна («5 個のファイル»). Процент — «63%», время — «10分23秒», «3日4時間».
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import single

NBSP = " "

NAME = "日本語"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": ("{app} はすでに実行中ですが、まだ応答がありません。起動中の可能性が"
                           "あります。しばらく待ってから、もう一度お試しください。"),
    "app.crash": "問題が発生しました：\n{error}\n\n詳細はログに保存されました。",
    "app.mutex_failed": "ミューテックスを作成できませんでした（コード {code}）",
    "app.pipe_failed": "パイプを開けませんでした：{error}",
    "app.about": "{app} {version}\n\n作者：{author}\nソース コード：{url}",

    # Общие кнопки.
    "button.cancel": "キャンセル",
    "button.browse": "参照…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "情報を取得中",
    "state.checking": "確認中",
    "state.downloading": "ダウンロード中",
    "state.seeding": "完了",
    "state.paused": "一時停止",
    "state.queued": "待機中",
    "state.error": "エラー",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "トレントの情報を取得しています…",
    "status.checking": "ダウンロード済みのファイルを確認しています…",
    "status.searching": "ダウンロード元を探しています…",
    "status.stalled": "接続相手を待っています…",
    "status.downloading": "ダウンロード中",
    "status.seeding": "ほかの人と共有中",
    "status.paused": "手動で一時停止中",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "順番が来たら共有を始めます",
    "status.queued_after": "「{name}」の後に再開します",
    "status.queued": "ほかのトレントが終わると始まります",
    "size.of": "{done} / {total}",
    "status.remaining": "残り {eta}",

    # Ошибка торрента.
    "error.no_access": "フォルダー {path} にアクセスできません",
    "error.not_found": "フォルダーが見つかりません：{path}",
    "error.disk_full": "ディスクがいっぱいです",
    "error.other": "エラー：{error}",

    # Строка размера карточки.
    "size.unknown": "サイズはまだ不明です",
    "size.done": "完了 · {size}",

    # Торрент потерял папку.
    "relocate.note": ("元のフォルダーにあるファイルにアクセスできません。新しいフォルダーを"
                      "選んでください。ファイルをそこへ移動していれば見つかります。そうで"
                      "なければ、最初からダウンロードし直します。"),
    "relocate.button": "別のフォルダーを選ぶ",
    "relocate.choose": "フォルダーを選ぶ…",

    # Кнопки на карточке торрента.
    "action.pause": "一時停止",
    "action.resume": "再開",
    "action.folder": "フォルダーを開く",
    "action.more": "その他",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "最初にダウンロード",
    "menu.priority": "優先度",
    "add.category": "カテゴリ",
    "category.auto": "自動で決める",
    "category.none": "カテゴリなし",
    "sidebar.categories": "カテゴリ",
    "status.moving": "ファイルを移動しています…",
    "move.failed": "「{name}」を移動できませんでした：{error}。トレントは元の場所のままです。",
    "move.hint.menu": "トレントのメニューの「保存先フォルダーに移動」からやり直せます。",
    "move.hint.category": "やり直すには、もう一度カテゴリを選んでください。",
    "move.reason.exists": "フォルダーに同じ名前のファイルがすでにあります",
    "move.reason.disk_full": "ディスクの空き容量がありません",
    "move.reason.no_access": "フォルダーにアクセスできません",
    "move.reason.not_found": "フォルダーが見つかりません",
    "menu.category": "カテゴリ",
    "menu.move_to_target": "保存先フォルダーに移動",
    "settings.section.categories": "カテゴリ",
    "settings.incomplete": "ダウンロード中はフォルダーに保存する",
    "settings.incomplete_hint": "完了すると、アプリがカテゴリのフォルダーへ移動します",
    "settings.watch": "フォルダーから .torrent ファイルを追加する",
    "settings.watch_hint": "このフォルダーに新しい .torrent が入ると自動で追加されます",
    "categories.hint": "アプリがトレントの内容からカテゴリを提案し、ファイルをそのフォルダーに保存します。",
    "categories.add": "カテゴリを追加",
    "categories.name": "名前",
    "categories.folder": "フォルダー",
    "categories.remove": "削除",
    "category.default.video": "映画",
    "category.default.audio": "音楽",
    "category.default.programs": "プログラム",
    "category.default.books": "本",
    "category.default.other": "その他",
    "share.action": "共有…",
    "share.title": "友だちと共有",
    "share.intro": "ファイルまたはフォルダーを選んでください。アプリがトレントを作成し、友だちに送るリンクを発行します。",
    "share.pick_file": "ファイルを選択…",
    "share.pick_folder": "フォルダーを選択…",
    "share.create": "作成して共有",
    "share.preparing": "共有の準備中… {percent}%",
    "share.copy": "コピー",
    "share.close": "閉じる",
    "share.failed": "トレントを作成できませんでした: {error}",
    "share.hint": "このリンクを持っている人だけがファイルを入手できます。Sparrow Torrent で開いてください。トレントが一覧にあり、アプリが動作している間、友だちはダウンロードできます。プロバイダーによってアドレスが変わった場合は、リンクをもう一度コピーしてください。",
    "share.no_proxy": "プロキシ経由では誰も接続できません。「プロキシ経由」モードでは共有できません。",
    "share.vpn_hint": "VPN が着信接続を許可している場合にのみ、友だちは接続できます。",
    "share.address_unknown": "アドレスがまだ分かりません。1 分ほどお待ちください。",
    "share.home_only": "インターネット上のアドレスがまだ分かりません。今のところ、リンクは同じ家庭内ネットワークの友だちにのみ有効です。",
    "share.port_open": "アドレス {address}、ポート {port} はルーターで開放されています。",
    "share.port_closed": "アドレス {address}。ルーターでポート {port} を開放できませんでした。友だちが接続できない可能性があります。ルーターで UPnP を有効にするか、ポート {port} を転送してください。",
    "share.address": "アドレス {address}、ポート {port}。",
    "menu.copy_share_link": "友だち用リンクをコピー",
    "status.link_only": "リンクのみで共有中",
    "menu.watch": "再生",
    "menu.watch_start": "ダウンロードしながら再生",
    "status.stream_preparing": "再生の準備中… {percent}",
    "status.stream_ready": "再生できます",
    "watch.failed": "ファイルを開けませんでした：{error}",
    "menu.seed_limit": "共有の期限",
    "seed.title": "共有の期限",
    "seed.default": "設定に従う",
    "seed.none": "制限なし",
    "seed.ratio1": "同じ量を共有するまで",
    "seed.24h": "24 時間",
    "seed.7d": "7 日間",
    "seed.after": "その後：",
    "seed.after_pause": "一時停止する",
    "seed.after_remove": "一覧から削除（ファイルは残る）",
    "status.seed_done": "共有を終了しました",
    "menu.copy_magnet": "マグネットリンクをコピー",
    "menu.recheck": "ファイルを確認",
    "menu.remove": "一覧から削除…",
    "menu.open_folder_failed": "フォルダー {path} を開けませんでした：{error}",

    # Приоритет торрента и файла.
    "priority.high": "高",
    "priority.normal": "標準",
    "priority.low": "低",
    "priority.skip": "ダウンロードしない",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "混在",
    "programs.program_tip": "プログラム：ダブルクリックで実行されます",
    "programs.disguised_tip": "このファイルは別の種類のファイルを装っていますが、実際はプログラムです",
    "programs.found": "このトレントにはプログラムが含まれています：{names}。これらはダウンロードされません。",
    "programs.will_download": "このトレントのプログラムもダウンロードされます。",
    "programs.download": "これらもダウンロード",
    "programs.more": "{names} ほか {count} 件",
    "programs.disguised": "注意：ほかのファイルを装ったプログラムがあります：{names}。チェックは手動でのみ付けられます。",
    "priority.hint.high": "高：すぐに始まり、ほかは待機します",
    "priority.hint.normal": "標準：順番を待ちます",
    "priority.hint.low": "低：ほかのトレントが終わると始まります",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "すべて",
    "filter.downloading": "ダウンロード中",
    "filter.seeding": "共有中",
    "filter.paused": "一時停止",
    "filter.queued": "待機中",
    "filter.error": "エラー",
    "sidebar.title": "トレント",
    "sidebar.speed_now": "現在の速度",
    "sidebar.speed_in": "下り",
    "sidebar.speed_out": "上り",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "トレントを追加…",
    "main.add_magnet": "リンクから追加…",
    "main.settings": "設定…",
    "main.check_updates": "更新を確認…",
    "main.about": "バージョン情報",
    "main.exit": "終了",
    "main.add_button": "トレントを追加",
    "main.magnet_button": "リンク",
    "main.remove_button": "削除",
    "main.search": "名前で検索",
    "main.menu": "設定とメニュー",
    "main.sort": "並べ替え：",
    "main.settings_save_failed": "設定をディスクに保存できませんでした。",
    "main.open_failed": "トレントを開けませんでした：{error}",
    "main.already_added": "このトレントはすでに一覧にあります",
    "main.file_filter": "トレント ファイル (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "リンクから追加",
    "magnet.label": "マグネットリンクまたは .torrent のアドレス：",
    "link.not_link": "リンクではありません。マグネットリンク、または http:// か https:// で始まる .torrent のアドレスを貼り付けてください。",
    "link.fetching": "トレントをダウンロードしています…",
    "link.not_torrent": "このリンクの先はトレントではありません。サイトでログインが必要な場合は、ブラウザーでファイルをダウンロードして Sparrow Torrent で開いてください。",
    "link.failed": "トレントをダウンロードできませんでした：{error}",
    "link.vpn_missing": "VPN に接続されていません。VPN なしでは、Sparrow Torrent はリンクからダウンロードしません。",
    "link.reason.http": "サイトがエラー {code} を返しました",
    "link.reason.too_big": "ファイルが大きすぎます",
    "link.reason.timeout": "サイトから時間内に応答がありませんでした",
    "link.reason.redirects": "サイトが別のアドレスへ何度も転送しました",
    "link.reason.bad_redirect": "サイトが Sparrow Torrent で開けないアドレスへ転送しました",
    "link.reason.proxy_unreachable": "プロキシが応答しません",
    "link.reason.proxy_login": "プロキシがユーザー名またはパスワードを受け付けませんでした",
    "link.reason.proxy_refused": "プロキシがサイトに接続できませんでした",
    "link.reason.not_socks5": "SOCKS5 プロキシではありません",
    "link.reason.cut_short": "ダウンロードが途中で切れました",
    "link.reason.bad_link": "リンクが正しくありません",
    "link.reason.not_found": "サイトが見つかりません。インターネット接続を確認してください",
    "link.reason.certificate": "サイトが信頼できない証明書を提示しました",
    "import.action": "ほかのプログラムから取り込む…",
    "import.title": "ほかのプログラムからトレントを取り込む",
    "import.nothing": "このコンピューターに qBittorrent、uTorrent、BitTorrent が見つかりませんでした",
    "import.close_program": "トレントを取り込むには {program} を閉じてください",
    "import.sqlite": "このバージョンの {program} はトレントをデータベースに保存しています。Sparrow Torrent はまだ読み取れません",
    "import.recheck": "もう一度確認",
    "import.button": "取り込む ({count})",
    "import.state.seeding": "共有中",
    "import.state.paused": "一時停止",
    "import.state.downloading": "ダウンロード中",
    "import.present": "Sparrow Torrent に登録済み",
    "import.missing": "ファイルが見つかりません",
    "import.broken": "読み取れません",
    "import.done": "{count} 件のトレントを取り込みました。{program} にはそのまま残っています。すべて問題ないことを確認してから、そちらで削除してください。",
    "import.failed_some": "{count} 件を取り込めませんでした（詳細はログを参照）。",
    "import.nothing_new": "取り込んだものはありません：これらのトレントはすでに Sparrow Torrent にあります",
    "import.offer": "{program} に {count} 件のトレントが見つかりました。Sparrow Torrent に取り込みますか？",
    "import.offer_yes": "取り込む…",
    "import.offer_no": "今はしない",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "新しい順",
    "sort.name": "名前順",
    "sort.size": "サイズ順",
    "sort.progress": "進行状況順",
    "sort.priority": "優先度順",

    # Пустой список.
    "empty.title": "ダウンロードはここに表示されます",
    "empty.hint": "または .torrent ファイルをウィンドウにドラッグします",
    "empty.nothing_found": "見つかりませんでした",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "接続中…",
    "connection.online": "接続済み",
    "connection.no_incoming": "外部からの接続なし（ダウンロードが遅くなることがあります）",
    "connection.offline": "接続なし",
    "connection.no_incoming_tip": ("速度が下がることがあります。ルーターで UPnP を有効にするか、"
                                   "ポート {port} を手動で転送してください。"),
    "connection.offline_tip": "どこにも接続できません。インターネット接続を確認してください。",
    "limit.tip": "クリックして制限を変更",
    "quiet.title": "静かモード",
    "quiet.schedule": "スケジュール：",
    "quiet.until": "〜",
    "quiet.hint": "ウィンドウ下部のカメを押すと、静かモードを手動でオン・オフできます。次のスケジュール切り替えまで有効です。",
    "quiet.tip_on": "静かモードはオンです：↓ {down}、↑ {up}。クリックでオフにします。",
    "quiet.tip_off": "静かモード：↓ {down}、↑ {up}。クリックでオンにします。",
    "limit.none": "制限なし",
    "limit.current": "（制限 {speed}）",
    # «D: の空き 412 GB»; без буквы диска — «ディスクの空き 412 GB».
    "space.free_drive": "{drive} の空き {size}",
    "space.free_place": "{place}の空き {size}",
    "space.disk": "ディスク",
    "space.enough": "{free}（十分です）",
    "space.short": "空き容量が足りません：あと {size} 必要です",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "ファイル",
    "details.details": "詳細",
    "details.column.name": "名前",
    "details.column.size": "サイズ",
    "details.column.done": "進行状況",
    "details.column.priority": "優先度",
    "details.location": "場所",
    "details.advanced": "上級者向け",
    "details.copy": "コピー",
    "details.peers": "接続相手",
    "details.column.address": "アドレス",
    "details.column.state": "状態",
    "details.column.client": "アプリ",
    "details.column.have": "相手の進行状況",
    "details.added": "追加日時：{date}",
    "details.added_unknown": "追加日時：—",
    "details.ratio": "アップロード量：ダウンロード量の {ratio}",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "プライベート トラッカーでのみ意味があります",
    "details.advanced_hint": "ハッシュ、トラッカー、接続相手",
    "details.hash": "ハッシュ",
    "details.trackers": "トラッカー",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "更新中",
    "tracker.working": "動作中",
    "tracker.error": "エラー：{error}",
    "tracker.error_code": "コード {code}",
    "tracker.not_contacted": "まだ接続していません",

    # Окно «Добавить торрент».
    "add.title": "トレントを追加",
    "add.magnet_title": "マグネットリンク",  # вместо названия, если в ссылке его нет
    "add.save_to": "保存先",
    "add.subfolder": "別のフォルダーに入れる",
    "add.subfolder_named": "別のフォルダー「{name}」に入れる",
    "add.subfolder_hint": "オフにすると、ファイルは選んだフォルダーに直接保存されます",
    "add.select_all": "すべて選択",
    "add.clear_all": "すべて選択解除",
    "add.start": "すぐに開始",
    "add.first": "最初にダウンロード",
    "add.button": "追加",
    "add.no_files_yet": "トレントの情報を取得すると、ファイルの一覧が表示されます",
    "add.selected": "{total} 中 {selected} を選択",

    # Окно «Настройки».
    "settings.title": "設定",
    "settings.section.general": "全般",
    "settings.section.speed": "速度",
    "settings.section.appearance": "外観",
    "settings.section.expert": "上級者向け",
    "settings.save": "保存",
    # «Основные».
    "settings.dir": "ダウンロード先フォルダー",
    "settings.subfolder": "トレントごとに別のフォルダーに入れる",
    "settings.subfolder_hint": "トレントを追加するときに個別に変更できます",
    "settings.tray": "閉じるボタンで通知領域に最小化する",
    "settings.tray_hint": ("ダウンロードは続きます。終了するには、時計の横にあるアイコンの"
                           "メニューを使います"),
    "settings.assoc": ".torrent ファイルとマグネットリンクをこのアプリで開く",
    "settings.updates": "更新を自動的に確認する",
    "settings.updates_hint": "1 日 1 回。更新は同意した場合にのみインストールされます",
    "shutdown.action": "すべてのダウンロードが終わったらコンピューターをシャットダウンする",
    "shutdown.title": "コンピューターのシャットダウン",
    "shutdown.countdown": "すべてダウンロードしました。{seconds} 秒後にコンピューターをシャットダウンします。",
    "shutdown.nothing": "現在ダウンロード中のものはありません。",
    "settings.keep_awake": "ダウンロード中はコンピューターをスリープさせない",
    "settings.keep_awake_hint": "共有中や一時停止中のトレントはスリープを妨げません",
    # «Скорость».
    "settings.limits": "速度の制限",
    "settings.limit_down": "ダウンロードの上限",
    "settings.limit_up": "アップロードの上限",
    "settings.no_limit": "制限なし",
    "settings.queue": "同時に実行するトレントの数",
    "settings.max_down": "同時ダウンロード数",
    "settings.max_seed": "同時共有数",
    "settings.max_total": "合計の同時実行数",
    "settings.queue_hint": "残りは「待機中」になり、空きができると自動的に始まります",
    # «Внешний вид».
    "settings.language": "言語",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "Windows と同じ — {name}",
    "theme.dark": "ダーク",
    "theme.light": "ライト",
    "theme.system": "Windows と同じ",
    "settings.accent": "アクセント カラー",
    "accent.teal": "ティール",
    "accent.blue": "ブルー",
    "accent.purple": "パープル",
    "accent.orange": "オレンジ",
    "accent.pink": "ピンク",
    "settings.text_size": "文字のサイズ",
    "text_size.normal": "標準",
    "text_size.large": "大",
    "settings.appearance_hint": "変更はすぐに反映されます。「キャンセル」で元の外観に戻ります",
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "ポート",
    "settings.port_placeholder": "自動的に選択",
    "settings.port_hint": "0 で自動的に選択",
    "settings.port_error": "ポート：0 または {low}～{high} の数値",
    "settings.encryption": "暗号化",
    "encryption.prefer": "優先",
    "encryption.require": "必須",
    "settings.encryption_hint": "「必須」：暗号化された接続のみ。ただし接続相手は減ります",
    "settings.dht": "DHT",
    "settings.dht_hint": "トラッカーなしで接続相手を探す",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "家庭内のネットワークで接続相手を探す",
    "settings.upnp": "UPnP と NAT-PMP",
    "settings.upnp_hint": "ルーターのポートを自動的に開く",
    "hide.title": "自分のアドレスを隠す",
    "hide.intro": "他の接続相手やトラッカーには、あなたのアドレスではなく VPN またはプロキシのアドレスが表示されます。",
    "hide.off": "隠さない",
    "hide.vpn": "VPN 経由",
    "hide.proxy": "SOCKS5 プロキシ経由",
    "hide.vpn_label": "接続",
    "hide.vpn_missing": "{name} — 未接続",
    "hide.vpn_none": "VPN 接続を選択してください",
    "hide.vpn_hint": "接続が切れるとトレントは一時停止し、接続が戻ると再開します。ほとんどの VPN は DNS も VPN 経由にしますが、そうでない場合は、プロバイダーにトラッカーの名前が見えることがあります。",
    "hide.proxy_host": "アドレス",
    "hide.proxy_port": "ポート",
    "hide.proxy_user": "ログイン名",
    "hide.proxy_password": "パスワード",
    "hide.proxy_password_again": "保存されたパスワードを読み取れませんでした。もう一度入力してください",
    "hide.proxy_error": "プロキシのアドレスと、1～65535 のポートを入力してください",
    "hide.check": "確認",
    "hide.checking": "確認中…",
    "hide.result.ok": "プロキシは正常に動作しています",
    "hide.result.no_udp": "このプロキシは UDP を通しません。トラッカーのないトレントでは接続相手が見つからず、それ以外でも見つかる数が減ることがあります。最高の速度を出すには、VPN を使うか「隠さない」を選んでください。",
    "hide.result.auth_failed": "ログイン名またはパスワードが違います",
    "hide.result.unreachable": "プロキシが応答しません: {error}",
    "hide.result.not_socks5": "このアドレスは SOCKS5 プロキシではありません",
    "hide.after_save": "設定は保存されましたが、プロキシに問題があります。{result}",
    "hide.mapping_off": "アドレスを隠している間は、UPnP と家庭内ネットワークでの検索はオフになります",
    "hide.anonymous": "匿名モード: アプリの名前とバージョンを知らせない",
    "hide.anonymous_hint": "名前のないクライアントを好まない非公開トラッカーもあります",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("完了しました。.torrent ファイルがほかのアプリで開く場合は、Windows が"
                   "アプリの選択を求めます。「{app}」を選んでください。"),
    "assoc.already": ("完了しました。.torrent ファイルは「{app}」で開きます。初めてマグネット"
                      "リンクをクリックすると、ブラウザーが許可を求めます。これは正常な動作です。"),
    "assoc.failed": "アプリを登録できませんでした：{error}",
    "assoc.settings_failed": "Windows の設定を開けませんでした：{error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "トレント ファイル ({app})",

    # Удаление торрентов.
    "remove.checkbox": "ダウンロードしたファイルも削除する（ごみ箱に移動）",
    "remove.no_bin": ("このドライブにはごみ箱がないため、ファイルは完全に削除されます。"
                      "削除しますか？"),
    "remove.button": "削除",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "完全に削除",
    "remove.more": "…ほか {n} 個",
    "remove.recycle_failed": "ごみ箱に移動できませんでした",
    "remove.delete_failed": "削除できませんでした",
    "remove.shared": "一覧にあるほかのトレントがこれらのファイルを使うため、残しました：",
    "remove.left": "{failure}（{error}）。ファイルは残しました：",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "パスが見つかりません：{path}",
    "recycle.no_bin": "{path} にはごみ箱がないため、削除を取り消しました",
    "recycle.busy": "ファイルが使用中のため、ごみ箱に移動できませんでした（コード {code}）",
    "recycle.failed_code": "ごみ箱に移動できませんでした（コード {code}）",
    "recycle.aborted": "ごみ箱への移動が中断されました",
    "recycle.failed_path": "ごみ箱に移動できませんでした：{path}",

    # Обновление программы.
    "update.no_network": ("更新を確認できませんでした：GitHub に接続できません。後でもう一度"
                          "お試しください。"),
    "update.up_to_date": "最新バージョン（{version}）を使用しています。",
    "update.not_authentic": "更新プログラムは正当性の確認に失敗したため、インストールされません。",
    "update.download_failed": "更新プログラムをダウンロードできませんでした。後でもう一度お試しください。",
    "update.launch_failed": "更新プログラムのインストーラーを起動できませんでした。",
    "update.available": "更新プログラムがあります",
    "update.version": "バージョン {version} を利用できます（現在は {current}）。",
    "update.now": "今すぐ更新",
    "update.later": "後で",
    "update.downloading": "更新プログラムをダウンロードしています…",

    # Значок в трее.
    "tray.open": "開く",
    "tray.pause_all": "すべて一時停止",
    "tray.resume_all": "すべて再開",
    "tray.finished": "ダウンロード完了：{name}",
    "tray.watch_added": "フォルダーから追加しました：{names}",
    "privacy.vpn": "VPN 経由",
    "privacy.vpn_down": "VPN が切断されました — トレントは一時停止中",
    "privacy.proxy": "プロキシ経由",
    "privacy.proxy_down": "プロキシが応答しません",
    "tray.vpn_down": "VPN が切断されました：再接続されるまでトレントは一時停止します。",
    "tray.vpn_up": "VPN が再接続されました：トレントを再開します。",
    "tray.finished_programs": "ダウンロード完了：{name}。含まれるプログラムはダウンロードされていません。クリックして確認してください。",
    "tray.programs": "「{name}」にはプログラムが含まれています。これらはダウンロードされません。クリックして確認してください。",
    "tray.update": "{app} {version}。クリックして更新します。",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «5 人と接続中» (одна форма).
    "people.count": ("{n} 人と接続中",),
    # «5.7 GB（2 個のファイル）».
    "add.files_summary": ("{size}（{n} 個のファイル）",),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("{n} 個のトレントを一覧から削除しますか？",),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path}：このトレントのファイル {n} 個（フォルダー内のほかのものには"
                        "触れません）",),
}


# Одна форма: после числа слово не меняется.
plural_index = single


NUMBERS = {
    "decimal": ".",
    "units": ("B", "KB", "MB", "GB", "TB", "PB"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": "{n}%",
    # Время до конца: «8秒», «10分23秒», «2時間41分05秒», «3日4時間».
    "eta": {
        "s": "{s}秒",
        "ms": "{m}分{s:02d}秒",
        "hms": "{h}時間{m:02d}分{s:02d}秒",
        "dh": "{d}日{h}時間",
    },
}

# Слова, которых не должно быть на главном экране. Слова в японском не разделены пробелами,
# поэтому слово ищется в любом месте текста (`wording.SUBSTRING_LANGUAGES`): シード (seed),
# ピア (peer), ハッシュ (hash), 共有比 и 比率 (ratio), トラッカー (tracker), а также английские
# seed, peer, dht, hash, ratio, tracker.
FORBIDDEN: tuple[str, ...] = ("シード", "ピア", "ハッシュ", "共有比", "比率", "トラッカー",
                              "seed", "peer", "dht", "hash", "ratio", "tracker")
