; Установщик «Воробья» (внутреннее имя TorrentClient). Версия передаётся ключом: ISCC /DAppVersion=0.1.0
#ifndef AppVersion
  #error Передайте версию: ISCC /DAppVersion=<версия> installer\TorrentClient.iss
#endif

[Setup]
; AppId сгенерирован один раз и НИКОГДА не меняется: по нему установка поверх старой
; распознаёт уже установленную программу. Другой GUID сломает обновление.
AppId={{B1EBC391-4E5D-4FE2-B002-8F9A9B9D77DB}
AppName=Воробей
AppVersion={#AppVersion}
PrivilegesRequired=lowest
; При PrivilegesRequired=lowest {autopf} — %LOCALAPPDATA%\Programs.
DefaultDirName={autopf}\TorrentClient
DisableProgramGroupPage=yes
CloseApplications=yes
; Программа держит этот мьютекс, пока работает (single_instance.RUNNING_MUTEX). По нему и
; установщик, и программа удаления просят закрыть программу: Restart Manager
; (CloseApplications) помогает только с файлами, которые установщик заменяет.
AppMutex=TorrentClientRunning
OutputDir=..\dist
OutputBaseFilename=TorrentClient-Setup-{#AppVersion}
SetupIconFile=..\torrentclient\ui\icon.ico
UninstallDisplayIcon={app}\TorrentClient.exe
WizardStyle=modern
Compression=lzma2
SolidCompression=yes

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; Flags: unchecked
Name: "associate"; Description: "Открывать .torrent и magnet-ссылки этой программой"

[InstallDelete]
; Файлы прежней версии PyInstaller, которых нет в новой, иначе копились бы от обновления к обновлению.
Type: filesandordirs; Name: "{app}\_internal"
; Ярлыки 0.2.x назывались «TorrentClient»; новые — «Воробей». Старые убираем, чтобы не было двух.
Type: files; Name: "{autoprograms}\TorrentClient.lnk"
Type: files; Name: "{autodesktop}\TorrentClient.lnk"

[Files]
Source: "..\dist\TorrentClient\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Воробей"; Filename: "{app}\TorrentClient.exe"
Name: "{autodesktop}\Воробей"; Filename: "{app}\TorrentClient.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\TorrentClient.exe"; Parameters: "--register-associations"; Tasks: associate; Flags: runhidden waituntilterminated
Filename: "{app}\TorrentClient.exe"; Description: "Запустить «Воробей»"; Flags: nowait postinstall skipifsilent
; Режим обновления (/UPDATE): после тихой установки запускаем новую версию сами.
Filename: "{app}\TorrentClient.exe"; Flags: nowait; Check: IsUpdate

[UninstallDelete]
; Скачанные обновления (около 40 МБ) не должны оставаться после удаления.
Type: filesandordirs; Name: "{localappdata}\TorrentClient\update"

[UninstallRun]
Filename: "{app}\TorrentClient.exe"; Parameters: "--unregister-associations"; Flags: runhidden waituntilterminated; RunOnceId: "UnregisterAssoc"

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

// В режиме обновления ждём до 60 с (120 x 500 мс), пока программа не закроется
// (она держит мьютекс TorrentClientRunning). Не закрылась - установку не начинаем.
function InitializeSetup: Boolean;
var
  I: Integer;
begin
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

// Скачанные файлы не удаляются ни при каком ответе. Только настройки и список загрузок.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
  begin
    if MsgBox('Удалить настройки и список загрузок? Скачанные файлы останутся на месте.',
              mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      DelTree(ExpandConstant('{userappdata}\TorrentClient'), True, True, True);
  end;
end;
