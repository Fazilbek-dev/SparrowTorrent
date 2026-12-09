[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [O‘zbekcha](README.uz.md) · **简体中文** · [日本語](README.ja.md)

# Sparrow Torrent

一个简单的 Windows 10/11（x64）BitTorrent 客户端，用 Python、libtorrent 和 PySide6 编写。程序支持 11 种语言。不需要管理员权限，只写入 `%APPDATA%\SparrowTorrent\` 和 `HKCU`。

作者：Fazilbek (Fazilbek-dev)。

**关于名称。** 0.4.0 版之前，程序叫“Vorobey”（俄语“麻雀”）；0.4.1 版之前，程序文件叫 `TorrentClient.exe`，文件夹叫 `TorrentClient`。更新时程序会自动搬到新文件夹，下载和设置都会保留。只有安装程序仍然叫 `TorrentClient-Setup-<版本>.exe`：旧版本靠这个名字找到更新。

每个版本的变化：[更新日志](docs/changelog/CHANGELOG.zh.md)。

## 安装

1. 从[发布](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest)页面下载 `TorrentClient-Setup-<版本>.exe` 并运行。
2. 如果 Windows 显示“Windows 已保护你的电脑”，点击“更多信息”，再点击“仍要运行”。这是因为安装程序没有数字签名。
3. 程序安装在 `%LOCALAPPDATA%\Programs\Sparrow Torrent`。在安装向导中，可以保留“Open .torrent files and magnet links with this app”（用此应用打开 .torrent 文件和磁力链接）的勾选，并勾选“Create a desktop shortcut”添加桌面快捷方式（中文 Windows 上安装向导是英文的）。

安装程序使用 Windows 的语言：英语、俄语、西班牙语、巴西葡萄牙语、法语、德语、土耳其语、乌克兰语或日语。Inno Setup 没有自带中文翻译，因此在中文和其他语言的 Windows 上，安装程序显示英语。

**卸载。** Windows“设置”→“应用”→“Sparrow Torrent”→“卸载”。如果程序正在运行，会提示你关闭它。卸载程序会询问是否删除设置和下载列表。无论怎么回答，已下载的文件都不会被删除。

## 更新

- 在程序中：齿轮按钮 →“检查更新…”。如果有新版本，程序会显示一个介绍新内容的窗口。“立即更新”会下载安装程序，校验发布签名和安装程序的校验和，静默安装新版本，然后重新启动程序。下载和设置都会保留。
- 要自动检查，请在“设置 → 常规”中勾选“自动检查更新”。默认关闭。开启后，程序启动一分钟后第一次检查，之后每天一次。
- 程序只在你点击这个按钮或勾选了该选项时才连接 GitHub（`github.com` 和下载被重定向到的 `*.githubusercontent.com`；不使用 GitHub API）。在询问你之前，它只从发布文件中下载清单、签名和更新内容（几 KB）。未经你同意，不会下载或安装安装程序。
- 新内容用程序的语言显示（从 0.4.0 开始；0.3.x 版用俄语显示）。
- 0.1.0 版不能自己更新：请手动在旧版本上运行一次新的安装程序（如果程序正在运行，安装程序会提示关闭它）。之后就可以在程序内更新了。
- 第一次安装时，Windows 可能显示“Windows 已保护你的电脑”（SmartScreen），因为安装程序没有用发布者证书签名。点击“更多信息”，再点击“仍要运行”。从程序内更新时会用单独的发布签名校验；程序自己下载的文件不会被 Windows 标记为“来自 Internet”，所以更新时一般不会出现这个窗口。

## 语言

齿轮按钮 →“设置…”→“外观”→“语言”。列表里有 11 种语言（每种都用它自己的文字书写）和“与 Windows 相同”：程序使用 Windows 的语言，如果程序没有这种语言，就用英语。点击“保存”后新语言立即生效，无需重启。

新安装时默认是“与 Windows 相同”。如果你是从 0.3.x 更新的，程序会保持俄语，直到你选择其他语言。

数字、大小和时间按照语言的习惯书写：中文是“0.12×”“63%”“10分23秒”，德语是“0,12×”，法语是“Mo/s”。

## 使用方法

**状态。** 每张种子卡片都用简单的话说明正在发生什么：下载中、正在分享给他人、排队中、已暂停、检查中、出错。如果种子停了，卡片上会写明原因和该怎么做。

**速度和时间。** 速度以 MB/s（字节）显示，旁边是大约的 Mbit/s（比特）：宽带运营商通常按比特计算。剩余时间精确到秒。

**种子优先级。** 优先级不会让下载变快，它决定现在下载哪些种子。“高”优先级的种子会立即占到一个下载位置。正在下载的种子中最低的那个会变为“排队中”，并显示“将在“…”之后继续”。已暂停的种子不受影响。

**文件优先级。** 在“文件”选项卡中，每个文件可以设为“高”“普通”“低”或“不下载”。取消勾选就是“不下载”。

**分享给朋友。** 工具栏上的“分享…”：选择一个文件或文件夹，复制给朋友的链接。种子不会在任何地方公布，所以只有拿到链接的人才能获得文件（在 Sparrow Torrent 中打开它）。你的计算机必须能被访问到：路由器上的端口通过 UPnP 打开。如果地址变了，请从种子菜单重新复制链接。删除你自己的分享不会删除文件。

**睡眠与关机。** 下载期间计算机不会进入睡眠（可以在“常规”中关闭）。“全部下载完成后关闭计算机”在齿轮菜单和托盘中，带有 60 秒倒计时和“取消”。

**分类。** 电影、音乐、程序和书籍各自下载到自己的文件夹。程序会在添加窗口中根据种子的内容建议分类；你可以在那里或在种子菜单中更改（已下载的文件会随之移动）。分类列表在左侧；自己的分类和文件夹在“设置 → 分类”中。

**未完成下载的文件夹。** “设置 → 分类 → 下载期间将文件保存在文件夹中”：未完成的文件单独存放，完成的会移到分类文件夹。

**监视文件夹。** “从文件夹添加 .torrent 文件”：把 .torrent 放进所选文件夹，它就会自动添加；文件会被重命名为“.torrent.added”。

**按链接添加。** “链接”按钮接受磁力链接或 .torrent 文件的地址（http:// 或 https://）；也可以把链接从浏览器拖进来。文件走与种子相同的途径下载（开启“隐藏我的地址”时，通过代理或仅通过 VPN）。对于需要登录的网站，请在浏览器中下载 .torrent。

**从 qBittorrent 和 uTorrent 导入。** 齿轮菜单 →“从其他程序导入…”（首次启动时程序会自己提议一次）。关闭旧程序并勾选种子：它们会连同文件夹、暂停状态、文件选择和分类一起迁移；文件留在原处。来自 qBittorrent 的无需重新检查，来自 uTorrent 的在文件检查之后。旧程序中不会有任何改变。

**安静模式。** 窗口底部的小乌龟会开启安静限速（默认下载 1 MB/s，上传 205 KB/s），这样需要上网时种子不会碍事。在“设置 → 速度”中可以设置自己的限速，以及按时间和星期几的计划。

**分享至。** “设置 → 常规”：不限制、直到分享量等于种子大小、24 小时或 7 天，之后暂停（“分享已完成”）或从列表中移除（文件保留）。单个种子可以在它的菜单里设置自己的值。

**边下载边观看。** 在种子菜单中，或在“文件”选项卡里右键点击视频文件。文件按顺序下载；开头准备好后，“观看”按钮会用你的播放器打开它。如果下载比播放慢，播放器会等待。

**隐藏我的地址。** “设置 → 高级”：“不隐藏”（默认）、“通过 VPN”（种子只通过所选连接工作；连接消失就暂停，恢复后继续）或“通过 SOCKS5 代理”（密码由 Windows 加密保存，有“检查”按钮）。如果代理不转发 UDP，没有 Tracker 的种子找不到其他用户：要获得完整速度，请用 VPN 或“不隐藏”。

**种子里的程序。** 种子里的程序（`.exe`、`.msi`、`.bat`、`.lnk` 快捷方式等）默认不会下载：文件列表上方会出现带“也下载它们”按钮的提示条。伪装成其他东西的文件（例如 `movie.mp4.exe`）会显示为红色，只能手动勾选。每个下载的文件都会带上和浏览器下载的文件一样的“来自互联网”标记，所以 Windows 会在运行程序前询问。

**已上传：已下载量的 0.12×。** 这表示你分享给他人的量和你下载的量之比：0.12× 表示上传了已下载量的 12%。这只在要求保持这个数值足够高的私有 Tracker 上才重要。在公开的种子上，这个数字没有任何影响。

**单独的文件夹。** 默认情况下，每个种子都会放进所选文件夹中的一个单独文件夹，即使只有一个文件。要关闭这一点，请在添加窗口中取消“放入单独的文件夹”（会记住你的选择），或在“设置 → 常规”中取消“将每个种子放入单独的文件夹”。

**可用空间** 显示在添加窗口和状态栏中。

**文件夹错误。** 在出错的卡片上，“选择其他文件夹”按钮不会移动任何东西：种子会开始在新文件夹中查找，并重新检查文件。

**外观。** 齿轮按钮 →“设置…”→“外观”：“深色”“浅色”或“与 Windows 相同”主题，五种主题色，“正常”或“大”文字，以及语言。窗口会记住大小、位置和显示器。齿轮菜单中还有“检查更新…”“关于”和“退出”。

**删除文件。** 从列表中移除种子时，也可以删除已下载的文件：它们会进入回收站。如果驱动器没有回收站，程序会再问一次，按钮会显示“永久删除”。

## 从其他客户端迁移下载

从 qBittorrent、uTorrent 和 BitTorrent 迁移最简单的办法是一次全部导入：齿轮菜单 →“从其他程序导入…”。从其他程序迁移则手动操作：

1. 把同一个 `.torrent` 文件或磁力链接添加到 Sparrow Torrent。
2. 在添加窗口中，选择已下载文件所在的文件夹。
3. 程序会自己检查这些文件（“检查中”状态），只下载缺少的部分。对于磁力链接，收到种子信息后才开始检查。

只有在添加种子之后才把文件放进文件夹时，才需要用种子菜单中的“检查文件”。

## 如何确认程序不会多用网络

- 测试 `tests/test_no_network.py` 检查代码中没有被禁止的网络导入（`socket`、`urllib`、`http`、`ssl`、`requests`、`QtNetwork` 等）。例外有两个：`torrentclient/updater.py`：它可以使用 `urllib`、`ssl` 和 `http`，测试会检查其中所有地址都只指向 `https://github.com/Fazilbek-dev/SparrowTorrent/`；以及 `torrentclient/link_fetch.py`：它只会从你自己粘贴或拖入的链接（“链接”）下载 .torrent，并走与种子相同的途径。
- `libtorrent` 模块只在 `torrentclient/engine.py` 中导入。
- 在“通过 SOCKS5 代理”模式下，程序会连接你填写的代理来检查它（`torrentclient/proxy_check.py` 和 `torrentclient/link_fetch.py` 是测试允许使用 `socket` 的仅有的两个模块）。
- 在 Windows“资源监视器”的“网络”选项卡中，应该只看到与其他用户（peer）、Tracker、DHT 和你的路由器的连接。检查更新只有在点击“检查更新…”后或开启了自动检查时才会出现在那里，而且只连接 GitHub。没有任何统计。

## 如何修正翻译

一种语言的所有文字都在一个文件里：`torrentclient/i18n/<代码>.py`。中文文字在 [torrentclient/i18n/zh.py](torrentclient/i18n/zh.py) 中。

1. 在 `TEXTS` 中找到这段文字（随数字变化的形式在 `PLURALS` 中）并修改。像 `{name}` 这样的占位符和 `{{ }}` 保持原样。
2. 运行测试：`.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`。测试会发现缺少的键、损坏的占位符或主界面上的技术术语。

如果不想改代码，可以在 [GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) 上提一个 issue：写明现在的文字、在哪里看到的，以及你的修改建议。

## 开发

需要 Python 3.13：libtorrent 没有 3.14 的构建。

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

从源码运行：

```powershell
.venv\Scripts\python -m torrentclient
```

测试：

```powershell
.venv\Scripts\python -m pytest -q
```

测试运行时不显示窗口：`tests/conftest.py` 默认设置 `QT_QPA_PLATFORM=offscreen`。要让这种模式下的截图显示文字，请设置 `QT_QPA_FONTDIR=C:/Windows/Fonts`。窗口截图由 `tools/demo.py` 生成。

### 代码结构

- `torrentclient/i18n/`：翻译。`__init__.py` 保存当前语言以及函数 `t()`（按键取文字）和 `tp()`（按数字取形式）；某种语言缺少某个键时，先用英语，再用俄语。每个 `<代码>.py` 是一种语言：`NAME`、`TEXTS`、`PLURALS`、`plural_index`、`NUMBERS`（小数点、单位、时间）和 `FORBIDDEN`（主界面上不能出现的术语）。`plurals.py` 中是通用的复数规则。`LANGUAGES` 的顺序就是设置中列表的顺序。
- `torrentclient/ui/`：界面。`theme.py`（主题、主题色、文字大小）、`icons.py` 和 `icons/`（随主题变色的线条图标）、`wording.py`（用简单的话写的状态和提示文字）、`formatting.py`（用当前语言显示大小、速度和时间）、`qt_translations.py`（用当前语言显示 Qt 标准按钮）、`torrent_list.py`（模型、筛选和卡片绘制）、`sidebar.py`（左侧筛选）、`status_bar.py`（状态栏）、`window_geometry.py`（大小、位置和显示器）、`torrent_actions.py`（种子菜单的操作）、`widgets.py`（通用控件）。
- 界面之外：`torrentclient/engine.py`（libtorrent）、`torrentclient/disk.py`（可用空间）、`torrentclient/updater.py`（更新）。工具：`tools/make_icon.py`（图标）、`tools/version_info.py`（exe 属性）、`tools/release.py`（发布签名和更新说明）。

### 添加一种语言

1. 把 `torrentclient/i18n/en.py` 复制为 `torrentclient/i18n/<代码>.py` 并翻译：`NAME`（用该语言写的语言名）、`TEXTS`、按该语言需要的形式数量写的 `PLURALS`、`plural_index`、`NUMBERS` 和 `FORBIDDEN`。
2. 把代码加入 `torrentclient/i18n/__init__.py` 中的 `LANGUAGES`。如果 Windows 用不常见的代码表示这种语言，请检查同一文件中的 `resolve_system()`。
3. 测试：把语言加入 `tests/numbers_table.py`（`SPEC`、`PERCENT`、`ETA`），以及 `tests/test_i18n_catalogs.py` 中的 `NAMES`、`PLURAL_RULES`，如果是拉丁字母的语言，还要加入 `LATIN_SCRIPT`。词与词之间没有空格的文字，要加入 `torrentclient/ui/wording.py` 中的 `SUBSTRING_LANGUAGES`。
4. 如果 Inno Setup 有这种语言的消息文件（`compiler:Languages\<Name>.isl`），把它加入 `installer/TorrentClient.iss` 的 `[Languages]` 和 `[CustomMessages]`，以及 `tests/test_build_files.py` 中的 `INSTALLER_LANGUAGES`。否则这种语言的安装程序显示英语。
5. 编写带有当前版本章节的 `docs/changelog/CHANGELOG.<代码>.md` 和 `README.<代码>.md`，并把语言加入每个 README 的语言栏（以及 `tests/test_build_files.py` 中的 `README_BAR`）。
6. 运行全部测试。`build.ps1` 会自动打包所有词典。如果 PySide6 中有 `qtbase_<代码>.qm`，Qt 标准按钮会被翻译；否则保持英语。

### 构建

```powershell
powershell -File build.ps1
```

脚本先用 PyInstaller（`--onedir` 模式）构建程序文件夹 `dist\SparrowTorrent`，再用 Inno Setup 构建安装程序 `dist\TorrentClient-Setup-<版本>.exe`。版本号取自 `torrentclient/__init__.py`。

只构建程序文件夹，不要安装程序：

```powershell
powershell -File build.ps1 -NoInstaller
```

构建安装程序需要 Inno Setup 6（只在构建时需要，用户不需要）。用以下任一方式安装：

- 在以管理员身份运行的 PowerShell 中执行 `choco install innosetup`；
- jrsoftware.org 上的官方安装程序，选择“Install for me only”。

`build.ps1` 会在 `PATH`、`%LOCALAPPDATA%\Programs\Inno Setup 6`、`C:\Program Files (x86)\Inno Setup 6` 和 `C:\Program Files\Inno Setup 6` 中查找 `ISCC.exe`。

图标 `torrentclient/ui/icon.ico` 由 `docs/superpowers/specs/assets/vorobey/icon-source.png` 通过 `.venv\Scripts\python.exe -m tools.make_icon` 生成（尺寸 16、20、24、32、40、48、64、256）。`build.ps1` 从 `tools/version_info.py` 获取 `SparrowTorrent.exe` 的属性（描述和产品名“Sparrow Torrent”）。

### 发布新版本

1. 提高 `torrentclient/__init__.py` 中的 `__version__`。
2. 在 `CHANGELOG.md`（俄语）中添加带有更新说明的 `## <版本>` 章节，并在每个翻译 `docs/changelog/CHANGELOG.<代码>.md` 中添加同样的章节（程序的所有语言）。
3. 提交所有改动：工作目录必须是干净的。
4. 把提交推送到 GitHub：`git push`。
5. 运行：

```powershell
powershell -File build.ps1 -Release
```

GitHub 上的仓库必须是公开的：如果是私有仓库，程序会收到 404，并对所有人显示“已是最新版本”。如果仓库不是公开的、git 中有未提交的改动、当前提交没有推送到 GitHub、`gh` 没有登录、GitHub 上已经有 `v<版本>` 发布，或者 `CHANGELOG.md` 或某个翻译 `docs/changelog/CHANGELOG.<代码>.md` 中没有该版本的章节，脚本都会拒绝继续。然后它会构建安装程序，签名清单 `dist\update.json`（以及 `dist\update.json.sig`），写出更新说明 `dist\release-notes.md`（俄语，供 0.3.x 使用）和所有语言的 `dist\release-notes.<代码>.md`（程序显示自己语言的文件），以及发布页面文字 `dist\release-body.md`（英语和俄语完整显示，其他语言放在折叠块中），然后询问是否发布（y/n）。只有输入 `y` 后才会调用 `gh release create`。需要已安装并登录的 GitHub CLI（`gh auth login`）和发布密钥。

第一次使用时，用 `.venv\Scripts\python -m tools.release keygen` 创建密钥；它的公开部分写入 `torrentclient/update_key.py`。

**请备份 `%USERPROFILE%\.torrentclient-release\release.key`。** 没有这个文件就无法发布更新：已安装的程序只接受用这个密钥签名的更新。切勿提交这个文件，也不要交给任何人。
