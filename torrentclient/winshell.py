"""Windows: удаление в Корзину и пользовательские ассоциации (HKCU)."""
import ctypes
import os
import sys
import winreg
from ctypes import wintypes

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
            raise FileNotFoundError(f"Не найден путь: {p}")
        if not has_recycle_bin(p):
            raise OSError(f"Для {p} нет Корзины, удаление отменено")
    op = _SHFILEOPSTRUCTW()
    op.wFunc = _FO_DELETE
    op.pFrom = "\0".join(full) + "\0\0"
    op.fFlags = _RECYCLE_FLAGS
    sh = _shell32()
    sh.SHFileOperationW.argtypes = [ctypes.POINTER(_SHFILEOPSTRUCTW)]
    sh.SHFileOperationW.restype = ctypes.c_int
    rc = sh.SHFileOperationW(ctypes.byref(op))
    if rc in _BUSY_CODES:
        raise PermissionError(f"Файлы заняты, не удалось переместить в Корзину (код 0x{rc:X})")
    if rc != 0:
        raise OSError(f"Не удалось переместить в Корзину (код 0x{rc:X})")
    if op.fAnyOperationsAborted:
        raise OSError("Перемещение в Корзину прервано")
    for p in full:
        if os.path.lexists(p):
            raise OSError(f"Не удалось переместить в Корзину: {p}")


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
    hkcu = winreg.HKEY_CURRENT_USER
    c = classes_key
    _set(hkcu, _p(c, _PROGID), "", "Torrent-файл")
    _set(hkcu, _p(c, _PROGID, "shell", "open", "command"), "", exe_command)
    _set(hkcu, _p(c, ".torrent", "OpenWithProgids"), _PROGID, "", winreg.REG_SZ)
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
    _delete_if_empty(hkcu, _p(c, ".torrent"))
    _notify()


def open_default_apps_settings() -> None:
    os.startfile("ms-settings:defaultapps")
