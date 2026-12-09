"""Китайский словарь (упрощённое письмо).

Устройство — как в `ru.py`. Переведён смысл русских и английских текстов простыми словами, на
«你» (как в китайской Windows 10/11), без жаргона на главном экране: «正在分享给他人», а не
«做种». Термины: 种子 (торрент — обычное слово, разрешено), 磁力链接, 分享 (раздача), 排队
(очередь), 优先级, 用户 (участники), 暂停/继续, 移除 (из списка) и 删除 (файлы), 回收站, 设置,
浏览…, 取消, 保存, 通知区域 (трей), 文件夹. Кавычки “…”, знаки препинания полноширинные
(«，», «：», «（）»), между иероглифами и латиницей или числами — пробел.

Форма по числу одна («5 个文件»). Процент — «63%», время — «10分23秒», «3天4小时».
"""
from __future__ import annotations

from torrentclient import APP_NAME
from torrentclient.i18n.plurals import single

NBSP = " "

NAME = "简体中文"

TEXTS: dict[str, str] = {
    "app.title": APP_NAME,
    # Сообщения до создания окна (`__main__`, `single_instance`).
    "app.not_responding": "{app} 已在运行，但暂时没有响应，可能仍在启动。请稍等片刻后重试。",
    "app.crash": "出现了问题：\n{error}\n\n详细信息已保存到日志。",
    "app.mutex_failed": "无法创建互斥体（代码 {code}）",
    "app.pipe_failed": "无法打开管道：{error}",
    "app.about": "{app} {version}\n\n作者：{author}\n源代码：{url}",

    # Общие кнопки.
    "button.cancel": "取消",
    "button.browse": "浏览…",

    # Состояния торрента (метка на карточке).
    "state.metadata": "获取信息中",
    "state.checking": "检查中",
    "state.downloading": "下载中",
    "state.seeding": "已完成",
    "state.paused": "已暂停",
    "state.queued": "排队中",
    "state.error": "出错",

    # Строка состояния карточки (`wording.status_line`).
    "status.metadata": "正在获取种子信息…",
    "status.checking": "正在检查已下载的文件…",
    "status.searching": "正在寻找下载来源…",
    "status.stalled": "正在等待用户…",
    "status.downloading": "正在下载",
    "status.seeding": "正在分享给他人",
    "status.paused": "已手动暂停",
    # Готовый торрент ждёт в очереди, пока до него не дойдёт очередь раздавать.
    "status.queued_done": "轮到它时将开始分享",
    "status.queued_after": "将在“{name}”之后继续",
    "status.queued": "其他种子完成后开始",
    "size.of": "{done} / {total}",
    "status.remaining": "剩余 {eta}",

    # Ошибка торрента.
    "error.no_access": "无法访问文件夹 {path}",
    "error.not_found": "找不到文件夹：{path}",
    "error.disk_full": "磁盘已满",
    "error.other": "错误：{error}",

    # Строка размера карточки.
    "size.unknown": "大小暂时未知",
    "size.done": "已完成 · {size}",

    # Торрент потерял папку.
    "relocate.note": ("无法访问旧文件夹中的文件。请选择新文件夹：如果你已把文件移到那里，"
                      "程序会找到它们；否则将重新开始下载。"),
    "relocate.button": "选择其他文件夹",
    "relocate.choose": "选择文件夹…",

    # Кнопки на карточке торрента.
    "action.pause": "暂停",
    "action.resume": "继续",
    "action.folder": "打开文件夹",
    "action.more": "更多",

    # Меню торрента (правая кнопка и «⋯»); «Пауза», «Продолжить», «Открыть папку» — из action.*.
    "menu.move_top": "优先下载",
    "menu.priority": "优先级",
    "add.category": "分类",
    "category.auto": "自动判断",
    "category.none": "无分类",
    "sidebar.categories": "分类",
    "status.moving": "正在移动文件…",
    "move.failed": "无法移动“{name}”：{error}。种子仍在原位置。",
    "move.hint.menu": "可在种子菜单中重试：“移动到目标文件夹”。",
    "move.hint.category": "要重试，请再次选择该分类。",
    "move.reason.exists": "文件夹中已有同名文件",
    "move.reason.disk_full": "磁盘已满",
    "move.reason.no_access": "无法访问该文件夹",
    "move.reason.not_found": "找不到该文件夹",
    "menu.category": "分类",
    "menu.move_to_target": "移动到目标文件夹",
    "settings.section.categories": "分类",
    "settings.incomplete": "下载期间将文件保存在文件夹中",
    "settings.incomplete_hint": "完成后，程序会自动移到分类的文件夹",
    "settings.watch": "从文件夹添加 .torrent 文件",
    "settings.watch_hint": "此文件夹中的新 .torrent 会自动添加",
    "categories.hint": "程序会根据种子的内容建议分类，并把文件放到该分类的文件夹中。",
    "categories.add": "添加分类",
    "categories.name": "名称",
    "categories.folder": "文件夹",
    "categories.remove": "删除",
    "category.default.video": "电影",
    "category.default.audio": "音乐",
    "category.default.programs": "程序",
    "category.default.books": "书籍",
    "category.default.other": "其他",
    "share.action": "分享…",
    "share.title": "分享给朋友",
    "share.intro": "选择一个文件或文件夹：应用会据此制作种子，并生成一个发给朋友的链接。",
    "share.pick_file": "选择文件…",
    "share.pick_folder": "选择文件夹…",
    "share.create": "创建并分享",
    "share.preparing": "正在准备分享… {percent}%",
    "share.copy": "复制",
    "share.close": "关闭",
    "share.failed": "无法制作种子：{error}",
    "share.hint": "只有拿到此链接的人才能获取文件。请在 Sparrow Torrent 中打开它。只要种子还在列表中且程序在运行，朋友就可以下载。如果运营商更换了你的地址，请重新复制链接。",
    "share.no_proxy": "通过代理没有人能连接到你：在“通过代理”模式下无法分享。",
    "share.vpn_hint": "只有你的 VPN 允许传入连接，朋友才能连上。",
    "share.address_unknown": "尚不知道你的地址，请稍等一分钟。",
    "share.home_only": "尚不知道你在互联网上的地址：目前链接只对你家庭网络中的朋友有效。",
    "share.port_open": "地址 {address}，路由器上的端口 {port} 已开放。",
    "share.port_closed": "地址 {address}。无法在路由器上开放端口 {port}，朋友可能连不上。请在路由器上开启 UPnP，或手动转发端口 {port}。",
    "share.address": "地址 {address}，端口 {port}。",
    "menu.copy_share_link": "复制给朋友的链接",
    "status.link_only": "仅通过链接分享",
    "menu.watch": "观看",
    "menu.watch_start": "边下载边观看",
    "status.stream_preparing": "正在准备观看… {percent}",
    "status.stream_ready": "可以观看",
    "watch.failed": "无法打开文件：{error}",
    "menu.seed_limit": "分享至",
    "seed.title": "分享至",
    "seed.default": "与设置相同",
    "seed.none": "不限制",
    "seed.ratio1": "直到分享量等于种子大小",
    "seed.24h": "24 小时",
    "seed.7d": "7 天",
    "seed.after": "之后：",
    "seed.after_pause": "暂停",
    "seed.after_remove": "从列表中移除（文件保留）",
    "status.seed_done": "分享已完成",
    "menu.copy_magnet": "复制磁力链接",
    "menu.recheck": "检查文件",
    "menu.remove": "移除…",
    "menu.open_folder_failed": "无法打开文件夹 {path}：{error}",

    # Приоритет торрента и файла.
    "priority.high": "高",
    "priority.normal": "普通",
    "priority.low": "低",
    "priority.skip": "不下载",
    # Приоритет папки, у файлов которой приоритеты разные.
    "priority.mixed": "混合",
    "programs.program_tip": "程序：双击即会运行",
    "programs.disguised_tip": "此文件伪装成其他文件，实际上是程序",
    "programs.found": "此种子包含程序：{names}。它们不会被下载。",
    "programs.will_download": "此种子中的程序将会被下载。",
    "programs.download": "也下载它们",
    "programs.more": "{names} 等另外 {count} 个",
    "programs.disguised": "注意：有程序伪装成其他文件：{names}。只能手动勾选它们。",
    "priority.hint.high": "高：立即开始，其他种子等待",
    "priority.hint.normal": "普通：按顺序等待",
    "priority.hint.low": "低：等其他种子完成后开始",

    # Фильтры слева (ключи — как в `torrent_list.FILTERS`).
    "filter.all": "全部",
    "filter.downloading": "下载中",
    "filter.seeding": "分享中",
    "filter.paused": "已暂停",
    "filter.queued": "排队中",
    "filter.error": "出错",
    "sidebar.title": "种子",
    "sidebar.speed_now": "当前速度",
    "sidebar.speed_in": "下载",
    "sidebar.speed_out": "上传",

    # Главное окно: меню, панель действий, поиск, порядок карточек.
    "main.add_file": "添加种子…",
    "main.add_magnet": "通过链接添加…",
    "main.settings": "设置…",
    "main.check_updates": "检查更新…",
    "main.about": "关于",
    "main.exit": "退出",
    "main.add_button": "添加种子",
    "main.magnet_button": "链接",
    "main.remove_button": "移除",
    "main.search": "按名称搜索",
    "main.menu": "设置和菜单",
    "main.sort": "排序：",
    "main.settings_save_failed": "无法将设置保存到磁盘。",
    "main.open_failed": "无法打开种子：{error}",
    "main.already_added": "此种子已在列表中",
    "main.file_filter": "种子文件 (*.torrent)",
    # Окно «Добавить magnet-ссылку».
    "magnet.title": "通过链接添加",
    "magnet.label": "磁力链接或 .torrent 地址：",
    "link.not_link": "这不是链接。请粘贴磁力链接，或以 http:// 或 https:// 开头的 .torrent 地址。",
    "link.fetching": "正在下载种子…",
    "link.not_torrent": "该链接指向的不是种子。如果网站需要登录，请在浏览器中下载文件，再用 Sparrow Torrent 打开。",
    "link.failed": "无法下载种子：{error}",
    "link.vpn_missing": "VPN 未连接——没有 VPN 时，Sparrow Torrent 不会通过链接下载。",
    "link.reason.http": "网站返回了错误 {code}",
    "link.reason.too_big": "文件太大",
    "link.reason.timeout": "网站未及时响应",
    "link.reason.redirects": "网站重定向到其他地址的次数过多",
    "link.reason.bad_redirect": "网站重定向到了 Sparrow Torrent 不会打开的地址",
    "link.reason.proxy_unreachable": "代理没有响应",
    "link.reason.proxy_login": "代理不接受该用户名或密码",
    "link.reason.proxy_refused": "代理无法连接到该网站",
    "link.reason.not_socks5": "这不是 SOCKS5 代理",
    "link.reason.cut_short": "下载中断了",
    "link.reason.bad_link": "链接不正确",
    "link.reason.not_found": "找不到该网站——请检查网络连接",
    "link.reason.certificate": "网站出示了不可信任的证书",
    "import.action": "从其他程序导入…",
    "import.title": "从其他程序导入种子",
    "import.nothing": "在这台电脑上没有找到 qBittorrent、uTorrent 或 BitTorrent",
    "import.close_program": "请关闭 {program} 后再导入种子",
    "import.sqlite": "此版本的 {program} 把种子存放在数据库中，Sparrow Torrent 暂时无法读取",
    "import.recheck": "重新检查",
    "import.button": "导入 ({count})",
    "import.state.seeding": "分享中",
    "import.state.paused": "已暂停",
    "import.state.downloading": "下载中",
    "import.present": "已在 Sparrow Torrent 中",
    "import.missing": "找不到文件",
    "import.broken": "无法读取",
    "import.done": "已导入种子：{count} 个。它们仍保留在 {program} 中——确认一切无误后，请在那里将其删除。",
    "import.failed_some": "导入失败：{count} 个（详情见日志）。",
    "import.nothing_new": "未导入任何内容：这些种子已在 Sparrow Torrent 中",
    "import.offer": "在 {program} 中找到 {count} 个种子。要导入到 Sparrow Torrent 吗？",
    "import.offer_yes": "导入…",
    "import.offer_no": "不用了",

    # Порядок карточек (ключи — как в `Settings.sort_mode`).
    "sort.newest": "最新的在前",
    "sort.name": "按名称",
    "sort.size": "按大小",
    "sort.progress": "按进度",
    "sort.priority": "按优先级",

    # Пустой список.
    "empty.title": "下载的内容会显示在这里",
    "empty.hint": "或将 .torrent 文件拖到窗口中",
    "empty.nothing_found": "没有找到",

    # Строка состояния: связь с сетью, лимиты, место на диске.
    "connection.connecting": "正在连接…",
    "connection.online": "已连接",
    "connection.no_incoming": "没有传入连接，下载可能较慢",
    "connection.offline": "未连接",
    "connection.no_incoming_tip": "速度可能较低。请在路由器上开启 UPnP，或手动转发端口 {port}。",
    "connection.offline_tip": "无法连接到任何人。请检查网络连接。",
    "limit.tip": "单击以更改限速",
    "quiet.title": "安静模式",
    "quiet.schedule": "按计划：从",
    "quiet.until": "到",
    "quiet.hint": "窗口底部的小乌龟可手动开启或关闭安静模式，直到计划中的下一次切换为止。",
    "quiet.tip_on": "安静模式已开启：↓ {down}，↑ {up}。单击可关闭。",
    "quiet.tip_off": "安静模式：↓ {down}，↑ {up}。单击可开启。",
    "limit.none": "不限速",
    "limit.current": "（限速 {speed}）",
    # «D: 可用 412 GB»; без буквы диска — «磁盘可用 412 GB».
    "space.free_drive": "{drive} 可用 {size}",
    "space.free_place": "{place}可用 {size}",
    "space.disk": "磁盘",
    "space.enough": "{free}，足够",
    "space.short": "空间不足：还需要 {size}",

    # Панель выбранного торрента (под списком): строки, кроме «опытных» ниже, — как на
    # главном экране, без жаргона.
    "details.files": "文件",
    "details.details": "详细信息",
    "details.column.name": "名称",
    "details.column.size": "大小",
    "details.column.done": "进度",
    "details.column.priority": "优先级",
    "details.location": "位置",
    "details.advanced": "高级",
    "details.copy": "复制",
    "details.peers": "用户",
    "details.column.address": "地址",
    "details.column.state": "状态",
    "details.column.client": "应用",
    "details.column.have": "对方已有",
    "details.added": "添加时间：{date}",
    "details.added_unknown": "添加时间：—",
    "details.ratio": "已上传：已下载量的 {ratio}",
    # «Для опытных»: здесь можно назвать трекеры и хеш (как в `ru.py`); на главный экран эти
    # строки не попадают.
    "details.ratio_hint": "仅在私有 Tracker 上有意义",
    "details.advanced_hint": "哈希、Tracker、用户",
    "details.hash": "哈希",
    "details.trackers": "Tracker",

    # Состояние трекера в таблице «Трекеры».
    "tracker.updating": "正在更新",
    "tracker.working": "正常",
    "tracker.error": "错误：{error}",
    "tracker.error_code": "代码 {code}",
    "tracker.not_contacted": "尚未连接",

    # Окно «Добавить торрент».
    "add.title": "添加种子",
    "add.magnet_title": "磁力链接",  # вместо названия, если в ссылке его нет
    "add.save_to": "保存到",
    "add.subfolder": "放入单独的文件夹",
    "add.subfolder_named": "放入单独的文件夹“{name}”",
    "add.subfolder_hint": "取消勾选后，文件直接保存到所选文件夹",
    "add.select_all": "全选",
    "add.clear_all": "取消全选",
    "add.start": "立即开始",
    "add.first": "优先下载",
    "add.button": "添加",
    "add.no_files_yet": "获取种子信息后将显示文件列表",
    "add.selected": "已选 {selected} / {total}",

    # Окно «Настройки».
    "settings.title": "设置",
    "settings.section.general": "常规",
    "settings.section.speed": "速度",
    "settings.section.appearance": "外观",
    "settings.section.expert": "高级",
    "settings.save": "保存",
    # «Основные».
    "settings.dir": "下载文件夹",
    "settings.subfolder": "将每个种子放入单独的文件夹",
    "settings.subfolder_hint": "添加种子时可以单独更改",
    "settings.tray": "单击关闭按钮时最小化到通知区域",
    "settings.tray_hint": "下载会继续；要退出，请使用时钟旁边的图标菜单",
    "settings.assoc": "用此应用打开 .torrent 文件和磁力链接",
    "settings.updates": "自动检查更新",
    "settings.updates_hint": "每天一次；只有在你同意后才会安装更新",
    "shutdown.action": "全部下载完成后关闭计算机",
    "shutdown.title": "关闭计算机",
    "shutdown.countdown": "全部下载完成。计算机将在 {seconds} 秒后关闭。",
    "shutdown.nothing": "目前没有正在下载的内容。",
    "settings.keep_awake": "下载期间不让计算机进入睡眠",
    "settings.keep_awake_hint": "分享和已暂停的种子不会阻止计算机睡眠",
    # «Скорость».
    "settings.limits": "速度限制",
    "settings.limit_down": "下载限速",
    "settings.limit_up": "上传限速",
    "settings.no_limit": "不限速",
    "settings.queue": "同时运行的种子数",
    "settings.max_down": "同时下载",
    "settings.max_seed": "同时分享",
    "settings.max_total": "同时运行总数",
    "settings.queue_hint": "其余的显示为“排队中”，有空位时会自动开始",
    # «Внешний вид».
    "settings.language": "语言",
    # В скобках — язык, который сейчас значит «как в Windows», на самом языке.
    "settings.language_system": "与 Windows 相同 — {name}",
    "theme.dark": "深色",
    "theme.light": "浅色",
    "theme.system": "与 Windows 相同",
    "settings.accent": "主题色",
    "accent.teal": "青色",
    "accent.blue": "蓝色",
    "accent.purple": "紫色",
    "accent.orange": "橙色",
    "accent.pink": "粉色",
    "settings.text_size": "文字大小",
    "text_size.normal": "正常",
    "text_size.large": "大",
    "settings.appearance_hint": "更改会立即显示；“取消”会恢复原来的外观",
    # «Для опытных». Раздел по спецификации называет DHT и трекер (пояснение в одну строку).
    "settings.port": "端口",
    "settings.port_placeholder": "自动选择",
    "settings.port_hint": "0 表示自动选择",
    "settings.port_error": "端口：0 或 {low} 到 {high} 之间的数字",
    "settings.encryption": "加密",
    "encryption.prefer": "优先",
    "encryption.require": "必需",
    "settings.encryption_hint": "“必需”：只使用加密连接，但可连接的用户会更少",
    "settings.dht": "DHT",
    "settings.dht_hint": "不通过 Tracker 寻找用户",
    "settings.lsd": "LSD",
    "settings.lsd_hint": "在家庭网络中寻找用户",
    "settings.upnp": "UPnP 和 NAT-PMP",
    "settings.upnp_hint": "自动在路由器上打开端口",
    "hide.title": "隐藏我的地址",
    "hide.intro": "其他用户和 Tracker 看到的将是 VPN 或代理的地址，而不是你的地址。",
    "hide.off": "不隐藏",
    "hide.vpn": "通过 VPN",
    "hide.proxy": "通过 SOCKS5 代理",
    "hide.vpn_label": "连接",
    "hide.vpn_missing": "{name} — 未连接",
    "hide.vpn_none": "选择 VPN 连接",
    "hide.vpn_hint": "连接断开时，种子会暂停，连接恢复后继续。大多数 VPN 也会让 DNS 走 VPN；如果你的 VPN 不这样做，网络服务商可能会看到 Tracker 的名称。",
    "hide.proxy_host": "地址",
    "hide.proxy_port": "端口",
    "hide.proxy_user": "用户名",
    "hide.proxy_password": "密码",
    "hide.proxy_password_again": "无法读取已保存的密码，请重新输入",
    "hide.proxy_error": "请输入代理地址和 1 到 65535 之间的端口",
    "hide.check": "检查",
    "hide.checking": "正在检查…",
    "hide.result.ok": "代理可用",
    "hide.result.no_udp": "该代理不转发 UDP：没有 Tracker 的种子找不到用户，其他种子找到的用户也可能变少。想要全速下载，请使用 VPN 或选择“不隐藏”。",
    "hide.result.auth_failed": "用户名或密码错误",
    "hide.result.unreachable": "代理无响应：{error}",
    "hide.result.not_socks5": "该地址不是 SOCKS5 代理",
    "hide.after_save": "设置已保存，但代理有问题。{result}",
    "hide.mapping_off": "隐藏地址期间，UPnP 和家庭网络内的查找会关闭",
    "hide.anonymous": "匿名模式：不透露应用的名称和版本",
    "hide.anonymous_hint": "部分私有 Tracker 不喜欢没有名称的客户端",
    # Сообщения кнопки ассоциаций.
    "assoc.done": ("完成。如果 .torrent 文件用其他应用打开，Windows 会让你选择应用，"
                   "请选择“{app}”。"),
    "assoc.already": ("完成。.torrent 文件将用“{app}”打开。第一次单击磁力链接时，"
                      "浏览器会请求许可，这是正常的。"),
    "assoc.failed": "无法注册此应用：{error}",
    "assoc.settings_failed": "无法打开 Windows 设置：{error}",
    # Тип файла .torrent в Проводнике.
    "assoc.file_type": "种子文件 ({app})",

    # Удаление торрентов.
    "remove.checkbox": "同时删除已下载的文件（移到回收站）",
    "remove.no_bin": "此驱动器没有回收站，文件将被永久删除。要删除吗？",
    "remove.button": "移除",
    # Кнопка второго вопроса (диск без Корзины): удаление безвозвратное.
    "remove.delete_permanently": "永久删除",
    "remove.more": "…还有 {n} 个",
    "remove.recycle_failed": "无法移到回收站",
    "remove.delete_failed": "无法删除",
    "remove.shared": "列表中的其他种子需要这些文件，因此保留了它们：",
    "remove.left": "{failure}（{error}）。文件已保留：",
    # Ошибки Корзины (`winshell`): их текст показывается в «{error}» выше.
    "recycle.not_found": "找不到路径：{path}",
    "recycle.no_bin": "{path} 没有回收站，已取消删除",
    "recycle.busy": "文件正在使用中，无法移到回收站（代码 {code}）",
    "recycle.failed_code": "无法移到回收站（代码 {code}）",
    "recycle.aborted": "移到回收站的操作被中断",
    "recycle.failed_path": "无法移到回收站：{path}",

    # Обновление программы.
    "update.no_network": "无法检查更新：无法连接到 GitHub。请稍后重试。",
    "update.up_to_date": "已是最新版本（{version}）。",
    "update.not_authentic": "更新未通过真实性检查，不会安装。",
    "update.download_failed": "无法下载更新。请稍后重试。",
    "update.launch_failed": "无法启动更新安装程序。",
    "update.available": "有可用更新",
    "update.version": "新版本 {version} 已推出（当前版本 {current}）。",
    "update.now": "立即更新",
    "update.later": "稍后",
    "update.downloading": "正在下载更新…",

    # Значок в трее.
    "tray.open": "打开",
    "tray.pause_all": "全部暂停",
    "tray.resume_all": "全部继续",
    "tray.finished": "已下载：{name}",
    "tray.watch_added": "已从文件夹添加：{names}",
    "privacy.vpn": "通过 VPN",
    "privacy.vpn_down": "VPN 已断开 — 种子已暂停",
    "privacy.proxy": "通过代理",
    "privacy.proxy_down": "代理无响应",
    "tray.vpn_down": "VPN 已断开：种子将暂停，直到 VPN 恢复。",
    "tray.vpn_up": "VPN 已恢复：种子继续运行。",
    "tray.finished_programs": "已下载：{name}。其中的程序未被下载，点击查看。",
    "tray.programs": "“{name}”包含程序，它们不会被下载。点击查看。",
    "tray.update": "{app} {version}。单击以更新。",
}

