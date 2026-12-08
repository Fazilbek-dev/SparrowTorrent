; Установщик Sparrow Torrent (SparrowTorrent.exe; имя установщика и AppId — прежние). Версия передаётся ключом: ISCC /DAppVersion=0.1.0
#ifndef AppVersion
  #error Передайте версию: ISCC /DAppVersion=<версия> installer\TorrentClient.iss
#endif

[Setup]
; AppId сгенерирован один раз и НИКОГДА не меняется: по нему установка поверх старой
; распознаёт уже установленную программу. Другой GUID сломает обновление.
AppId={{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}
AppName=Sparrow Torrent
AppVersion={#AppVersion}
AppPublisher=Fazilbek (Fazilbek-dev)
AppPublisherURL=https://github.com/Fazilbek-dev/SparrowTorrent
PrivilegesRequired=lowest
; При PrivilegesRequired=lowest {autopf} — %LOCALAPPDATA%\Programs. Папку выбирает
; GetInstallDir: с 0.4.1 программа переезжает из «TorrentClient» в «Sparrow Torrent», поэтому
; прежняя папка из реестра сама не подставляется.
DefaultDirName={code:GetInstallDir}
UsePreviousAppDir=no
DisableProgramGroupPage=yes
CloseApplications=yes
; Программа держит этот мьютекс, пока работает (single_instance.RUNNING_MUTEX). По нему и
; установщик, и программа удаления просят закрыть программу: Restart Manager
; (CloseApplications) помогает только с файлами, которые установщик заменяет.
AppMutex=TorrentClientRunning
OutputDir=..\dist
OutputBaseFilename=TorrentClient-Setup-{#AppVersion}
SetupIconFile=..\torrentclient\ui\icon.ico
UninstallDisplayIcon={app}\SparrowTorrent.exe
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
; Язык установщика — язык Windows, без вопроса. Если такого языка нет в списке ниже
; (узбекский, китайский и другие), берётся первый — английский.
ShowLanguageDialog=no
; И при обновлении: 0.3.x ставились только по-русски, а язык установщика и программы
; удаления должен быть языком Windows, а не запомненным прежним.
UsePreviousLanguage=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "ukrainian"; MessagesFile: "compiler:Languages\Ukrainian.isl"
Name: "japanese"; MessagesFile: "compiler:Languages\Japanese.isl"

[CustomMessages]
; Тексты — как в словарях программы (torrentclient/i18n), имя программы одно на всех языках.
english.DesktopIcon=Create a desktop shortcut
russian.DesktopIcon=Создать ярлык на рабочем столе
spanish.DesktopIcon=Crear un acceso directo en el escritorio
brazilianportuguese.DesktopIcon=Criar um atalho na área de trabalho
french.DesktopIcon=Créer un raccourci sur le bureau
german.DesktopIcon=Verknüpfung auf dem Desktop erstellen
turkish.DesktopIcon=Masaüstünde kısayol oluştur
ukrainian.DesktopIcon=Створити ярлик на робочому столі
japanese.DesktopIcon=デスクトップにショートカットを作成する
english.Associate=Open .torrent files and magnet links with this app
russian.Associate=Открывать .torrent и magnet-ссылки этой программой
spanish.Associate=Abrir archivos .torrent y enlaces magnet con este programa
brazilianportuguese.Associate=Abrir arquivos .torrent e links magnet com este programa
french.Associate=Ouvrir les fichiers .torrent et les liens magnet avec cette application
german.Associate=.torrent-Dateien und Magnet-Links mit diesem Programm öffnen
turkish.Associate=.torrent dosyalarını ve magnet bağlantılarını bu uygulamayla aç
ukrainian.Associate=Відкривати .torrent і magnet-посилання цією програмою
japanese.Associate=.torrent ファイルとマグネットリンクをこのアプリで開く
english.LaunchApp=Launch Sparrow Torrent
russian.LaunchApp=Запустить Sparrow Torrent
spanish.LaunchApp=Iniciar Sparrow Torrent
brazilianportuguese.LaunchApp=Abrir o Sparrow Torrent
french.LaunchApp=Lancer Sparrow Torrent
german.LaunchApp=Sparrow Torrent starten
turkish.LaunchApp=Sparrow Torrent’ı başlat
ukrainian.LaunchApp=Запустити Sparrow Torrent
japanese.LaunchApp=Sparrow Torrent を起動する
english.RemoveSettings=Delete the settings and the list of downloads? Downloaded files will stay where they are.
russian.RemoveSettings=Удалить настройки и список загрузок? Скачанные файлы останутся на месте.
spanish.RemoveSettings=¿Eliminar la configuración y la lista de descargas? Los archivos descargados se quedarán donde están.
brazilianportuguese.RemoveSettings=Excluir as configurações e a lista de downloads? Os arquivos baixados continuarão onde estão.
french.RemoveSettings=Supprimer les paramètres et la liste des téléchargements ? Les fichiers téléchargés resteront à leur place.
german.RemoveSettings=Einstellungen und die Liste der Downloads löschen? Heruntergeladene Dateien bleiben, wo sie sind.
turkish.RemoveSettings=Ayarlar ve indirme listesi silinsin mi? İndirilen dosyalar yerinde kalır.
ukrainian.RemoveSettings=Видалити параметри і список завантажень? Завантажені файли залишаться на місці.
japanese.RemoveSettings=設定とダウンロードの一覧を削除しますか？ダウンロードしたファイルはそのまま残ります。

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIcon}"; Flags: unchecked
Name: "associate"; Description: "{cm:Associate}"

[InstallDelete]
; Файлы прежней версии PyInstaller, которых нет в новой, иначе копились бы от обновления к обновлению.
Type: filesandordirs; Name: "{app}\_internal"
; До 0.4.1 файл программы назывался TorrentClient.exe (если папка осталась прежней).
Type: files; Name: "{app}\TorrentClient.exe"
; Ярлыки 0.2.x назывались «TorrentClient», 0.3.x — «Воробей»; новые — «Sparrow Torrent».
; Старые убираем, чтобы не было двух.
Type: files; Name: "{autoprograms}\TorrentClient.lnk"
Type: files; Name: "{autodesktop}\TorrentClient.lnk"
Type: files; Name: "{autoprograms}\Воробей.lnk"
Type: files; Name: "{autodesktop}\Воробей.lnk"

[Files]
Source: "..\dist\SparrowTorrent\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Sparrow Torrent"; Filename: "{app}\SparrowTorrent.exe"
Name: "{autodesktop}\Sparrow Torrent"; Filename: "{app}\SparrowTorrent.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\SparrowTorrent.exe"; Parameters: "--register-associations"; Tasks: associate; Flags: runhidden waituntilterminated
Filename: "{app}\SparrowTorrent.exe"; Description: "{cm:LaunchApp}"; Flags: nowait postinstall skipifsilent
; Режим обновления (/UPDATE): после тихой установки запускаем новую версию сами.
Filename: "{app}\SparrowTorrent.exe"; Flags: nowait; Check: IsUpdate

[UninstallDelete]
; Скачанные обновления (около 40 МБ) и кэш картинок темы не должны оставаться после
; удаления — и в новой папке, и в прежней (до 0.4.1).
Type: filesandordirs; Name: "{localappdata}\SparrowTorrent\update"
Type: filesandordirs; Name: "{localappdata}\SparrowTorrent\theme"
Type: dirifempty; Name: "{localappdata}\SparrowTorrent"
Type: filesandordirs; Name: "{localappdata}\TorrentClient\update"
Type: filesandordirs; Name: "{localappdata}\TorrentClient\theme"
Type: dirifempty; Name: "{localappdata}\TorrentClient"

[UninstallRun]
Filename: "{app}\SparrowTorrent.exe"; Parameters: "--unregister-associations"; Flags: runhidden waituntilterminated; RunOnceId: "UnregisterAssoc"

[Code]
// Установщик запущен программой в режиме обновления (ключ /UPDATE).
function IsUpdate: Boolean;
var
  I: Integer;
begin
  Result := False;
  for I := 1 to ParamCount do
    if CompareText(ParamStr(I), '/UPDATE') = 0 then
    begin
      Result := True;
      Exit;
    end;
end;

// Прежняя папка программы (из записи в «Приложениях» Windows) — для переезда и уборки.
var
  PrevDir: String;

// Папка, куда была установлена прежняя версия ('' — не установлена). Читается в
// InitializeSetup: он выполняется всегда, в том числе при /DIR=.
function PreviousAppDir: String;
begin
  if not RegQueryStringValue(HKCU,
      'Software\Microsoft\Windows\CurrentVersion\Uninstall\{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}_is1',
      'Inno Setup: App Path', Result) then
    Result := '';
  Result := RemoveBackslashUnlessRoot(Result);
end;

// Папка установки. До 0.4.1 программа стояла в папке «TorrentClient»: тогда ставим рядом,
// в «Sparrow Torrent», а прежнюю убираем (RemoveOldProgram). Папку с другим именем
// пользователь выбрал сам — она остаётся. Новая установка — {autopf}\Sparrow Torrent.
function GetInstallDir(Param: String): String;
begin
  if PrevDir = '' then
    Result := ExpandConstant('{autopf}\Sparrow Torrent')
  else if CompareText(ExtractFileName(PrevDir), 'TorrentClient') = 0 then
    Result := ExtractFilePath(PrevDir) + 'Sparrow Torrent'
  else
    Result := PrevDir;
end;

// Из прежней папки удаляются только файлы программы; сама папка — только если пуста
// (чужие файлы пользователя остаются вместе с ней).
procedure RemoveOldProgram;
begin
  if (PrevDir = '') or not DirExists(PrevDir) then
    Exit;
  // Та же папка под другим путём (junction, subst, сетевой диск): там уже новая программа.
  if FileExists(PrevDir + '\SparrowTorrent.exe') then
    Exit;
  if CompareText(PrevDir, ExpandConstant('{app}')) <> 0 then
  begin
    DeleteFile(PrevDir + '\TorrentClient.exe');
    DelTree(PrevDir + '\_internal', True, True, True);
    DeleteFile(PrevDir + '\unins000.exe');
    DeleteFile(PrevDir + '\unins000.dat');
    RemoveDir(PrevDir);
  end;
end;

// Ярлыки в папке Dir, ведущие на прежний TorrentClient.exe, переводятся на новый файл.
// Не вышло — не страшно: установка идёт дальше, пользователь поправит ярлык сам.
procedure RepointShortcutsIn(Dir, OldExe, NewExe: String);
var
  Found: TFindRec;
  Shell, Link: Variant;
begin
  try
    Shell := CreateOleObject('WScript.Shell');
    if FindFirst(Dir + '\*.lnk', Found) then
    try
      repeat
        Link := Shell.CreateShortcut(Dir + '\' + Found.Name);
        if CompareText(Link.TargetPath, OldExe) = 0 then
        begin
          Link.TargetPath := NewExe;
          Link.WorkingDirectory := ExpandConstant('{app}');
          Link.IconLocation := NewExe + ',0';
          Link.Save;
        end;
      until not FindNext(Found);
    finally
      FindClose(Found);
    end;
  except
    Log('Shortcuts in ' + Dir + ' were not updated: ' + GetExceptionMessage);
  end;
end;

// Ярлыки пользователя на прежний TorrentClient.exe: закреплённые на панели задач, в
// «Автозагрузке» (иначе программа молча перестанет запускаться с Windows) и на рабочем столе.
procedure RepointShortcuts;
var
  OldExe, NewExe: String;
begin
  if PrevDir = '' then
    Exit;
  OldExe := PrevDir + '\TorrentClient.exe';
  NewExe := ExpandConstant('{app}\SparrowTorrent.exe');
  RepointShortcutsIn(ExpandConstant('{userappdata}\Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar'), OldExe, NewExe);
  RepointShortcutsIn(ExpandConstant('{userstartup}'), OldExe, NewExe);
  RepointShortcutsIn(ExpandConstant('{userdesktop}'), OldExe, NewExe);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    RepointShortcuts;
    RemoveOldProgram;
    // Обновления, скачанные версиями до 0.4.1. Установщик, запущенный оттуда, сейчас занят
    // и удалится при следующем обновлении.
    DelTree(ExpandConstant('{localappdata}\TorrentClient\update'), True, True, True);
    DelTree(ExpandConstant('{localappdata}\TorrentClient\theme'), True, True, True);
    RemoveDir(ExpandConstant('{localappdata}\TorrentClient'));
  end;
end;

// В режиме обновления ждём до 60 с (120 x 500 мс), пока программа не закроется
// (она держит мьютекс TorrentClientRunning). Не закрылась - установку не начинаем.
function InitializeSetup: Boolean;
var
  I: Integer;
begin
  PrevDir := PreviousAppDir;
  Result := True;
  if IsUpdate then
  begin
    I := 0;
    while CheckForMutexes('TorrentClientRunning') and (I < 120) do
    begin
      Sleep(500);
      I := I + 1;
    end;
    Result := not CheckForMutexes('TorrentClientRunning');
  end;
end;

// Скачанные файлы не удаляются ни при каком ответе. Только настройки и список загрузок —
// в новой папке данных и в прежней (до 0.4.1), если она осталась.
// Вопрос — на языке, выбранном при установке.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
  begin
    if MsgBox(CustomMessage('RemoveSettings'),
              mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
    begin
      DelTree(ExpandConstant('{userappdata}\SparrowTorrent'), True, True, True);
      DelTree(ExpandConstant('{userappdata}\TorrentClient'), True, True, True);
    end;
  end;
end;
