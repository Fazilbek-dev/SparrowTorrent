[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [O‘zbekcha](README.uz.md) · [简体中文](README.zh.md) · **日本語**

# Sparrow Torrent

Windows 10/11（x64）向けのシンプルな BitTorrent クライアントです。Python、libtorrent、PySide6 で作られています。アプリは 11 の言語で使えます。管理者権限は不要で、書き込むのは `%APPDATA%\SparrowTorrent\` と `HKCU` だけです。

作者：Fazilbek (Fazilbek-dev)。

**名前について。** バージョン 0.4.0 より前、このアプリは「Vorobey」（ロシア語で「スズメ」）という名前でした。0.4.1 より前は、ファイルが `TorrentClient.exe`、フォルダーが `TorrentClient` でした。更新するとアプリは自動で新しいフォルダーに移り、ダウンロードと設定はそのまま残ります。インストーラーだけは今も `TorrentClient-Setup-<バージョン>.exe` という名前です。古いバージョンは、この名前で更新を見つけるためです。

各バージョンの変更点：[変更履歴](docs/changelog/CHANGELOG.ja.md)。

## インストール

1. [リリース](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest)ページから `TorrentClient-Setup-<バージョン>.exe` をダウンロードして実行します。
2. 「Windows によって PC が保護されました」と表示されたら、「詳細情報」をクリックし、次に「実行」をクリックします。インストーラーにデジタル署名がないため、この画面が出ます。
3. アプリは `%LOCALAPPDATA%\Programs\Sparrow Torrent` にインストールされます。ウィザードでは「.torrent ファイルとマグネットリンクをこのアプリで開く」のチェックを残したり、デスクトップにショートカットを作成したりできます。

インストーラーは Windows の言語で表示されます：英語、ロシア語、スペイン語、ブラジル ポルトガル語、フランス語、ドイツ語、トルコ語、ウクライナ語、日本語。それ以外の言語の Windows では英語になります。

**アンインストール。** Windows の「設定」→「アプリ」→「Sparrow Torrent」→「アンインストール」。アプリが起動中なら、閉じるように求められます。アンインストーラーは、設定とダウンロードの一覧を削除するかどうかを尋ねます。どう答えても、ダウンロードしたファイルが削除されることはありません。

## 更新

- アプリで：歯車ボタン →「更新を確認…」。新しいバージョンがあれば、変更内容を示すウィンドウが表示されます。「今すぐ更新」を押すと、インストーラーをダウンロードし、リリースの署名とインストーラーのチェックサムを確認し、新しいバージョンを自動でインストールしてアプリを再起動します。ダウンロードと設定はそのまま残ります。
- 自動で確認するには、「設定 → 全般」の「更新を自動的に確認する」をオンにします。既定ではオフです。オンにすると、アプリの起動から 1 分後に最初の確認をし、その後は 1 日に 1 回確認します。
- アプリが GitHub（`github.com` と、ダウンロードのリダイレクト先の `*.githubusercontent.com`。GitHub API は使いません）に接続するのは、このボタンを押したときか、チェックがオンのときだけです。確認の前にダウンロードするのは、リリースのファイルのうちマニフェスト、署名、変更内容（数 KB）だけです。インストーラーは、同意なしにダウンロードもインストールもされません。
- 変更内容はアプリの言語で表示されます（0.4.0 から。0.3.x ではロシア語で表示されます）。
- バージョン 0.1.0 は自分で更新できません。一度だけ、新しいインストーラーを古いバージョンの上に手動で実行してください（アプリが起動中なら、インストーラーが閉じるよう案内します）。その後はアプリから更新できます。
- 初めてインストールするとき、インストーラーが発行元の証明書で署名されていないため、Windows が「Windows によって PC が保護されました」（SmartScreen）を表示することがあります。「詳細情報」→「実行」をクリックしてください。アプリからの更新は別のリリース署名で確認されます。アプリ自身がダウンロードしたファイルは Windows に「インターネットから取得」と記録されないので、更新時には通常この画面は出ません。

## 言語

歯車ボタン →「設定…」→「外観」→「言語」。11 の言語（それぞれその言語で表記）と「Windows と同じ」があります。「Windows と同じ」では、アプリは Windows の言語を使い、その言語がなければ英語を使います。新しい言語は「保存」を押すとすぐに反映され、再起動は不要です。

新しくインストールしたときは「Windows と同じ」になっています。0.3.x から更新した場合は、ほかの言語を選ぶまでロシア語のままです。

数字、サイズ、時間はその言語の書き方に従います：日本語では「0.12×」「63%」「10分23秒」、ドイツ語では「0,12×」、フランス語では「Mo/s」。

## 使い方

**状態。** トレントのカードには、いま何が起きているかがわかりやすい言葉で表示されます：ダウンロード中、ほかの人と共有中、待機中、一時停止、確認中、エラー。トレントが止まったときは、その理由とどうすればよいかがカードに書かれます。

**速度と時間。** 速度は MB/s（バイト）で表示され、その横におよその Mbit/s（ビット）が表示されます。プロバイダーは通常ビットで数えるためです。残り時間は秒まで表示されます。

**トレントの優先度。** 優先度は何かを速くするものではなく、いまどのトレントをダウンロードするかを決めるものです。優先度「高」のトレントは、すぐにダウンロードの枠に入ります。ダウンロード中のうち一番低いものは「待機中」になり、「『…』の後に再開します」と表示されます。一時停止中のトレントには影響しません。

**ファイルの優先度。** 「ファイル」タブでは、各ファイルに「高」「標準」「低」「ダウンロードしない」を設定できます。チェックを外すと「ダウンロードしない」になります。

**静かモード。** ウィンドウの下部にあるカメのボタンで、静かモード用の速度制限（既定ではダウンロード 1 MB/s、アップロード 205 KB/s）がオンになり、インターネットが必要なときにトレントのじゃまになりません。「設定 → 速度」で独自の制限や、時刻と曜日によるスケジュールを設定できます。

**共有の期限。** 「設定 → 全般」：制限なし、同じ量を共有するまで、24 時間、7 日間。その後は一時停止（「共有を終了しました」）か、一覧から削除（ファイルは残る）。トレントごとにそのメニューで別の値を選べます。

**ダウンロードしながら再生。** トレントのメニュー、または「ファイル」タブで動画ファイルを右クリックします。ファイルは順番にダウンロードされ、先頭の準備ができると「再生」ボタンでお使いのプレーヤーで開きます。ダウンロードが再生より遅い場合、プレーヤーは待ちます。

**自分のアドレスを隠す。** 「設定 → 上級者向け」：「隠さない」（既定）、「VPN 経由」（トレントは選んだ接続経由でのみ動作し、接続が消えると一時停止、戻ると再開）、または「SOCKS5 プロキシ経由」（パスワードは Windows によって暗号化して保存され、「確認」ボタンがあります）。プロキシが UDP を通さない場合、トラッカーのないトレントはほかのユーザーを見つけられません。フルスピードには VPN か「隠さない」を使ってください。

**トレント内のプログラム。** トレント内のプログラム（`.exe`、`.msi`、`.bat`、`.lnk` ショートカットなど）は、既定ではダウンロードされません。ファイル一覧の上に「これらもダウンロード」ボタン付きのバーが表示されます。別のものに見せかけたファイル（たとえば `movie.mp4.exe`）は赤で表示され、手動でしかチェックできません。ダウンロードしたファイルにはブラウザーからのファイルと同じ「インターネットから取得した」マークが付くため、Windows はプログラムを実行する前に確認します。

**アップロード量：ダウンロード量の 0.12×。** これは、ダウンロードした量に対してほかの人にどれだけ渡したかを示します。0.12× は、ダウンロード量の 12% をアップロードしたという意味です。この数値を一定以上に保つよう求めるプライベート トラッカーでのみ意味があります。公開のトレントでは何にも影響しません。

**別のフォルダー。** 既定では、ファイルが 1 つだけでも、各トレントは選んだフォルダーの中の専用フォルダーに入ります。これをやめるには、追加ウィンドウの「別のフォルダーに入れる」（選択は記憶されます）か、「設定 → 全般」の「トレントごとに別のフォルダーに入れる」のチェックを外します。

**空き容量** は追加ウィンドウとステータス バーに表示されます。

**フォルダーのエラー。** エラーのカードにある「別のフォルダーを選ぶ」ボタンは、何も移動しません。トレントが新しいフォルダーを見るようになり、ファイルをもう一度確認します。

**外観。** 歯車ボタン →「設定…」→「外観」：テーマ「ダーク」「ライト」「Windows と同じ」、5 つのアクセント カラー、文字のサイズ「標準」「大」、そして言語。ウィンドウはサイズ、位置、モニターを記憶します。歯車メニューには「更新を確認…」「バージョン情報」「終了」もあります。

**ファイルの削除。** トレントを一覧から削除するとき、ダウンロードしたファイルも削除できます。ファイルはごみ箱に移動します。ドライブにごみ箱がない場合は、もう一度確認され、ボタンは「完全に削除」になります。

## ほかのクライアントからダウンロードを移す

1. 同じ `.torrent` ファイルまたはマグネットリンクを Sparrow Torrent に追加します。
2. 追加ウィンドウで、ダウンロード済みのファイルがあるフォルダーを選びます。
3. アプリがそのファイルを自動で確認し（「確認中」の状態）、足りない部分だけをダウンロードします。マグネットリンクの場合は、トレントの情報が届いてから確認が始まります。

トレントのメニューの「ファイルを確認」が必要なのは、トレントを追加した後でファイルをフォルダーに置いた場合だけです。

## アプリが必要以上にネットワークを使わないことを確かめるには

- テスト `tests/test_no_network.py` は、コードに禁止されたネットワーク関連の import（`socket`、`urllib`、`http`、`ssl`、`requests`、`QtNetwork` など）がないことを確認します。唯一の例外は `torrentclient/updater.py` で、`urllib`、`ssl`、`http` を使えます。テストは、その中のすべてのアドレスが `https://github.com/Fazilbek-dev/SparrowTorrent/` だけを指していることを確認します。
- `libtorrent` モジュールは `torrentclient/engine.py` でのみ import されます。
- 「SOCKS5 プロキシ経由」モードでは、アプリは確認のために、入力されたプロキシに接続します（`torrentclient/proxy_check.py` は、更新を除いて、テストで `socket` の使用が許可されている唯一のモジュールです）。
- Windows の「リソース モニター」の「ネットワーク」タブには、ほかのユーザー（peer）、トラッカー、DHT、ルーターとの接続だけが表示されるはずです。更新の確認がそこに現れるのは、「更新を確認…」を押した後か自動確認がオンのときだけで、接続先は GitHub だけです。統計は送信しません。

## 翻訳の直し方

1 つの言語のテキストはすべて 1 つのファイル `torrentclient/i18n/<コード>.py` にあります。日本語のテキストは [torrentclient/i18n/ja.py](torrentclient/i18n/ja.py) にあります。

1. `TEXTS` の中からテキストを探して直します（数によって変わる形は `PLURALS` にあります）。`{name}` のようなプレースホルダーと `{{ }}` はそのまま残してください。
2. テストを実行します：`.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`。キーの抜け、壊れたプレースホルダー、メイン画面の専門用語を見つけます。

コードを触りたくない場合は、[GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) で issue を作成し、今のテキスト、それを見た場所、直した案を書いてください。

## 開発者向け

Python 3.13 が必要です。libtorrent には 3.14 用のビルドがありません。

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

ソースから実行：

```powershell
.venv\Scripts\python -m torrentclient
```

テスト：

```powershell
.venv\Scripts\python -m pytest -q
```

テストはウィンドウを表示せずに実行されます。`tests/conftest.py` が既定で `QT_QPA_PLATFORM=offscreen` を設定します。このモードのスクリーンショットに文字を表示するには、`QT_QPA_FONTDIR=C:/Windows/Fonts` を設定してください。ウィンドウのスクリーンショットは `tools/demo.py` で撮れます。

### コードの構成

- `torrentclient/i18n/`：翻訳。`__init__.py` は現在の言語と、関数 `t()`（キーからテキスト）と `tp()`（数に応じた形）を持ちます。ある言語にキーがなければ、英語、次にロシア語が使われます。各 `<コード>.py` が 1 つの言語です：`NAME`、`TEXTS`、`PLURALS`、`plural_index`、`NUMBERS`（小数点、単位、時間）、`FORBIDDEN`（メイン画面に出してはいけない専門用語）。`plurals.py` には共通の複数形ルールがあります。`LANGUAGES` の順番が設定の一覧の順番です。
- `torrentclient/ui/`：画面。`theme.py`（テーマ、アクセント カラー、文字のサイズ）、`icons.py` と `icons/`（テーマに合わせて色を変える線のアイコン）、`wording.py`（状態やヒントのわかりやすいテキスト）、`formatting.py`（現在の言語でのサイズ、速度、時間）、`qt_translations.py`（現在の言語での Qt の標準ボタン）、`torrent_list.py`（モデル、フィルター、カードの描画）、`sidebar.py`（左側のフィルター）、`status_bar.py`（ステータス バー）、`window_geometry.py`（サイズ、位置、モニター）、`torrent_actions.py`（トレントのメニューの操作）、`widgets.py`（共通のウィジェット）。
- 画面以外：`torrentclient/engine.py`（libtorrent）、`torrentclient/disk.py`（空き容量）、`torrentclient/updater.py`（更新）。ツール：`tools/make_icon.py`（アイコン）、`tools/version_info.py`（exe のプロパティ）、`tools/release.py`（リリースの署名と変更内容）。

### 言語の追加

1. `torrentclient/i18n/en.py` を `torrentclient/i18n/<コード>.py` としてコピーし、翻訳します：`NAME`（その言語で書いた言語名）、`TEXTS`、その言語に必要な数の形を持つ `PLURALS`、`plural_index`、`NUMBERS`、`FORBIDDEN`。
2. `torrentclient/i18n/__init__.py` の `LANGUAGES` にコードを追加します。Windows がその言語を珍しいコードで返す場合は、同じファイルの `resolve_system()` を確認してください。
3. テスト：`tests/numbers_table.py`（`SPEC`、`PERCENT`、`ETA`）と、`tests/test_i18n_catalogs.py` の `NAMES`、`PLURAL_RULES`（ラテン文字の言語なら `LATIN_SCRIPT` も）に言語を追加します。単語の間にスペースを入れない文字の場合は、`torrentclient/ui/wording.py` の `SUBSTRING_LANGUAGES` にも追加します。
4. Inno Setup にその言語のメッセージ ファイル（`compiler:Languages\<Name>.isl`）があれば、`installer/TorrentClient.iss` の `[Languages]` と `[CustomMessages]`、そして `tests/test_build_files.py` の `INSTALLER_LANGUAGES` に追加します。なければ、その言語ではインストーラーは英語になります。
5. 現在のバージョンの節を含む `docs/changelog/CHANGELOG.<コード>.md` と `README.<コード>.md` を書き、すべての README の言語バー（と `tests/test_build_files.py` の `README_BAR`）に言語を追加します。
6. すべてのテストを実行します。`build.ps1` はすべての辞書を自動でビルドに含めます。PySide6 に `qtbase_<コード>.qm` があれば Qt の標準ボタンも翻訳され、なければ英語のままです。

### ビルド

```powershell
powershell -File build.ps1
```

スクリプトは PyInstaller（`--onedir` モード）でアプリのフォルダー `dist\SparrowTorrent` を作り、次に Inno Setup でインストーラー `dist\TorrentClient-Setup-<バージョン>.exe` を作ります。バージョンは `torrentclient/__init__.py` から取ります。

インストーラーなしで、アプリのフォルダーだけ：

```powershell
powershell -File build.ps1 -NoInstaller
```

インストーラーには Inno Setup 6 が必要です（ビルドのときだけで、ユーザーには不要です）。次のどちらかでインストールしてください：

- 管理者として実行した PowerShell で `choco install innosetup`
- jrsoftware.org の公式インストーラー（「Install for me only」を選択）

`build.ps1` は `ISCC.exe` を `PATH`、`%LOCALAPPDATA%\Programs\Inno Setup 6`、`C:\Program Files (x86)\Inno Setup 6`、`C:\Program Files\Inno Setup 6` の順に探します。

アイコン `torrentclient/ui/icon.ico` は `docs/superpowers/specs/assets/vorobey/icon-source.png` から `.venv\Scripts\python.exe -m tools.make_icon` で作ります（サイズ 16、20、24、32、40、48、64、256）。`SparrowTorrent.exe` のプロパティ（説明と製品名「Sparrow Torrent」）は、`build.ps1` が `tools/version_info.py` から取ります。

### 新しいバージョンのリリース

1. `torrentclient/__init__.py` の `__version__` を上げます。
2. `CHANGELOG.md`（ロシア語）に変更内容を書いた `## <バージョン>` の節を追加し、各翻訳 `docs/changelog/CHANGELOG.<コード>.md` にも同じ節を追加します（アプリのすべての言語）。
3. すべてをコミットします。作業フォルダーはクリーンでなければなりません。
4. コミットを GitHub に送ります：`git push`。
5. 実行します：

```powershell
powershell -File build.ps1 -Release
```

GitHub のリポジトリは公開されている必要があります。非公開のリポジトリでは、アプリは 404 を受け取り、全員に「最新バージョンを使用しています」と表示してしまいます。リポジトリが公開されていない、git にコミットしていない変更がある、現在のコミットが GitHub に送られていない、`gh` にログインしていない、リリース `v<バージョン>` がすでに GitHub にある、または `CHANGELOG.md` か翻訳 `docs/changelog/CHANGELOG.<コード>.md` のどれかにそのバージョンの節がない場合、スクリプトは中止します。その後、インストーラーをビルドし、マニフェスト `dist\update.json`（と `dist\update.json.sig`）に署名し、変更内容 `dist\release-notes.md`（ロシア語、0.3.x 用）とすべての言語の `dist\release-notes.<コード>.md`（アプリは自分の言語のファイルを表示します）、リリース ページの本文 `dist\release-body.md`（英語とロシア語は全文、その他の言語は折りたたみブロック）を書き出し、リリースを公開するかどうかを尋ねます（y/n）。`y` と答えたときだけ `gh release create` を呼び出します。インストール済みでログインした GitHub CLI（`gh auth login`）とリリース キーが必要です。

初回は `.venv\Scripts\python -m tools.release keygen` でキーを作ります。その公開部分は `torrentclient/update_key.py` に書き込みます。

**`%USERPROFILE%\.torrentclient-release\release.key` をバックアップしてください。** このファイルがないと更新をリリースできません。インストール済みのアプリは、このキーで署名された更新しか受け付けないためです。このファイルは絶対にコミットせず、誰にも渡さないでください。
