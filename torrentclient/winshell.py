"""Windows: удаление в Корзину и пользовательские ассоциации (HKCU)."""
import ctypes
import functools
import os
import sys
import winreg
from ctypes import wintypes

from torrentclient import APP_NAME
from torrentclient.i18n import t

_PROGID = "TorrentClient.torrent"
_DRIVE_REMOTE = 4
_FO_DELETE = 3
_FOF_SILENT = 0x0004
_FOF_NOCONFIRMATION = 0x0010
_FOF_ALLOWUNDO = 0x0040
_FOF_NOERRORUI = 0x0400
# FOF_WANTNUKEWARNING: частично отменяет FOF_NOCONFIRMATION - если элемент
# нельзя поместить в Корзину (например, он больше её размера), Windows
# спрашивает пользователя перед безвозвратным удалением; отказ даёт
# fAnyOperationsAborted, и мы бросаем OSError.
_FOF_WANTNUKEWARNING = 0x4000
_RECYCLE_FLAGS = (
    _FOF_ALLOWUNDO | _FOF_NOCONFIRMATION | _FOF_SILENT | _FOF_NOERRORUI | _FOF_WANTNUKEWARNING
)
# Коды SHFileOperationW, означающие «файл занят или нет доступа»: ERROR_ACCESS_DENIED,
# ERROR_SHARING_VIOLATION (так отвечает занятый файл) и DE_INVALIDFILES 0x7C (так отвечает
# папка с занятым файлом внутри; проверено на Windows 11; этот же код бывает и при неверном
# пути — тогда повтор просто снова не удастся). Для них бросается PermissionError, чтобы
# вызывающий мог повторить.
_BUSY_CODES = {0x5, 0x20, 0x7C}
_EXPLORER_KEY = r"Software\Microsoft\Windows\CurrentVersion"
_SHCNE_ASSOCCHANGED = 0x08000000
_SHCNF_IDLIST = 0
_ASSOCF_NOTRUNCATE = 0x20
_ASSOCSTR_COMMAND = 1


class _SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("wFunc", wintypes.UINT),
        ("pFrom", wintypes.LPCWSTR),
        ("pTo", wintypes.LPCWSTR),
        ("fFlags", ctypes.c_ushort),
        ("fAnyOperationsAborted", wintypes.BOOL),
        ("hNameMappings", ctypes.c_void_p),
        ("lpszProgressTitle", wintypes.LPCWSTR),
    ]


class _SHQUERYRBINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("i64Size", ctypes.c_int64),
        ("i64NumItems", ctypes.c_int64),
    ]


def _shell32():
    return ctypes.WinDLL("shell32", use_last_error=True)


def _kernel32():
    return ctypes.WinDLL("kernel32", use_last_error=True)


def _volume_root(path: str):
    """Корень тома или None для UNC-путей."""
    full = os.path.abspath(path)
    if full.startswith("\\\\"):
        return None
    drive = os.path.splitdrive(full)[0]
    return drive + "\\"


def is_network_path(path: str) -> bool:
    """Путь на сетевом ресурсе: UNC (\\\\сервер\\папка) или буква подключённого сетевого диска.
    Сама проверка к сети не обращается (GetDriveTypeW читает только список дисков), поэтому
    годится, чтобы не трогать недоступную папку в потоке окна. Относительный путь — не сетевой."""
    if not path:
        return False
    if path.startswith(("\\\\", "//")):
        return True
    drive = os.path.splitdrive(path)[0]
    if not drive:
        return False
    k32 = _kernel32()
    k32.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
    k32.GetDriveTypeW.restype = wintypes.UINT
    return k32.GetDriveTypeW(drive + "\\") == _DRIVE_REMOTE


def _volume_guid(root: str) -> str | None:
    """`{GUID}` тома, на котором лежит корень `root` (например, «C:\\»), или None."""
    k32 = _kernel32()
    k32.GetVolumeNameForVolumeMountPointW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR,
                                                      wintypes.DWORD]
    k32.GetVolumeNameForVolumeMountPointW.restype = wintypes.BOOL
    buf = ctypes.create_unicode_buffer(64)
    if not k32.GetVolumeNameForVolumeMountPointW(root, buf, len(buf)):
        return None
    name = buf.value  # \\?\Volume{GUID}\
    start, end = name.find("{"), name.find("}")
    return name[start:end + 1] if 0 <= start < end else None