PLURALS: dict[str, tuple[str, ...]] = {
    # «已连接 5 个用户» (одна форма).
    "people.count": ("已连接 {n} 个用户",),
    # «5.7 GB（2 个文件）».
    "add.files_summary": ("{size}（{n} 个文件）",),
    # Вопрос перед удалением из списка.
    "remove.confirm": ("要从列表中移除 {n} 个种子吗？",),
    # Строка второго подтверждения: что будет удалено в папке.
    "remove.files_of": ("{path}：此种子的 {n} 个文件（文件夹中的其他内容不受影响）",),
}


# Одна форма: после числа слово не меняется.
plural_index = single


NUMBERS = {
    "decimal": ".",
    "units": ("B", "KB", "MB", "GB", "TB", "PB"),
    "speed": "{size}/s",
    "bits": f"≈{NBSP}{{n}}{NBSP}Mbit/s",
    "percent": "{n}%",
    # Время до конца: «8秒», «10分23秒», «2小时41分05秒», «3天4小时».
    "eta": {
        "s": "{s}秒",
        "ms": "{m}分{s:02d}秒",
        "hms": "{h}小时{m:02d}分{s:02d}秒",
        "dh": "{d}天{h}小时",
    },
}

# Слова, которых не должно быть на главном экране. Слова в китайском не разделены пробелами,
# поэтому слово ищется в любом месте текста (`wording.SUBSTRING_LANGUAGES`): 做种 (раздавать),
# 对等 (peer), 分享率 и 比率 (ratio), 哈希 (hash), 跟踪器 и tracker, dht, а также английские
# seed, peer, hash, ratio. 种子 (торрент) — обычное слово, оно разрешено.
FORBIDDEN: tuple[str, ...] = ("做种", "对等", "分享率", "比率", "哈希", "跟踪器", "tracker",
                              "dht", "seed", "peer", "hash", "ratio")