def _recycling_disabled(root: str, explorer_key: str) -> bool:
    """Корзина отключена: у тома включено «Удалять файлы сразу, не помещая их в Корзину»
    (тогда SHFileOperationW молча удаляет навсегда, несмотря на FOF_ALLOWUNDO) или так велит
    групповая политика. Том, чей GUID не узнать (например, subst), считается без Корзины."""
    policy = _p(explorer_key, "Policies", "Explorer")
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        if _get(hive, policy, "NoRecycleFiles") == 1:
            return True
    guid = _volume_guid(root)
    if guid is None:
        return True
    volume = _p(explorer_key, "Explorer", "BitBucket", "Volume", guid)
    return _get(winreg.HKEY_CURRENT_USER, volume, "NukeOnDelete") == 1


def has_recycle_bin(path: str, explorer_key: str = _EXPLORER_KEY) -> bool:
    """Попадут ли файлы с этого пути в Корзину. `explorer_key` подменяется в тестах."""
    root = _volume_root(path)
    if root is None:
        return False
    k32 = _kernel32()
    k32.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
    k32.GetDriveTypeW.restype = wintypes.UINT
    if k32.GetDriveTypeW(root) == _DRIVE_REMOTE:
        return False
    sh = _shell32()
    sh.SHQueryRecycleBinW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(_SHQUERYRBINFO)]
    sh.SHQueryRecycleBinW.restype = ctypes.c_long
    info = _SHQUERYRBINFO()
    info.cbSize = ctypes.sizeof(info)
    if sh.SHQueryRecycleBinW(root, ctypes.byref(info)) != 0:
        return False
    return not _recycling_disabled(root, explorer_key)


def move_to_recycle_bin(paths: list[str]) -> None:
    """Отправляет пути в Корзину. При любой неудаче бросает OSError (если файлы заняты —
    PermissionError), безвозвратно не удаляет никогда."""
    if not paths:
        return
    full = [os.path.abspath(p) for p in paths]
    for p in full:
        if not os.path.lexists(p):
            raise FileNotFoundError(t("recycle.not_found", path=p))
        if not has_recycle_bin(p):
            raise OSError(t("recycle.no_bin", path=p))
    op = _SHFILEOPSTRUCTW()
    op.wFunc = _FO_DELETE
    op.pFrom = "\0".join(full) + "\0\0"
    op.fFlags = _RECYCLE_FLAGS
    sh = _shell32()
    sh.SHFileOperationW.argtypes = [ctypes.POINTER(_SHFILEOPSTRUCTW)]
    sh.SHFileOperationW.restype = ctypes.c_int
    rc = sh.SHFileOperationW(ctypes.byref(op))
    if rc in _BUSY_CODES:
        raise PermissionError(t("recycle.busy", code=f"0x{rc:X}"))
    if rc != 0:
        raise OSError(t("recycle.failed_code", code=f"0x{rc:X}"))
    if op.fAnyOperationsAborted:
        raise OSError(t("recycle.aborted"))
    for p in full:
        if os.path.lexists(p):
            raise OSError(t("recycle.failed_path", path=p))


def launch_command() -> str:
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" "%1"'
    pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return f'"{pythonw}" -m torrentclient "%1"'


def _p(*parts):
    return chr(92).join(parts)


def _set(root, sub, name, value, kind=winreg.REG_SZ):
    with winreg.CreateKeyEx(root, sub, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, name, 0, kind, value)


def _get(root, sub, name=""):
    try:
        with winreg.OpenKey(root, sub) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


def _delete_tree(root, sub):
    try:
        k = winreg.OpenKey(root, sub, 0, winreg.KEY_ALL_ACCESS)
    except FileNotFoundError:
        return
    with k:
        while True:
            try:
                child = winreg.EnumKey(k, 0)
            except OSError:
                break
            _delete_tree(k, child)
    winreg.DeleteKey(root, sub)


def _delete_if_empty(root, sub):
    try:
        with winreg.OpenKey(root, sub) as k:
            subkeys, values, _ = winreg.QueryInfoKey(k)
    except FileNotFoundError:
        return
    if subkeys == 0 and values == 0:
        winreg.DeleteKey(root, sub)


def _notify():
    sh = _shell32()
    sh.SHChangeNotify.argtypes = [ctypes.c_long, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
    sh.SHChangeNotify.restype = None
    sh.SHChangeNotify(_SHCNE_ASSOCCHANGED, _SHCNF_IDLIST, None, None)


def register_associations(exe_command: str, classes_key: str = r"Software\Classes") -> None:
    """Регистрирует ProgID и обработчик magnet. `.torrent` по умолчанию указывает на нас, только
    если там пусто или уже мы: чужой выбор не перезаписывается (его меняет пользователь в
    «Приложениях по умолчанию»; выбор там, UserChoice, всё равно главнее этого значения)."""
    hkcu = winreg.HKEY_CURRENT_USER
    c = classes_key
    _set(hkcu, _p(c, _PROGID), "", t("assoc.file_type", app=APP_NAME))
    _set(hkcu, _p(c, _PROGID, "shell", "open", "command"), "", exe_command)
    _set(hkcu, _p(c, ".torrent", "OpenWithProgids"), _PROGID, "", winreg.REG_SZ)
    if _get(hkcu, _p(c, ".torrent")) in (None, "", _PROGID):
        _set(hkcu, _p(c, ".torrent"), "", _PROGID)
    _set(hkcu, _p(c, "magnet"), "", "URL:Magnet Protocol")
    _set(hkcu, _p(c, "magnet"), "URL Protocol", "")
    _set(hkcu, _p(c, "magnet", "shell", "open", "command"), "", exe_command)
    _notify()


def associations_registered(exe_command: str, classes_key: str = r"Software\Classes") -> bool:
    hkcu = winreg.HKEY_CURRENT_USER
    c = classes_key
    return (
        _get(hkcu, _p(c, _PROGID, "shell", "open", "command")) == exe_command
        and _get(hkcu, _p(c, ".torrent", "OpenWithProgids"), _PROGID) is not None
        and _get(hkcu, _p(c, "magnet", "shell", "open", "command")) == exe_command
    )


def registered_command(classes_key: str = r"Software\Classes") -> str | None:
    """Команда открытия нашего ProgID или None, если он не зарегистрирован."""
    return _get(winreg.HKEY_CURRENT_USER, _p(classes_key, _PROGID, "shell", "open", "command"))


def command_exe(command: str) -> str | None:
    """Путь к программе из команды открытия: в кавычках (`"…x.exe" "%1"`) или без них."""
    command = command.strip()
    if command.startswith('"'):
        end = command.find('"', 1)
        return (command[1:end] or None) if end > 0 else None
    return command.split(" ", 1)[0] or None


_OLD_EXE_NAME = "torrentclient.exe"  # имя файла программы до 0.4.1


def repair_associations(exe_command: str, classes_key: str = r"Software\Classes") -> bool:
    """После переименования файла программы (0.4.1) ассоциация может вести на прежний
    `TorrentClient.exe` или на удалённый файл — тогда двойной щелчок по .torrent не работает.
    Чинится только наше: команда ProgID и обработчик magnet, если он всё ещё на прежней
    команде (чужой не трогается); ProgID не зарегистрирован — ничего не создаётся.
    Возвращает, было ли что-то исправлено."""
    hkcu = winreg.HKEY_CURRENT_USER
    c = classes_key
    old = registered_command(c)
    if old is None or old == exe_command:
        return False
    exe = command_exe(old)
    if exe and os.path.isfile(exe) and os.path.basename(exe).lower() != _OLD_EXE_NAME:
        return False  # ведёт на существующую программу с другим именем — её выбор
    magnet = _p(c, "magnet", "shell", "open", "command")
    if _get(hkcu, magnet) == old:
        _set(hkcu, magnet, "", exe_command)
    _set(hkcu, _p(c, _PROGID, "shell", "open", "command"), "", exe_command)
    _notify()
    return True


def unregister_associations(classes_key: str = r"Software\Classes") -> None:
    """Удаляет только свои ключи; чужой обработчик magnet не трогает."""
    hkcu = winreg.HKEY_CURRENT_USER
    c = classes_key
    ours = _get(hkcu, _p(c, _PROGID, "shell", "open", "command"))
    if ours is not None and _get(hkcu, _p(c, "magnet", "shell", "open", "command")) == ours:
        _delete_tree(hkcu, _p(c, "magnet"))
    _delete_tree(hkcu, _p(c, _PROGID))
    progids = _p(c, ".torrent", "OpenWithProgids")
    try:
        with winreg.OpenKey(hkcu, progids, 0, winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k, _PROGID)
    except FileNotFoundError:
        pass
    _delete_if_empty(hkcu, progids)
    if _get(hkcu, _p(c, ".torrent")) == _PROGID:
        with winreg.OpenKey(hkcu, _p(c, ".torrent"), 0, winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k, "")
    _delete_if_empty(hkcu, _p(c, ".torrent"))
    _notify()


def _assoc_command(ext: str) -> str | None:
    """Команда, которой Windows сейчас открывает файлы `ext` (с учётом выбора пользователя в
    «Приложениях по умолчанию»), или None, если её нет. Только чтение."""
    shlwapi = ctypes.WinDLL("shlwapi", use_last_error=True)
    shlwapi.AssocQueryStringW.argtypes = [ctypes.c_uint, ctypes.c_uint, wintypes.LPCWSTR,
                                          wintypes.LPCWSTR, wintypes.LPWSTR,
                                          ctypes.POINTER(wintypes.DWORD)]
    shlwapi.AssocQueryStringW.restype = ctypes.c_long
    buf = ctypes.create_unicode_buffer(4096)
    size = wintypes.DWORD(len(buf))
    if shlwapi.AssocQueryStringW(_ASSOCF_NOTRUNCATE, _ASSOCSTR_COMMAND, ext, "open", buf,
                                 ctypes.byref(size)) != 0:
        return None
    return buf.value or None


def is_default_torrent_handler(exe_command: str) -> bool:
    """Открывает ли Windows `.torrent` командой `exe_command`. Если узнать не удалось — False
    (тогда пользователю показывают выбор приложений: лишний раз, но не «молча не наш»)."""
    current = _assoc_command(".torrent")
    return current is not None and current.strip().casefold() == exe_command.strip().casefold()


def open_default_apps_settings() -> None:
    os.startfile("ms-settings:defaultapps")


# --- Оформление окон (DWM) ---

_DWMWA_USE_IMMERSIVE_DARK_MODE = 20
_DWMWA_WINDOW_CORNER_PREFERENCE = 33
_DWMWA_BORDER_COLOR = 34
_DWMWCP_ROUND = 2


@functools.cache
def _dwm_set_window_attribute():
    """DwmSetWindowAttribute из dwmapi; загружается один раз (окна показываются часто)."""
    func = ctypes.WinDLL("dwmapi").DwmSetWindowAttribute
    func.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
    func.restype = ctypes.c_long
    return func


def _dwm_set(hwnd: int, attribute: int, value: int) -> bool:
    """DwmSetWindowAttribute с 4-байтовым значением. Ошибки (нет окна, старая Windows, нет
    dwmapi) игнорируются: оформление окна не стоит падения программы."""
    if not hwnd:
        return False
    try:
        data = wintypes.DWORD(value)
        return _dwm_set_window_attribute()(hwnd, attribute, ctypes.byref(data),
                                           ctypes.sizeof(data)) == 0
    except (OSError, AttributeError, ctypes.ArgumentError):
        return False


def set_dark_title_bar(hwnd: int, dark: bool) -> bool:
    """Тёмный или светлый заголовок окна (Windows 10 20H1+ и 11). True, если Windows приняла."""
    return _dwm_set(hwnd, _DWMWA_USE_IMMERSIVE_DARK_MODE, 1 if dark else 0)


def set_popup_frame(hwnd: int, border: str) -> bool:
    """Всплывающее окно (меню, список, подсказка): скруглённые углы и рамка цвета `border`
    (`#rrggbb`). Работает в Windows 11; в Windows 10 ничего не меняет."""
    r, g, b = int(border[1:3], 16), int(border[3:5], 16), int(border[5:7], 16)
    rounded = _dwm_set(hwnd, _DWMWA_WINDOW_CORNER_PREFERENCE, _DWMWCP_ROUND)
    colored = _dwm_set(hwnd, _DWMWA_BORDER_COLOR, r | (g << 8) | (b << 16))
    return rounded and colored
