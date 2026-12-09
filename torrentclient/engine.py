"""Движок: обёртка над одной libtorrent.session. Единственный модуль, импортирующий libtorrent.

Особенности Python-API libtorrent 2.1.3, на которые опирается код:
- `settings_pack` в Python недоступен: настройки передаются словарём
  в `lt.session({...})` и `session.apply_settings(dict)`.
- Устаревшие вызовы (дают DeprecationWarning) не используются: `session.status()`,
  `torrent_info.files()`. Скорости суммируются по торрентам, число DHT-узлов берётся
  из `post_session_stats()` → `session_stats_alert.values["dht.dht_nodes"]`,
  `.torrent` читается через `load_torrent_buffer()`, список файлов — через `ti.layout()`.
- Торренты 2.x бывают гибридными (v1+v2) и содержат pad-файлы. Список приоритетов
  относится только к обычным файлам, pad-файлы пропускаются.
- `tid` — hex v1-хеша (как в `magnet:?xt=urn:btih:`), для чистого v2 — первые 40 знаков v2-хеша.
- Флаги `auto_managed` + `paused` означают «в очереди»: такой торрент сессия запустит сама.
  Поэтому добавление с `start=False` и `pause()` ставят `paused` и снимают `auto_managed`.
- Методы, принимающие список `tids`, пропускают неизвестные: торрент мог быть удалён между
  выбором в интерфейсе и действием. `files()`, `trackers()`, `peers()` для них возвращают `[]`.
- Данные возобновления: `save_resume_data()` → `save_resume_data_alert` → `write_resume_data_buf`.
  Ответ приходит не сразу; если торрент за это время удалён или добавлен заново, ответ
  выбрасывается (иначе удалённый торрент вернулся бы после перезапуска). Ответ на запрос,
  сделанный сразу после `prioritize_files`, содержит прежние приоритеты: их заменяют
  запрошенные из `_pending_prio`. Торрент, восстановленный из данных возобновления, сначала
  проверяет их (`checking_resume_data`); полной перепроверки файлов при этом нет.
- Отдельная папка торрента делается переименованием файлов: `atp.renamed_files` до добавления,
  `handle.rename_file` после прихода сведений (magnet). `ti.layout().file_path(i)`
  переименований не видит, настоящий путь — `handle.get_renamed_files().file_path(layout, i)`.
  Переименования хранятся в данных возобновления, поэтому при восстановлении правило не нужно.
- `meta.json` (`Storage.load_meta`) читается один раз при запуске и записывается при каждом
  изменении; для magnet-ссылки там лежит выбор `subfolder` и признак `subfolder_applied`,
  для торрента с заданным приоритетом — `priority` (нет записи — «обычный»; при добавлении
  обычный не записывается, чтобы данные 0.2.1 не менялись без надобности).
- Программы в торрентах (с 0.5.0, см. `safety`): номера файлов, снятых правилом и ещё снятых, —
  `skipped_programs` в `meta.json`. У `.torrent` их снимает окно добавления, у magnet-ссылки —
  движок, когда приходят сведения (`skip_programs` при добавлении, `skip_programs_applied`
  после: правило применяется один раз, а magnet-ссылки до 0.5.0 не трогаются). Торрент из
  одних программ правило ставит на паузу (`programs_paused`).
- Приоритет торрента — это порядок очереди сессии: `queue_position_set` в 2.1.3 нет, поэтому
  торренты по очереди отправляются в конец (`queue_position_bottom`) в нужном порядке. Скорость
  приоритет не меняет. Раздаваемые торренты в очереди загрузок не стоят (`queue_position` −1).
"""

from __future__ import annotations

import logging
import os
import random
import time
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Literal

import libtorrent as lt

from torrentclient import categories, i18n, media, safety, secret, winshell
from torrentclient.settings import Settings
from torrentclient.storage import Storage

log = logging.getLogger(__name__)

DHT_BOOTSTRAP_NODES = "dht.libtorrent.org:25401,dht.transmissionbt.com:6881"
PORT_RANGE = (49152, 65000)
# Magnet-ссылка добавляется с приоритетом «пропустить» у первых стольких файлов: libtorrent
# начинает качать сразу, как придут сведения, — раньше, чем `poll()` увидит их и снимет
# программы. Лишние значения libtorrent отбрасывает, файлы сверх этого числа получают
# «обычный» (у таких огромных торрентов программа могла бы начать качаться до правила).
MAGNET_HOLD_FILES = 10000

_PAUSED = int(lt.torrent_flags.paused)
_AUTO_MANAGED = int(lt.torrent_flags.auto_managed)
_CHECKING = {
    lt.torrent_status.checking_files,
    lt.torrent_status.checking_resume_data,
    lt.torrent_status.queued_for_checking,
}
_COMPLETE = {lt.torrent_status.seeding, lt.torrent_status.finished}
# flush_disk_cache: в данных возобновления не должно быть кусков, ещё не записанных на диск.
_SAVE_FLAGS = lt.torrent_handle.save_info_dict | lt.torrent_handle.flush_disk_cache

# Как часто poll() сохраняет данные возобновления изменившихся торрентов, секунды.
SAVE_INTERVAL = 60.0
# Сколько при запуске ждать, пока восстановленные торренты проверят данные возобновления, секунды.
RESTORE_WAIT = 5.0

Priority = Literal["high", "normal", "low"]
_PRIORITY_RANK: dict[str, int] = {"high": 0, "normal": 1, "low": 2}
# Сколько секунд после повышения торрента ушедший в очередь считается потеснённым им.
DISPLACE_WINDOW = 10.0

State = Literal["metadata", "checking", "downloading", "seeding", "paused", "queued", "error"]
ErrorKind = Literal["", "no_access", "not_found", "disk_full", "other"]

# Вид ошибки по (категория, код). system — коды Windows: 5 ERROR_ACCESS_DENIED,
# 2/3 ERROR_FILE/PATH_NOT_FOUND (3 — и для несуществующего диска), 267 ERROR_DIRECTORY
# (на месте папки сохранения лежит файл; проверено на libtorrent 2.1.3), 112 ERROR_DISK_FULL,
# 39 ERROR_HANDLE_DISK_FULL. generic — errno: 13 EACCES, 2 ENOENT, 28 ENOSPC.
_ERROR_KINDS: dict[tuple[str, int], ErrorKind] = {
    ("system", 5): "no_access",
    ("system", 2): "not_found",
    ("system", 3): "not_found",
    ("system", 267): "not_found",
    ("system", 112): "disk_full",
    ("system", 39): "disk_full",
    ("generic", 13): "no_access",
    ("generic", 2): "not_found",
    ("generic", 28): "disk_full",
}


def error_kind(value: int, category: str) -> ErrorKind:
    """Вид ошибки торрента для интерфейса: 0 — нет ошибки, незнакомая — `other`."""
    if not value:
        return ""
    return _ERROR_KINDS.get((category, value), "other")


# Торрент «только по ссылке»: не объявляется ни в DHT, ни в домашней сети, ни между участниками;
# трекеров нет. Друг подключается напрямую по адресу из ссылки (x.pe).
_HIDDEN = (int(lt.torrent_flags.disable_dht) | int(lt.torrent_flags.disable_lsd)
           | int(lt.torrent_flags.disable_pex))
SHARE_RETRY = 5.0  # с, как часто звать адреса из ссылки, пока соединения нет
SHARE_MARK = "x.sparrow=private"  # пометка ссылки «только по ссылке» (другие программы её пропустят)


class ShareCancelled(Exception):
    """Создание торрента для «Поделиться» отменено."""


def make_share_torrent(path: str, progress=None, cancelled=None) -> bytes:
    """.torrent из файла или папки `path` (без трекеров). `progress(доля)` — по мере подсчёта;
    `cancelled()` → True прерывает подсчёт (`ShareCancelled`)."""
    src = Path(path)
    ct = lt.create_torrent(lt.list_files(str(src)))
    pieces = max(ct.num_pieces(), 1)

    def step(index: int) -> None:
        if cancelled is not None and cancelled():
            raise ShareCancelled()
        if progress is not None:
            progress((index + 1) / pieces)

    try:
        lt.set_piece_hashes(ct, str(src.parent), step)
    except ShareCancelled:
        raise
    except RuntimeError:
        if cancelled is not None and cancelled():
            raise ShareCancelled() from None
        raise
    return lt.bencode(ct.generate())


def _absolute(path: str) -> bool:
    """Полный путь с диском (или UNC): только в такую папку можно переносить файлы."""
    return bool(path) and Path(path).is_absolute()


def _order_meta(category: str | None, target_dir: str | None, incomplete: bool) -> dict:
    """Ключи meta.json порядка в файлах: категория ("auto" — по приходе сведений), папка
    назначения и «качается во временной папке»."""
    out: dict = {}
    if category:
        out["category"] = category
    if target_dir:
        out["target_dir"] = target_dir
    if incomplete:
        out["incomplete"] = True
    return out


class AlreadyAddedError(Exception):
    def __init__(self, tid: str) -> None:
        super().__init__(f"Torrent already added: {tid}")
        self.tid = tid


@dataclass(frozen=True)
class TorrentView:
    tid: str
    name: str
    total_size: int
    progress: float  # 0..1
    state: State
    down_rate: int
    up_rate: int
    seeds: int
    peers: int
    seeds_total: int
    peers_total: int
    eta: int | None
    ratio: float
    added: int
    save_path: str
    error: str
    error_kind: ErrorKind = ""
    priority: Priority = "normal"
    # Имя торрента, который потеснил этот в очередь («Продолжит после „…“»); иначе "".
    waiting_for: str = ""
    # Раздача остановлена правилом «Раздавать до…» (карточка: «Раздача завершена»).
    seed_done: bool = False
    # «Смотреть, пока качается»: "" — не включено, "preparing" — начало ещё качается,
    # "ready" — можно открыть в проигрывателе.
    stream: Literal["", "preparing", "ready"] = ""
    stream_ready: float = 0.0  # доля готового начала и конца файла (0..1)
    # «Поделиться с друзьями» (0.6.0): торрент «только по ссылке» (нигде не объявляется);
    # own_share — создан здесь из своих файлов.
    private_share: bool = False
    own_share: bool = False
    # Порядок в файлах (0.6.1): категория (id) и идёт ли перенос файлов.
    category: str | None = None
    moving: bool = False


# Приоритеты файлов libtorrent: высокий, обычный, низкий, пропустить.
FILE_PRIORITIES = (7, 4, 1, 0)


@dataclass(frozen=True)
class FileView:
    index: int  # номер среди обычных файлов (без pad-файлов), как в списке приоритетов
    path: str  # путь внутри торрента
    size: int
    progress: float  # 0..1
    priority: int  # одно из FILE_PRIORITIES

    @property
    def wanted(self) -> bool:
        return self.priority > 0


@dataclass(frozen=True)
class TrackerView:
    url: str
    status: str


@dataclass(frozen=True)
class PeerView:
    address: str  # ip:port
    client: str
    down_rate: int
    up_rate: int
    progress: float  # 0..1


@dataclass(frozen=True)
class TorrentFinished:
    tid: str
    name: str


@dataclass(frozen=True)
class TorrentErrored:
    tid: str
    message: str


@dataclass(frozen=True)
class MetadataReceived:
    tid: str


@dataclass(frozen=True)
class TorrentRemoved:
    tid: str


@dataclass(frozen=True)
class StorageMoved:
    """Файлы торрента перенесены в `path`."""
    tid: str
    path: str


@dataclass(frozen=True)
class StorageMoveFailed:
    """Перенести не удалось — торрент остался на прежнем месте. `kind` (0.6.3): `exists` (в
    папке уже есть файлы с такими именами), `disk_full`, `no_access`, `not_found`, `other`
    (тогда текст — `message`)."""
    tid: str
    message: str
    kind: str = "other"


@dataclass(frozen=True)
class ProgramsSkipped:
    """Правило сняло программы у magnet-ссылки, когда пришли сведения."""
    tid: str
    name: str
    count: int  # сколько программ снято
    disguised: int  # из них маскирующихся


Event = (TorrentFinished | TorrentErrored | MetadataReceived | TorrentRemoved | ProgramsSkipped
         | StorageMoved | StorageMoveFailed)


def _endpoint(address: str, port: int) -> str:
    return f"[{address}]:{port}" if ":" in address else f"{address}:{port}"


def _privacy_pack(s: Settings, bind: list[str] | None, proxy_password: str) -> dict:
    """«Скрыть мой адрес». VPN — слушать и соединяться только с адресов подключения (нет адресов —
    с 127.0.0.1: наружу ничего не уходит). Прокси — всё через SOCKS5 (мимо него libtorrent
    ничего не шлёт). В обоих режимах проброс порта и поиск в локальной сети выключены."""
    port = s.listen_port
    out: dict = {"anonymous_mode": s.anonymous_mode, "outgoing_interfaces": "",
                 "proxy_type": int(lt.proxy_type_t.none), "proxy_hostname": "",
                 "proxy_port": 0, "proxy_username": "", "proxy_password": ""}
    if s.hide_mode in ("vpn", "proxy"):
        out |= {"enable_upnp": False, "enable_natpmp": False, "enable_lsd": False}
    if s.hide_mode == "vpn":
        addresses = list(bind) if bind else ["127.0.0.1"]
        out["listen_interfaces"] = ",".join(_endpoint(a, port) for a in addresses)
        out["outgoing_interfaces"] = ",".join(addresses)
    elif s.hide_mode == "proxy":
        kind = lt.proxy_type_t.socks5_pw if s.proxy_user else lt.proxy_type_t.socks5
        out |= {"proxy_type": int(kind), "proxy_hostname": s.proxy_host,
                "proxy_port": s.proxy_port, "proxy_username": s.proxy_user,
                "proxy_password": proxy_password if s.proxy_user else "",
                # Имена трекеров разрешает прокси: иначе DNS-запросы выдают, куда идёт обмен.
                "proxy_hostnames": True, "proxy_peer_connections": True,
                "proxy_tracker_connections": True}
    return out


def _settings_pack(s: Settings, bind: list[str] | None = None, proxy_password: str = "",
                   quiet: bool = False) -> dict:
    """Настройки сессии из Settings. Лимиты и размеры очередей приводятся к допустимым границам.
    `bind` — адреса VPN-подключения (режим «Через VPN»), `proxy_password` — расшифрованный пароль,
    `quiet` — тихий режим: ограничения скорости — тихие (`quiet_down_kib`/`quiet_up_kib`).

    Порт не проверяется: его заранее приводит `Engine._ensure_port`.
    """
    port = s.listen_port
    enc = lt.enc_policy.forced if s.encryption == "require" else lt.enc_policy.enabled
    return {
        "listen_interfaces": f"0.0.0.0:{port},[::]:{port}",
        "enable_dht": s.enable_dht,
        "enable_lsd": s.enable_lsd,
        "enable_upnp": s.enable_upnp,
        "enable_natpmp": s.enable_upnp,
        "dht_bootstrap_nodes": DHT_BOOTSTRAP_NODES,
        "out_enc_policy": int(enc),
        "in_enc_policy": int(enc),
        "allowed_enc_level": int(lt.enc_level.both),
        "download_rate_limit": max(0, s.quiet_down_kib if quiet else s.download_limit_kib) * 1024,
        "upload_rate_limit": max(0, s.quiet_up_kib if quiet else s.upload_limit_kib) * 1024,
        "active_downloads": max(1, s.max_active_downloads),
        "active_seeds": max(1, s.max_active_seeds),
        "active_limit": max(1, s.max_active_total),
        "connections_limit": 500,
        "unchoke_slots_limit": 20,
        # Как у qBittorrent по умолчанию (src/base/bittorrent/sessionimpl.cpp, loadLTSettings),
        # где значение libtorrent 2.1.3 ниже. parse_magnet_uri кладёт каждый &tr= в свой уровень:
        # без announce_to_all_tiers magnet-ссылка опрашивала бы только первый ответивший трекер.
        "announce_to_all_tiers": True,
        "announce_to_all_trackers": False,
        "file_pool_size": 100,
        "checking_mem_usage": 32 * 64,  # 32 МиБ блоками по 16 КиБ
        "active_tracker_limit": -1,
        "active_dht_limit": -1,
        "active_lsd_limit": -1,
        "send_buffer_watermark": 4096 * 1024,
        "send_buffer_low_watermark": 128 * 1024,
        "send_buffer_watermark_factor": 100,
        "rate_limit_ip_overhead": False,
        # Сколько при выходе ждать ответа трекеров на «остановлен», секунды.
        "stop_tracker_timeout": 2,
        "min_reconnect_time": 60,  # см. Engine._fast_reconnect
        # TorrentFinished ждёт два alert'а подряд, а категория peer даёт их много: без запаса
        # переполненная очередь молча теряет события.
        "alert_queue_size": 10000,
        "alert_mask": int(
            lt.alert_category.status
            | lt.alert_category.error
            | lt.alert_category.storage
            | lt.alert_category.port_mapping
            | lt.alert_category.peer
        ),
    } | _privacy_pack(s, bind, proxy_password)


def _state(st) -> State:
    # Ошибка проверяется первой: при ошибке диска libtorrent ставит торрент на паузу,
    # и без этого он выглядел бы «на паузе» или «в очереди».
    if st.errc.value():
        return "error"
    if not st.has_metadata:
        return "metadata"
    if st.flags & _PAUSED:
        return "queued" if st.flags & _AUTO_MANAGED else "paused"
    if st.state in _CHECKING:
        return "checking"
    if st.state in _COMPLETE:
        return "seeding"
    return "downloading"


# «Файл уже есть»: errno EEXIST и коды Windows ERROR_FILE_EXISTS / ERROR_ALREADY_EXISTS.
_EXISTS = {("generic", 17), ("system", 80), ("system", 183)}


def _all_wanted_done(st) -> bool:
    """Скачано всё выбранное (и что-то выбрано). У magnet-ссылки до сведений все файлы
    «пропущены», и libtorrent зовёт это «готово»: переносить нечего."""
    return (st is not None and st.has_metadata and st.total_wanted > 0
            and st.total_wanted_done >= st.total_wanted)


def _move_error_kind(error) -> str:
    """Вид ошибки переноса для текста на языке программы (0.6.3)."""
    try:
        key = (error.category().name(), error.value())
    except (AttributeError, RuntimeError):
        return "other"
    if key in _EXISTS:
        return "exists"
    kind = _ERROR_KINDS.get(key, "other")
    return kind if kind in ("disk_full", "no_access", "not_found") else "other"


def _check_priority(priority: str) -> None:
    if priority not in _PRIORITY_RANK:
        raise ValueError(f"priority: bad priority {priority!r}")


def _tid(ih) -> str:
    return str(ih.v1) if ih.has_v1() else str(ih.v2)[:40]


def _candidate_tids(ih) -> list[str]:
    out = []
    if ih.has_v1():
        out.append(str(ih.v1))
    if ih.has_v2():
        out.append(str(ih.v2)[:40])
    return out


SEED_LIMIT_SECONDS = {"24h": 24 * 3600, "7d": 7 * 24 * 3600}


def seed_limit_reached(limit: str, uploaded: int, wanted: int, seeding_seconds: int) -> bool:
    """«Раздавать до…»: «ratio1» — отдано не меньше размера выбранных файлов (а не скачанного:
    торрент, найденный на диске проверкой, скачал ≈ 0); «24h»/«7d» — время раздачи."""
    if limit == "ratio1":
        return wanted > 0 and uploaded >= wanted
    seconds = SEED_LIMIT_SECONDS.get(limit)
    return seconds is not None and seeding_seconds >= seconds


def _view(tid: str, st, priority: Priority = "normal", waiting_for: str = "",
          seed_done: bool = False, stream: str = "", stream_ready: float = 0.0,
          private_share: bool = False, own_share: bool = False, category: str | None = None,
          moving: bool = False) -> TorrentView:
    rate = st.download_payload_rate
    remaining = st.total_wanted - st.total_wanted_done
    return TorrentView(
        tid=tid,
        name=st.name or tid,
        total_size=st.total_wanted,
        progress=st.progress,
        state=_state(st),
        down_rate=rate,
        up_rate=st.upload_payload_rate,
        seeds=st.num_seeds,
        peers=st.num_peers - st.num_seeds,
        seeds_total=max(st.num_complete, st.list_seeds),
        peers_total=max(st.num_incomplete, st.list_peers - st.list_seeds),
        eta=remaining // rate if rate > 0 and remaining > 0 else None,
        ratio=st.all_time_upload / max(st.all_time_download, 1),
        added=st.added_time,
        save_path=st.save_path,
        error=st.errc.message() if st.errc.value() else "",
        error_kind=error_kind(st.errc.value(), st.errc.category().name()),
        priority=priority,
        waiting_for=waiting_for,
        seed_done=seed_done,
        stream=stream,
        stream_ready=stream_ready,
        private_share=private_share,
        own_share=own_share,
        category=category,
        moving=moving,
    )


def _regular_files(layout) -> list[int]:
    """Индексы обычных файлов в `layout`; pad-файлы пропускаются (на диске их нет)."""
    pad = int(lt.file_storage.flag_pad_file)
    return [i for i in range(layout.num_files()) if not int(layout.file_flags(i)) & pad]


def _file_priorities(layout, priorities: list[int]) -> list[int]:
    regular = _regular_files(layout)
    if len(priorities) != len(regular):
        raise ValueError(
            f"priorities: expected {len(regular)} values, got {len(priorities)}")
    bad = [p for p in priorities if p not in FILE_PRIORITIES]
    if bad:
        raise ValueError(f"priorities: bad priority {bad[0]!r}")
    prio = [0] * layout.num_files()
    for i, p in zip(regular, priorities):
        prio[i] = p
    return prio


def single_file_folder(name: str) -> str:
    """Имя отдельной папки для торрента из одного файла: имя файла без расширения.
    Windows отбрасывает точки и пробелы в конце имени папки: «a..mkv» → «a.» → «a»."""
    p = Path(name)
    return p.stem.rstrip(". ") or p.name


def _resume_files_present(atp, save_path: str) -> bool:
    """Данные возобновления другой программы можно принять без проверки: каждый файл, в
    котором по ним есть скачанные куски, лежит на месте и нужного размера."""
    pieces = list(atp.have_pieces)
    if not any(pieces):
        return True
    ti = atp.ti
    layout = ti.layout()
    renamed = dict(atp.renamed_files)
    for i in _regular_files(layout):
        size = layout.file_size(i)
        if size == 0:
            continue
        first = ti.map_file(i, 0, 0).piece
        last = ti.map_file(i, size - 1, 0).piece
        if not any(pieces[p] for p in range(first, min(last + 1, len(pieces)))):
            continue
        # Старые версии (libtorrent 1.2) пишут разреженно: недокачанный файл длиной до конца
        # последней скачанной части — нормален. Короче или длиннее полного — нет.
        claimed = max(p for p in range(first, min(last + 1, len(pieces))) if pieces[p])
        needed = min((claimed + 1) * ti.piece_length() - layout.file_offset(i), size)
        path = os.path.join(save_path, renamed.get(i, layout.file_path(i)))
        try:
            actual = os.path.getsize(path)
        except OSError:
            return False
        if not needed <= actual <= size:
            return False
    return True


# Режимы торрента из чужих данных возобновления, которые в Sparrow не видны и не снимаются.
_IMPORT_DROP_FLAGS = (int(lt.torrent_flags.super_seeding) | int(lt.torrent_flags.share_mode)
                      | int(lt.torrent_flags.upload_mode) | int(lt.torrent_flags.seed_mode))


def _root_renames(layout, root: str) -> dict[int, str]:
    """Папка (или одиночный файл) торрента переименована в другой программе: {индекс: путь}."""
    out = {}
    for i in _regular_files(layout):
        parts = Path(layout.file_path(i)).parts
        out[i] = str(Path(root, *parts[1:])) if len(parts) > 1 else root
    return out


def _subfolder_renames(layout, subfolder: bool) -> dict[int, str]:
    """Переименования обычных файлов для режима «отдельная папка»: {индекс: новый путь}.

    Одиночный файл (путь из одного компонента) при `subfolder` кладётся в папку с именем файла
    без расширения; у многофайлового торрента без `subfolder` убирается корневая папка.
    В остальных случаях переименований нет.
    """
    paths = {i: Path(layout.file_path(i)) for i in _regular_files(layout)}
    if len(paths) == 1 and len(next(iter(paths.values())).parts) == 1:
        if not subfolder:
            return {}
        (i, p), = paths.items()
        return {i: str(Path(single_file_folder(p.name)) / p.name)}
    if subfolder:
        return {}
    return {i: str(Path(*p.parts[1:])) for i, p in paths.items() if len(p.parts) > 1}


def _real_paths(h, layout) -> list[tuple[int, str]]:
    """(индекс в `layout`, путь внутри папки сохранения) обычных файлов, с переименованиями."""
    renamed = h.get_renamed_files()
    return [(i, renamed.file_path(layout, i)) for i in _regular_files(layout)]


def _top_level_paths(save_path: str, paths: list[str]) -> list[str]:
    """Пути на диске первых компонентов путей файлов, без повторов.

    Только то, что лежит прямо в папке сохранения: саму папку сохранения, её родителей и
    абсолютные пути (`rename_file` их допускает) удалять в Корзину нельзя, они пропускаются.
    """
    tops = []
    for p in paths:
        parts = Path(p).parts
        if not parts or Path(p).anchor or parts[0] in (".", ".."):
            continue
        tops.append(parts[0])
    return [str(Path(save_path) / top) for top in dict.fromkeys(tops)]


def _dir_names(path: str) -> frozenset[str] | None:
    """Имена в папке `path` (без учёта регистра). Папки нет — пусто; не прочитать — None.
    Сетевую папку не читаем (None): вызывается в потоке окна, а недоступный сетевой диск
    отвечает секундами. Без списка уборка после переименования осторожнее (см. _apply_subfolder)."""
    if winshell.is_network_path(path):
        return None
    try:
        return frozenset(n.casefold() for n in os.listdir(path))
    except FileNotFoundError:
        return frozenset()
    except OSError:
        return None


def _same_folder(a: str | None, b: str | None) -> bool:
    """Один и тот же путь к папке без учёта регистра, вида разделителей и «\\» в конце."""
    if not a or not b:
        return False
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))


def _remove_empty_dirs(d: Path) -> None:
    """Удаляет папку `d` и папки внутри неё снизу вверх, только пустые: os.rmdir не удаляет
    непустую папку, чужие файлы остаются. В ссылки и точки соединения не заходит и не удаляет их."""
    if not d.is_dir() or d.is_symlink() or d.is_junction():
        return
    try:
        children = list(d.iterdir())
    except OSError:
        return
    for c in children:
        _remove_empty_dirs(c)
    try:
        os.rmdir(d)
    except OSError:
        pass


@dataclass(frozen=True)
class TorrentMeta:
    name: str  # имя торрента (корневая папка многофайлового, имя одиночного файла)
    files: list[tuple[str, int]]  # (путь внутри торрента, размер), без pad-файлов
    pieces: int = 0  # число частей (заполняет describe_torrent)


def describe_torrent(data: bytes) -> tuple[str, TorrentMeta]:
    """tid, имя и файлы .torrent по его байтам (перенос из других программ, 0.6.2).
    Неправильные данные — `RuntimeError` от libtorrent."""
    ti = lt.load_torrent_buffer(data).ti
    layout = ti.layout()
    return _tid(ti.info_hashes()), TorrentMeta(
        ti.name(), [(layout.file_path(i), layout.file_size(i)) for i in _regular_files(layout)],
        ti.num_pieces())


def read_torrent(path: str) -> TorrentMeta:
    """Имя и файлы `.torrent` (файлы — в порядке списка приоритетов, без переименований).

    Неправильный файл — `RuntimeError` от libtorrent, нечитаемый — `OSError`.
    """
    ti = lt.load_torrent_buffer(Path(path).read_bytes()).ti
    layout = ti.layout()
    return TorrentMeta(ti.name(),
                       [(layout.file_path(i), layout.file_size(i)) for i in _regular_files(layout)])


def _address(ip: tuple[str, int]) -> str:
    host, port = ip
    return f"[{host}]:{port}" if ":" in host else f"{host}:{port}"


_ERROR_CATEGORIES = {c.name(): c for c in (lt.system_category(), lt.generic_category(),
                                            lt.libtorrent_category(), lt.http_category())}


def _error_text(err: dict) -> str:
    """Текст ошибки из словаря {'value', 'category'}, каким его отдаёт `trackers()`."""
    cat = _ERROR_CATEGORIES.get(err["category"])
    if cat is None:
        return i18n.t("tracker.error_code", code=err["value"])
    return lt.error_code(err["value"], cat).message()


def _tracker_status(entry: dict) -> str:
    # Для каждого адреса сессии и каждой версии хеша (v1/v2) трекер опрашивается отдельно.
    infos = [ih for ep in entry["endpoints"] for ih in ep["info_hashes"]]
    if any(i["updating"] for i in infos):
        return i18n.t("tracker.updating")
    if any(i["start_sent"] and not i["fails"] for i in infos):
        return i18n.t("tracker.working")
    for i in infos:
        if i["fails"]:
            return i18n.t("tracker.error", error=i["message"] or _error_text(i["last_error"]))
    return i18n.t("tracker.not_contacted")


class Engine:
    def __init__(self, storage: Storage, settings: Settings, overrides: dict | None = None) -> None:
        self._storage = storage
        self._settings = settings
        # Переопределения настроек сессии (в тестах — только 127.0.0.1); сохраняются при apply_settings.
        self._overrides = overrides or {}
        # Адреса VPN-подключения в режиме «Через VPN»; None — подключения нет (или ещё не
        # опрошено): привязка к 127.0.0.1, наружу ничего не уходит.
        self._bind: list[str] | None = None
        self.quiet = False  # тихий режим (решает главное окно по расписанию и щелчку)
        self._seed_stats: dict[str, tuple[int, int, int, float]] = {}
        # Для ссылки «Поделиться»: внешний адрес (от libtorrent) и открыт ли порт на роутере.
        self.external_address = ""
        self.port_mapped: bool | None = None
        self._share_retry: dict[str, float] = {}  # когда последний раз звали адреса из ссылки
        self._moving: set[str] = set()  # торренты, чьи файлы сейчас переносятся
        self._move_dest: dict[str, str] = {}  # куда переносятся (для вида ошибки, 0.6.3)
        # Повторное подключение через 10 с, а не 60, — только пока качается торрент «только по
        # ссылке»: пока правило «программа» держит файлы на «пропустить», торрент «готов», и
        # libtorrent отключается от раздающего, а у ссылки от друга он единственный.
        self._fast_reconnect = False
        self._ensure_port(settings)
        self._ses = lt.session(self._session_params(settings))
        self._handles: dict[str, lt.torrent_handle] = {}
        # Удалённые через remove(), для которых ещё не пришёл torrent_removed_alert.
        self._removing: set[str] = set()
        # Приоритеты из set_file_priorities: libtorrent применяет их асинхронно (через поток диска),
        # и до этого get_file_priorities() отдаёт прежние.
        self._pending_prio: dict[str, list[int]] = {}
        self._incoming = False
        # Торренты, о чьей ошибке уже выдан TorrentErrored (до resume()): libtorrent шлёт
        # torrent_error_alert на каждую неудачную запись.
        self._errored: set[str] = set()
        self._views: dict[str, TorrentView] = {}
        # Торренты, которые побывали в состоянии «загрузка»: только для них выдаётся TorrentFinished.
        self._downloading: set[str] = set()
        # Докачанные торренты, для которых ждём cache_flushed_alert перед TorrentFinished.
        self._flushing: set[str] = set()
        self._dht_nodes = 0
        # Число запрошенных у торрента данных возобновления, на которые ещё нет ответа.
        self._saving: dict[str, int] = {}
        self._last_save = time.monotonic()
        # Данные по торрентам из meta.json: {tid: {...}}; меняются через _meta_update/_meta_drop.
        self._meta: dict[str, dict] = storage.load_meta()
        # Magnet-ссылки, чьи файлы переименовываются (отдельная папка выключена): номера файлов,
        # для которых ещё не пришёл ответ, и прежняя корневая папка на диске (None — она была до
        # переименования, и убирать её нельзя).
        self._renaming: dict[str, tuple[set[int], Path | None]] = {}
        # Magnet-ссылки без сведений, чьи файлы будут переименованы: что лежало в папке
        # сохранения, пока торрент не мог ничего записать, — {tid: (папка, имена или None)}.
        # Так видно, создал ли корневую папку сам торрент (см. _apply_subfolder).
        self._names_before: dict[str, tuple[str, frozenset[str] | None]] = {}
        # Торренты, потеснённые в очередь другим: {tid: tid потеснившего}. Имя берётся при
        # построении вида, поэтому оно всегда текущее, а для удалённого потеснившего — пустое.
        self._waiting: dict[str, str] = {}
        # Обгоны в очереди из _reorder: {tid: (tid первого обогнавшего, до какого момента
        # (monotonic) уход качающегося торрента в очередь объясняется этим обгоном)}.
        self._overtaken: dict[str, tuple[str, float]] = {}
        # События, возникшие при восстановлении (до первого poll()).
        self._pending_events: list[Event] = []
        self._restore()
        # Пауза из-за VPN осталась, а режим уже не VPN (программа закрылась между сохранением
        # настроек и их применением, файл правили): продолжить, иначе пауза навсегда.
        if settings.hide_mode != "vpn" and self.vpn_paused():
            self.resume(self.vpn_paused(), by_person=False)

    def _session_params(self, s: Settings):
        """Сохранённое состояние сессии (узлы DHT и т. п.), поверх — текущие настройки."""
        params = lt.session_params()
        buf = self._storage.load_session()
        if buf is not None:
            try:
                params = lt.read_session_params(buf)
            # Как и для .resume: правильный bencode ещё не значит правильные данные.
            except Exception as e:
                log.warning("Состояние сессии повреждено (%r), используется пустое", e)
        params.settings = self._pack(s)
        return params

    def _pack(self, s: Settings) -> dict:
        pack = _settings_pack(s, self._bind, self._proxy_password(s), self.quiet)
        if self._fast_reconnect:
            pack["min_reconnect_time"] = 10
        return pack | self._overrides

    def set_quiet(self, on: bool) -> None:
        """Тихий режим: тихие ограничения скорости вместо обычных (или обратно)."""
        if on != self.quiet:
            self.quiet = on
            self._ses.apply_settings(self._pack(self._settings))

    @staticmethod
    def _proxy_password(s: Settings) -> str:
        """Пароль прокси из шифра. Не расшифровался (другая учётная запись или компьютер) —
        пустой; в журнал — без шифра."""
        if s.hide_mode != "proxy" or not s.proxy_password:
            return ""
        password = secret.unprotect(s.proxy_password)
        if password is None:
            log.warning("Пароль прокси не удалось расшифровать: его нужно ввести заново")
            return ""
        return password

    def _restore(self) -> None:
        """Добавляет в сессию торренты из данных возобновления; повреждённые файлы → `.bad`."""
        restored = []
        for name, data in self._storage.load_all_resume():
            try:
                atp = lt.read_resume_data(data)
                if self._find(atp.info_hashes) is not None:
                    log.warning("Данные возобновления %s повторяют уже добавленный торрент", name)
                    continue
                # До add_torrent: пока торрента нет в сессии, он ничего не записал.
                before = self._names_without_metadata(_tid(atp.info_hashes), atp)
                h = self._ses.add_torrent(atp)
            # Не только RuntimeError: сбой внутри имени ключа оставляет bencode правильным,
            # и тогда add_torrent бросает KeyError (например, «save_path must be set»).
            except Exception as e:
                log.warning("Данные возобновления %s повреждены (%r), файл переименован в .bad",
                            name, e, exc_info=True)
                try:
                    self._storage.mark_resume_bad(name)
                except OSError:
                    log.exception("Не удалось переименовать %s.resume", name)
                continue
            tid = _tid(atp.info_hashes)
            self._handles[tid] = h
            restored.append(tid)
            if before is not None:
                self._names_before[tid] = before
        # Пока торрент проверяет данные возобновления, он показывался бы как «Проверка» с 0 %.
        deadline = time.monotonic() + RESTORE_WAIT
        pending = list(restored)
        while pending and time.monotonic() < deadline:
            pending = [t for t in pending
                       if self._handles[t].status().state == lt.torrent_status.checking_resume_data]
            if pending:
                time.sleep(0.01)
        for tid in restored:
            self._views[tid] = self._make_view(tid, self._handles[tid].status())
            m = self._meta.get(tid)
            if (m is not None and "subfolder" in m and m.get("subfolder_applied")
                    and self._handles[tid].torrent_file() is None):
                # Выбор отмечен применённым, а сведений в данных возобновления нет (программа
                # закрылась, не успев их сохранить): применить ещё раз, когда сведения придут.
                self._meta_update(tid, subfolder_applied=False)
            # Сведения есть, а выбор не применён (закрылась сразу после их прихода): применяется
            # сейчас. Правило считается от исходных путей торрента, повтор ничего не портит.
            self._apply_subfolder(tid)
            # То же для правила «программа»: без сведений в данных возобновления файлы снова
            # стоят на «пропустить» (MAGNET_HOLD_FILES), и правило должно сработать ещё раз.
            if (m is not None and m.get("skip_programs") and m.get("skip_programs_applied")
                    and self._handles[tid].torrent_file() is None):
                self._meta_update(tid, skip_programs_applied=False)
            self._pending_events += self._apply_skip_programs(tid)
            # «Только по ссылке»: флаги скрытности — и после восстановления (страховка).
            if self._meta.get(tid, {}).get("private_share"):
                self._handles[tid].set_flags(_HIDDEN)
                if self._meta[tid].get("own_share"):
                    self._handles[tid].unset_flags(lt.torrent_flags.auto_managed)
                self._connect_share_peers(tid)
            # Сроки частей для просмотра в данных возобновления не хранятся — задать заново.
            if self._meta.get(tid, {}).get("stream_file") is not None:
                self._stream_deadlines(tid)
        # Записи торрентов, которых больше нет (данные повреждены, файл удалён), ни к чему: при
        # повторном добавлении они применились бы к новой копии. Нечитаемый сейчас `.resume`
        # прочитается при следующем запуске — его запись остаётся.
        stale = set(self._meta) - set(restored) - self._storage.resume_tids()
        if stale:
            for tid in stale:
                del self._meta[tid]
            self._save_meta()
        # Порядок очереди из данных возобновления не восстанавливается: он задаётся приоритетами.
        self._reorder()

    def _ensure_port(self, s: Settings) -> None:
        """Порт вне 1024–65535 (0 — «ещё не выбран») заменяется случайным и сохраняется."""
        if not 1024 <= s.listen_port <= 65535:
            s.listen_port = random.randint(*PORT_RANGE)
            self._storage.save_settings(s)

    def apply_settings(self, s: Settings) -> None:
        """Применяет настройки к работающей сессии. Новый порт начинает слушаться сразу."""
        self._ensure_port(s)
        was_vpn = self._settings.hide_mode == "vpn"
        self._settings = s
        if s.hide_mode != "vpn" or not was_vpn:
            self._bind = None  # в режим VPN — до первого опроса подключения привязка к 127.0.0.1
        self._ses.apply_settings(self._pack(s))
        if was_vpn and s.hide_mode != "vpn":
            self.resume(self.vpn_paused(), by_person=False)

    # --- «Через VPN» ---

    def programs_paused(self) -> list[str]:
        """Торренты из одних программ, поставленные правилом на паузу (0.5.0)."""
        return [tid for tid in self._handles if self._meta.get(tid, {}).get("programs_paused")]

    def vpn_paused(self) -> list[str]:
        """Торренты, поставленные на паузу из-за пропажи VPN (`vpn_paused` в meta.json)."""
        return [tid for tid in self._handles if self._meta.get(tid, {}).get("vpn_paused")]

    def set_vpn_addresses(self, addresses: list[str] | None) -> None:
        """Сторож VPN: адреса подключения или None — его нет. Пропало — привязка к 127.0.0.1 и
        пауза всех торрентов, которые человек не ставил на паузу (запоминается в meta.json).
        Вернулось — привязка к новым адресам и продолжение ровно этих торрентов. Вне режима VPN
        ничего не делает."""
        if self._settings.hide_mode != "vpn":
            return
        self._bind = list(addresses) if addresses else None
        # Адрес, узнанный до смены привязки (например, настоящий без VPN), больше не годится.
        self.external_address = ""
        self.port_mapped = None
        self._ses.apply_settings(self._pack(self._settings))
        if addresses:
            self.resume(self.vpn_paused(), by_person=False)
            return
        running = [tid for tid, h in self._handles.items()
                   if int(h.flags()) & _AUTO_MANAGED]
        if running:
            self.pause(running, by_person=False)
            for tid in running:
                self._meta.setdefault(tid, {})["vpn_paused"] = True
            self._save_meta()

    # --- добавление ---

    def add_torrent_file(self, path: str, save_path: str, start: bool = True,
                         file_priorities: list[int] | None = None, subfolder: bool = True,
                         priority: Priority = "normal",
                         skipped_programs: list[int] | None = None,
                         category: str | None = None, target_dir: str | None = None,
                         incomplete: bool = False, programs_paused: bool = False) -> str:
        """`skipped_programs` — номера файлов, снятых окном добавления по правилу «программа»
        (запоминаются для полосы «Скачать и их» на вкладке «Файлы»)."""
        data = Path(path).read_bytes()
        atp = lt.load_torrent_buffer(data)
        layout = atp.ti.layout()
        if file_priorities is not None:
            atp.file_priorities = _file_priorities(layout, file_priorities)
        renames = _subfolder_renames(layout, subfolder)
        if renames:
            atp.renamed_files = renames
        meta = {"skipped_programs": list(skipped_programs)} if skipped_programs else {}
        meta |= _order_meta(category, target_dir, incomplete)
        if programs_paused:
            meta["programs_paused"] = True  # торрент из одних программ: «Скачать и их» продолжит
        tid = self._add(atp, atp.ti.info_hashes(), save_path, start, priority, meta or None)
        self._storage.save_torrent_file(tid, data)
        return tid

    def add_magnet(self, uri: str, save_path: str, start: bool = True,
                   subfolder: bool = True, priority: Priority = "normal",
                   category: str | None = None, target_dir: str | None = None,
                   incomplete: bool = False, fallback_dir: str | None = None) -> str:
        """Выбор `subfolder` запоминается в meta.json и применяется, когда придут сведения."""
        atp = lt.parse_magnet_uri(uri)
        private = SHARE_MARK in uri
        share_peers = [[str(ip), int(port)] for ip, port in atp.peers] if private else []
        if private:
            # Ссылка «только по ссылке»: никаких объявлений и трекеров, только адреса из x.pe.
            atp.trackers = []
            atp.flags = int(atp.flags) | _HIDDEN
        # Выбор файлов из самой ссылки («&so=», BEP 53) — номера файлов торрента с pad-файлами.
        chosen = [int(p) for p in atp.file_priorities]
        # Ничего не качать, пока правило «программа» не посмотрит на файлы (_apply_skip_programs).
        atp.file_priorities = [0] * MAGNET_HOLD_FILES
        before = _dir_names(save_path)
        tid = self._add(atp, atp.info_hashes, save_path, start, priority,
                        {"subfolder": subfolder, "subfolder_applied": False,
                         "skip_programs": True}
                        | ({"magnet_files": chosen} if chosen else {})
                        | ({"private_share": True, "share_peers": share_peers}
                           if private else {})
                        | _order_meta(category, target_dir, incomplete)
                        # «Определится сама» во временной папке: куда, если категория не
                        # найдётся (0.6.3) — папка окна добавления.
                        | ({"fallback_dir": fallback_dir}
                           if fallback_dir and category == "auto" and incomplete else {}))
        if not subfolder:
            self._names_before[tid] = (save_path, before)
        return tid

    def add_share(self, torrent: bytes, save_path: str) -> str:
        """Свой торрент «только по ссылке»: файлы уже лежат в `save_path`. Раздаётся всегда
        (вне очереди) и не подчиняется «Раздавать до…»."""
        atp = lt.load_torrent_buffer(torrent)
        # seed_mode: файлы только что посчитаны — без второй полной проверки (libtorrent сверяет
        # каждую часть, когда отдаёт её впервые).
        atp.flags = int(atp.flags) | _HIDDEN | int(lt.torrent_flags.seed_mode)
        tid = self._add(atp, atp.ti.info_hashes(), save_path, True, "normal",
                        {"private_share": True, "own_share": True})
        h = self._handles[tid]
        h.unset_flags(lt.torrent_flags.auto_managed)
        h.resume()
        self._storage.save_torrent_file(tid, torrent)
        return tid

    # --- перенос из других программ (0.6.2) ---

    def import_entry(self, entry, category: str | None, subfolder: bool = True) -> str:
        """Торрент из qBittorrent / uTorrent / BitTorrent (`importers.ImportEntry`). Файлы не
        двигаются. qBittorrent — по его данным возобновления, без перепроверки; uTorrent —
        как .torrent в его папку, libtorrent проверяет файлы. «Раздавать до…» считается с
        момента переноса (`seed_from`). Уже есть — `AlreadyAddedError`."""
        start = entry.state != "paused"
        meta: dict = {"imported_from": entry.program}
        if category:
            meta["category"] = category
        if entry.resume is not None and entry.magnet is None:
            atp = lt.read_resume_data(entry.resume)
            if atp.ti is None:
                atp.ti = lt.load_torrent_buffer(entry.torrent).ti
            if entry.target_dir:
                meta |= _order_meta(None, entry.target_dir, True)
            # Ограничения и режимы отдельного торрента из qBittorrent в Sparrow не видны и не
            # снимаются: торрент остался бы медленным без объяснения.
            atp.upload_limit = -1
            atp.download_limit = -1
            atp.flags = int(atp.flags) & ~_IMPORT_DROP_FLAGS
            if not _resume_files_present(atp, entry.save_path):
                # Данные говорят «скачано», а файлов нет или они короче скачанного: libtorrent
                # поверил бы им и раздавал пустоту. Полная проверка; чего нет — качается туда же.
                log.info("Файлы перенесённого торрента %s не на месте: полная проверка",
                         entry.name)
                atp.have_pieces = []
                atp.verified_pieces = []
                atp.unfinished_pieces = {}
                if not start:
                    # Торрент на паузе libtorrent не проверяет: показывал бы 0 %.
                    meta["check_then_pause"] = True
                    atp.flags = int(atp.flags) | int(lt.torrent_flags.upload_mode)
                    start = True
            meta["seed_from"] = [int(atp.total_uploaded), int(atp.finished_time)]
            tid = self._add(atp, atp.ti.info_hashes(), entry.save_path, start, "normal", meta)
            data = entry.torrent or b"d4:info" + bytes(atp.ti.info_section()) + b"e"
            self._storage.save_torrent_file(tid, data)
            return tid
        if entry.magnet is not None:
            trackers = []
            if entry.resume is not None:
                try:
                    trackers = list(lt.read_resume_data(entry.resume).trackers)
                except RuntimeError:
                    trackers = []
            tid = self.add_magnet(entry.magnet, entry.save_path, start, subfolder,
                                  category=category)
            for url in trackers:
                self._handles[tid].add_tracker({"url": url})
            self._meta_update(tid, imported_from=entry.program, seed_from=[0, 0])
            return tid
        atp = lt.load_torrent_buffer(entry.torrent)
        layout = atp.ti.layout()
        if entry.file_priorities is not None:
            atp.file_priorities = _file_priorities(layout, entry.file_priorities)
        regular = _regular_files(layout)
        if entry.renames:
            # Файлы, переименованные в uTorrent, и недокачанные с «.!ut»: там их данные.
            atp.renamed_files = {regular[i]: p for i, p in entry.renames.items()
                                 if 0 <= i < len(regular)}
        elif entry.root_name:
            atp.renamed_files = _root_renames(layout, entry.root_name)
        if entry.unsuffix:
            meta["unsuffix"] = {str(i): p for i, p in entry.unsuffix.items()}
        meta["seed_from"] = [0, 0]
        if not start:
            # Остановленный в uTorrent: libtorrent не проверяет файлы у торрента на паузе, и он
            # показывал бы 0 %. Проверка без скачивания (upload_mode), затем пауза.
            meta["check_then_pause"] = True
            atp.flags = int(atp.flags) | int(lt.torrent_flags.upload_mode)
        tid = self._add(atp, atp.ti.info_hashes(), entry.save_path, True, "normal", meta)
        self._storage.save_torrent_file(tid, entry.torrent)
        return tid

    def imported_from(self, tid: str) -> str | None:
        """Из какой программы перенесён торрент (`qbittorrent`, `utorrent`, `bittorrent`)."""
        return self._meta.get(tid, {}).get("imported_from")

    def network_reach(self) -> tuple[str, bool | None]:
        """Внешний адрес ("" — неизвестен) и открыт ли порт на роутере (None — не знаем)."""
        return self.external_address, self.port_mapped

    def vpn_addresses(self) -> list[str]:
        """Адреса VPN-подключения, к которым привязаны торренты (режим «Через VPN»)."""
        return list(self._bind or [])

    def is_private_share(self, tid: str) -> bool:
        return bool(self._meta.get(tid, {}).get("private_share"))

    def is_own_share(self, tid: str) -> bool:
        return bool(self._meta.get(tid, {}).get("own_share"))

    def share_link(self, tid: str, addresses: list[str]) -> str:
        """Ссылка для друга: без трекеров, с адресами этого компьютера (x.pe) и пометкой."""
        h = self._handles.get(tid)
        if h is None:
            return ""
        ti = h.torrent_file()
        link = lt.make_magnet_uri(ti) if ti is not None else lt.make_magnet_uri(h)
        link = "&".join(part for part in link.split("&") if not part.startswith("tr="))
        port = self.listen_port()
        for address in addresses:
            host = f"[{address}]" if ":" in address else address
            link += f"&x.pe={host}:{port}"
        return f"{link}&{SHARE_MARK}"

    def _connect_share_peers(self, tid: str) -> None:
        """Адреса из ссылки «только по ссылке» (x.pe) — подключиться к ним."""
        h = self._handles.get(tid)
        if h is None:
            return
        for ip, port in self._meta.get(tid, {}).get("share_peers", []):
            try:
                h.connect_peer((ip, int(port)))
            except (RuntimeError, ValueError) as e:
                log.info("Не удалось подключиться к %s:%s: %s", ip, port, e)

    def _network_alert(self, a) -> None:
        address = str(a.external_address)
        if address and address != "0.0.0.0":
            self.external_address = address

    def _port_mapping(self, ok: bool) -> None:
        """Удача одного способа (UPnP или NAT-PMP) важнее отказа другого."""
        if ok:
            self.port_mapped = True
        elif self.port_mapped is None:
            self.port_mapped = False

    def _add(self, atp, ih, save_path: str, start: bool, priority: Priority,
             meta: dict | None = None) -> str:
        """`meta` — что записать в meta.json вместе с приоритетом (обычный не записывается)."""
        _check_priority(priority)
        existing = self._find(ih)
        if existing is not None:
            raise AlreadyAddedError(existing)
        atp.save_path = save_path
        atp.max_connections = 100
        atp.max_uploads = 4
        flags = (int(atp.flags) | _AUTO_MANAGED) & ~_PAUSED
        if not start:
            flags = (flags | _PAUSED) & ~_AUTO_MANAGED
        atp.flags = flags
        h = self._ses.add_torrent(atp)
        tid = _tid(ih)
        # Добавлен снова до torrent_removed_alert прежней копии: запоздавший alert не должен
        # удалить файлы нового торрента из Storage и выдать TorrentRemoved.
        self._removing.discard(tid)
        self._handles[tid] = h
        values = dict(meta or {})
        if priority != "normal":
            values["priority"] = priority
        # Запись заменяется целиком: то, что осталось от прежней копии торрента (приоритет,
        # отдельная папка), к новой не относится.
        if self._meta.pop(tid, None) is not None or values:
            if values:
                self._meta[tid] = values
            self._save_meta()
        # Новый торрент стоит в конце очереди; высокий или обычный встаёт перед низкими. Обычный
        # без низких уже на своём месте: при добавлении пачки очередь не перебирается каждый раз.
        if priority != "normal" or any(self._priority(t) == "low" for t in self._handles):
            self._reorder()
        self._views[tid] = self._make_view(tid, h.status())
        # Сразу, а не через SAVE_INTERVAL: magnet-ссылку без метаданных иначе нечем восстановить.
        self._save(tid)
        return tid

    def _find(self, ih) -> str | None:
        """tid уже добавленного торрента с тем же хешем (v1 или v2), иначе None."""
        tid = self._lookup(ih)
        if tid is not None:
            return tid
        hashes = ([ih.v1] if ih.has_v1() else []) + ([ih.v2] if ih.has_v2() else [])
        for h in hashes:
            found = self._ses.find_torrent(h)
            if found.is_valid():
                return self._lookup(found.info_hashes()) or _tid(found.info_hashes())
        return None

    def _lookup(self, ih) -> str | None:
        for tid in _candidate_tids(ih):
            if tid in self._handles:
                return tid
        return None

    # --- состояние ---

    def torrents(self) -> list[TorrentView]:
        return list(self._views.values())

    def poll(self) -> list[Event]:
        now = time.monotonic()
        if now - self._last_save >= SAVE_INTERVAL:
            self._last_save = now
            self.save_dirty()
        self._ses.post_torrent_updates()
        self._ses.post_session_stats()
        events: list[Event] = self._pending_events
        self._pending_events = []
        for a in self._ses.pop_alerts():
            if isinstance(a, lt.session_stats_alert):
                self._dht_nodes = a.values.get("dht.dht_nodes", 0)
            elif isinstance(a, lt.state_update_alert):
                for st in a.status:
                    tid = self._lookup(st.info_hashes)
                    if tid is not None:
                        self._track_waiting(tid, _state(st))
                        self._views[tid] = self._make_view(tid, st)
            elif isinstance(a, lt.torrent_removed_alert):
                tid = next((t for t in _candidate_tids(a.info_hashes) if t in self._removing), None)
                if tid is not None:
                    self._removing.discard(tid)
                    # Повторно, для надёжности: ответы на запросы данных возобновления
                    # для удалённого торрента и так не записываются (см. _resume_alert).
                    # Ошибка файла не должна терять события этой пачки (и удаление в Корзину).
                    self._delete_stored(tid)
                    events.append(TorrentRemoved(tid))
            elif isinstance(a, (lt.storage_moved_alert, lt.storage_moved_failed_alert)):
                tid = self._tid_of(a.handle)
                if tid is not None:
                    events += self._moved(tid, a)
            elif isinstance(a, lt.external_ip_alert):
                self._network_alert(a)
            elif isinstance(a, lt.portmap_alert):
                self._port_mapping(True)
            elif isinstance(a, lt.portmap_error_alert):
                self._port_mapping(False)
            elif isinstance(a, lt.incoming_connection_alert):
                self._incoming = True
            elif isinstance(a, (lt.save_resume_data_alert, lt.save_resume_data_failed_alert)):
                self._resume_alert(a)
            elif isinstance(a, (lt.state_changed_alert, lt.torrent_finished_alert,
                                lt.cache_flushed_alert, lt.metadata_received_alert,
                                lt.torrent_error_alert, lt.file_renamed_alert,
                                lt.file_rename_failed_alert)):
                tid = self._tid_of(a.handle)
                if tid is not None:
                    events += self._torrent_alert(tid, a)
        self._apply_seed_limits()
        self._retry_share_peers()
        self._update_fast_reconnect()
        return events

    def _update_fast_reconnect(self) -> None:
        want = any(v.private_share and not v.own_share and v.progress < 1
                   and v.state in ("downloading", "metadata") for v in self._views.values())
        if want != self._fast_reconnect:
            self._fast_reconnect = want
            self._ses.apply_settings({"min_reconnect_time": 10 if want else 60})

    def _retry_share_peers(self) -> None:
        """Торрент «только по ссылке» качается, а соединения нет: других источников у него нет —
        раз в SHARE_RETRY секунд подключиться к адресам из ссылки (друг мог выйти из сети)."""
        now = time.monotonic()
        for tid, view in self._views.items():
            if view.state not in ("downloading", "metadata") or view.seeds + view.peers > 0:
                continue
            if not self._meta.get(tid, {}).get("share_peers"):
                continue
            if now - self._share_retry.get(tid, 0.0) >= SHARE_RETRY:
                self._share_retry[tid] = now
                self._connect_share_peers(tid)

    # --- порядок в файлах: категории и перенос ---

    def category(self, tid: str) -> str | None:
        """id категории торрента (None — без категории или ещё не определилась)."""
        cid = self._meta.get(tid, {}).get("category")
        if cid in (None, "auto"):
            return None
        # Категорию удалили в настройках — торрент «без категории» (файлы на месте).
        return cid if categories.by_id(categories.of(self._settings), cid) else None

    def _category_dir(self, cid: str | None) -> str | None:
        found = categories.by_id(categories.of(self._settings), cid)
        return found.path if found is not None and _absolute(found.path) else None

    def set_category(self, tids: list[str], cid: str | None, move: bool = True) -> None:
        """Категория торрентов. Докачанный (или качающийся не во временной папке) торрент
        переносится в папку категории; у качающегося во временной — меняется место назначения.
        «Без категории» файлы не трогает; своя раздача «Поделиться» не переносится."""
        dest = self._category_dir(cid)
        for tid in tids:
            if tid not in self._handles:
                continue
            m = self._meta.setdefault(tid, {})
            fallback = m.pop("fallback_dir", None)
            if cid is None:
                m.pop("category", None)
                # «Определится сама» во временной папке, а человек выбрал «Без категории»:
                # готовое — в папку окна добавления (итоговая проверка 0.6.3).
                if fallback and m.get("incomplete") and not m.get("target_dir"):
                    m["target_dir"] = fallback
            else:
                m["category"] = cid
            if not move or dest is None or m.get("own_share"):
                continue
            view = self._views.get(tid)
            if m.get("incomplete") and view is not None and view.progress < 1:
                m["target_dir"] = dest
            else:
                self.move(tid, dest)
        self._save_meta()

    def move(self, tid: str, path: str) -> None:
        """Перенести файлы торрента в `path` (папка сохранения). Чужие файлы с теми же именами
        не затираются — тогда перенос не удаётся. Своя раздача не переносится."""
        h = self._handles.get(tid)
        if h is None or self.is_own_share(tid):
            return
        if not _absolute(path):
            # Пустая или относительная папка увела бы файлы в рабочую папку программы.
            log.warning("Не переношу %s: папка %r не полная", tid, path)
            return
        if _same_folder(h.status().save_path, path):
            return
        self._moving.add(tid)
        self._move_dest[tid] = path
        h.move_storage(path, lt.move_flags_t.fail_if_exist)

    def owns_file(self, path: str) -> bool:
        """`path` — один из файлов торрента из списка (папка-наблюдатель не добавляет свои же
        скачанные .torrent, 0.6.4)."""
        target = os.path.normcase(os.path.abspath(path))
        for tid, h in self._handles.items():
            ti = h.torrent_file()
            view = self._views.get(tid)
            if ti is None or view is None:
                continue
            root = os.path.normcase(os.path.abspath(view.save_path))
            if not target.startswith(root.rstrip("\\/") + os.sep):
                continue
            layout = ti.layout()
            for i in _regular_files(layout):
                if os.path.normcase(os.path.join(root, layout.file_path(i))) == target:
                    return True
        return False

    def can_move_to_target(self, tid: str) -> bool:
        """Готовый торрент всё ещё во временной папке (перенос не удался): можно повторить
        «Перенести в папку назначения» (0.6.3)."""
        h = self._handles.get(tid)
        m = self._meta.get(tid, {})
        if h is None or self.is_own_share(tid) or tid in self._moving:
            return False
        if not (m.get("incomplete") and m.get("target_dir")):
            return False
        st = h.status()
        return (_all_wanted_done(st) and st.state not in _CHECKING
                and not _same_folder(st.save_path, m["target_dir"]))

    def move_to_target(self, tid: str) -> None:
        if self.can_move_to_target(tid):
            self.move(tid, self._meta[tid]["target_dir"])

    def _moved(self, tid: str, a) -> list[Event]:
        self._moving.discard(tid)
        dest = self._move_dest.pop(tid, None)
        if isinstance(a, lt.storage_moved_alert):
            m = self._meta.get(tid)
            if m is not None and (m.pop("target_dir", None) is not None
                                  or m.pop("incomplete", None) is not None):
                self._save_meta()
            self._save(tid)
            return [StorageMoved(tid, a.storage_path())]
        message = a.error.message() if hasattr(a, "error") else a.message()
        # libtorrent 2.1.3 при совпадении имён (fail_if_exist) отдаёт ошибку с кодом 0 —
        # «уже есть» видно только по самим файлам в папке назначения.
        if dest is not None and self._names_taken(tid, dest):
            kind = "exists"
        else:
            kind = _move_error_kind(a.error) if hasattr(a, "error") else "other"
        log.warning("Не удалось перенести %s: %s (%s)", tid, a.message(), kind)
        return [StorageMoveFailed(tid, message, kind)]

    def _names_taken(self, tid: str, dest: str) -> bool:
        """В `dest` уже лежит файл с путём одного из файлов торрента."""
        h = self._handles.get(tid)
        ti = h.torrent_file() if h is not None else None
        if ti is None:
            return False
        files = ti.layout()  # с переименованиями торрента
        return any(os.path.exists(os.path.join(dest, files.file_path(i)))
                   for i in _regular_files(files))

    def _wait_moves(self, timeout: float) -> None:
        deadline = time.monotonic() + timeout
        while self._moving:
            left = deadline - time.monotonic()
            if left <= 0:
                log.warning("Не дождались переноса файлов: %s", ", ".join(self._moving))
                return
            self._ses.wait_for_alert(int(min(left, 0.5) * 1000) + 1)
            for a in self._ses.pop_alerts():
                if isinstance(a, (lt.storage_moved_alert, lt.storage_moved_failed_alert)):
                    tid = self._tid_of(a.handle)
                    if tid is not None:
                        self._moved(tid, a)

    def _move_finished(self, tid: str) -> None:
        """Докачан: из временной папки — в папку назначения. Перенесённый из uTorrent — сначала
        снять «.!ut» с имён файлов (0.6.2)."""
        unsuffix = self._meta.get(tid, {}).pop("unsuffix", None)
        if unsuffix:
            h = self._handles.get(tid)
            if h is not None and h.torrent_file() is not None:
                regular = _regular_files(h.torrent_file().layout())
                for i, path in unsuffix.items():
                    if 0 <= int(i) < len(regular):
                        h.rename_file(regular[int(i)], path)
            self._save_meta()
        target = self._meta.get(tid, {}).get("target_dir")
        if target and self._meta[tid].get("incomplete"):
            h = self._handles.get(tid)
            st = h.status() if h is not None else None
            if st is not None and _same_folder(st.save_path, target):
                # Папка назначения — та же временная: переносить нечего (итоговая проверка 0.6.3).
                m = self._meta[tid]
                m.pop("target_dir", None)
                m.pop("incomplete", None)
                self._save_meta()
                return
            # У magnet-ссылки до сведений все файлы «пропущены», и libtorrent зовёт это
            # «готово»: переносить нечего, файлы ещё не скачаны.
            if not _all_wanted_done(st):
                return
            self.move(tid, target)

    def _apply_auto_category(self, tid: str) -> None:
        """Magnet «Определится сама»: категория по содержимому; папку не выбирали вручную —
        торрент в папку категории (сейчас — ничего ещё не скачано — или по окончании, если он
        качается во временной папке)."""
        m = self._meta.get(tid)
        if m is None or m.get("category") != "auto":
            return
        files = [(f.path, f.size) for f in self.files(tid)]
        cid = categories.suggest(files, categories.of(self._settings))
        fallback = m.pop("fallback_dir", None)
        if cid is None:
            m.pop("category", None)
        else:
            m["category"] = cid
        dest = self._category_dir(cid)
        if dest is None and m.get("incomplete") and not m.get("target_dir") and fallback:
            m["target_dir"] = fallback
        if dest is not None and not m.get("target_dir"):
            if m.get("incomplete"):
                m["target_dir"] = dest
            else:
                self.move(tid, dest)
        self._save_meta()

    # --- «Смотреть, пока качается» ---

    def _stream_pieces(self, tid: str) -> tuple[list[int], list[int]] | None:
        """Части начала и конца выбранного для просмотра файла; None — просмотр не включён."""
        index = self._meta.get(tid, {}).get("stream_file")
        if index is None:
            return None  # просмотр не включён: торрент не опрашивается (это ожидание libtorrent)
        h = self._handles.get(tid)
        ti = h.torrent_file() if h is not None else None
        if ti is None:
            return None
        layout = ti.layout()
        regular = _regular_files(layout)
        if not 0 <= index < len(regular):
            return None
        raw = regular[index]
        return media.piece_span(layout.file_offset(raw), layout.file_size(raw),
                                layout.piece_length(), media.HEAD_BYTES, media.TAIL_BYTES)

    def stream_file(self, tid: str) -> int | None:
        return self._meta.get(tid, {}).get("stream_file")

    def stream_progress(self, tid: str) -> float | None:
        """Доля готовых частей начала и конца файла для просмотра (1.0 — можно смотреть)."""
        spans = self._stream_pieces(tid)
        if spans is None:
            return None
        pieces = set(spans[0]) | set(spans[1])
        if not pieces:
            return 1.0
        h = self._handles[tid]
        return sum(1 for piece in pieces if h.have_piece(piece)) / len(pieces)

    def _stream_deadlines(self, tid: str) -> None:
        """Начало (по порядку) и конец файла — первыми: у MP4 оглавление часто в конце."""
        spans = self._stream_pieces(tid)
        if spans is None:
            return
        h = self._handles[tid]
        head, tail = spans
        for n, piece in enumerate(head):
            h.set_piece_deadline(piece, 500 + 100 * n)
        for piece in tail:
            h.set_piece_deadline(piece, 500)

    def start_stream(self, tid: str, file_index: int) -> None:
        """Смотреть файл, пока торрент качается: файл — «Высокий», торрент — по порядку, начало и
        конец файла — первыми. Прежний приоритет файла запоминается и возвращается, когда
        выбирают другой файл. Торрент на паузе или в очереди продолжает работу первым."""
        files = self.files(tid)
        if not 0 <= file_index < len(files):
            return
        prios = [f.priority for f in files]
        m = self._meta.setdefault(tid, {})
        old = m.get("stream_file")
        if old != file_index:
            if old is not None and "stream_prev" in m and 0 <= old < len(prios):
                prios[old] = m["stream_prev"]
            m["stream_prev"] = prios[file_index]
        m["stream_file"] = file_index
        prios[file_index] = 7
        self._save_meta()
        self.set_file_priorities(tid, prios)
        h = self._handles[tid]
        h.set_flags(lt.torrent_flags.sequential_download)
        self._stream_deadlines(tid)
        if h.status().flags & _PAUSED:
            self.resume([tid])
            self.move_to_top([tid])
        self._views[tid] = self._make_view(tid, h.status())

    # --- «Раздавать до…» ---

    def seed_limit(self, tid: str) -> str | None:
        """Своё правило торрента; None — «как в настройках»."""
        return self._meta.get(tid, {}).get("seed_limit")

    def set_seed_limit(self, tids: list[str], limit: str | None) -> None:
        for tid in tids:
            if tid not in self._handles:
                continue
            if limit is None:
                m = self._meta.get(tid)
                if m is not None and m.pop("seed_limit", None) is not None and not m:
                    del self._meta[tid]
            else:
                self._meta.setdefault(tid, {})["seed_limit"] = limit
        self._save_meta()

    def _apply_seed_limits(self) -> None:
        """Раздающиеся торренты, дошедшие до своего правила, — на паузу или из списка."""
        now = time.monotonic()
        done = []
        for tid, view in list(self._views.items()):
            if view.state != "seeding" or view.progress < 1:
                continue
            if self.is_own_share(tid):
                continue  # своя раздача «только по ссылке» — пока в списке
            # Только что докачан: сначала сброс буфера, «Скачано» и пометка «из интернета»
            # (TorrentFinished), иначе удаление из списка их бы съело.
            if tid in self._flushing or tid in self._downloading:
                continue
            limit = self.seed_limit(tid) or self._settings.seed_limit
            if limit == "none":
                continue
            uploaded, wanted, seconds, at = self._seed_stats.get(tid, (0, 0, 0, now))
            # Перенесённый торрент (0.6.2): считается то, что отдано и прошло после переноса.
            base_up, base_seconds = self._meta.get(tid, {}).get("seed_from") or (0, 0)
            uploaded = max(uploaded - base_up, 0)
            seconds = max(seconds - base_seconds, 0)
            if seed_limit_reached(limit, uploaded, wanted, seconds + int(now - at)):
                done.append(tid)
        if not done:
            return
        if self._settings.seed_after == "remove":
            log.info("Раздача завершена, торренты убраны из списка (файлы остались): %s", done)
            self.remove(done)
            return
        self.pause(done)
        for tid in done:
            self._meta.setdefault(tid, {})["seed_done"] = True
            view = self._views.get(tid)
            if view is not None:
                self._views[tid] = replace(view, state="paused", seed_done=True)
        self._save_meta()

    def _torrent_alert(self, tid: str, a) -> list[Event]:
        if isinstance(a, lt.state_changed_alert):
            if (a.state not in _CHECKING and a.state != lt.torrent_status.allocating
                    and self._meta.get(tid, {}).get("check_then_pause")):
                # Перенесённый остановленным (0.6.2): файлы проверены — на паузу, как был.
                a.handle.unset_flags(lt.torrent_flags.upload_mode)
                self.pause([tid])  # снимает и признак check_then_pause
                if a.state == lt.torrent_status.downloading:
                    # Продолжат позже — состояние libtorrent уже не сменится: без этого не было
                    # бы «Скачано» (уведомление, пометка «из интернета», перенос).
                    self._downloading.add(tid)
                return []
            if a.state == lt.torrent_status.downloading:
                self._downloading.add(tid)
        elif isinstance(a, lt.torrent_finished_alert):
            # «Готово» наступает, когда куски проверены, но ещё могут лежать в буфере записи.
            # Событие выдаётся после flush_cache, чтобы файлы на диске уже были целыми.
            # Торрент из одних программ, поставленный правилом на паузу, ничего не скачал.
            # Докачан: просмотру порядок больше не нужен.
            if self._meta.get(tid, {}).get("stream_file") is not None:
                a.handle.unset_flags(lt.torrent_flags.sequential_download)
            if tid in self._downloading and not self._meta.get(tid, {}).get("programs_paused"):
                self._downloading.discard(tid)
                self._flushing.add(tid)
                a.handle.flush_cache()
            elif tid not in self._flushing and tid not in self._moving:
                self._move_finished(tid)
        elif isinstance(a, lt.cache_flushed_alert):
            if tid in self._flushing:
                self._flushing.discard(tid)
                self._mark_downloaded(tid)
                self._move_finished(tid)
                return [TorrentFinished(tid, a.torrent_name)]
        elif isinstance(a, lt.metadata_received_alert):
            self._apply_subfolder(tid)
            events = [MetadataReceived(tid), *self._apply_skip_programs(tid)]
            self._apply_auto_category(tid)
            return events
        elif isinstance(a, (lt.file_renamed_alert, lt.file_rename_failed_alert)):
            self._renamed(tid, a.index)
        elif isinstance(a, lt.torrent_error_alert):
            if tid not in self._errored:
                self._errored.add(tid)
                log.warning("Ошибка торрента %s: %s", tid, a.message())
                return [TorrentErrored(tid, a.error.message())]
        return []

    # --- meta.json и отдельная папка ---

    def _meta_update(self, tid: str, **values) -> None:
        """Дополняет запись торрента в meta.json и сразу её сохраняет."""
        self._meta.setdefault(tid, {}).update(values)
        self._save_meta()

    def _meta_drop(self, tid: str) -> None:
        if self._meta.pop(tid, None) is not None:
            self._save_meta()

    def _save_meta(self) -> None:
        try:
            self._storage.save_meta(self._meta)
        except OSError:
            log.exception("Не удалось записать meta.json")

    def _names_without_metadata(self, tid: str, atp) -> tuple[str, frozenset[str] | None] | None:
        """Для magnet-ссылки без сведений, чьи файлы будут переименованы (отдельная папка
        выключена), — папка сохранения и что в ней лежит; для остальных — None."""
        m = self._meta.get(tid)
        if (atp.ti is not None or m is None or m.get("subfolder") is not False
                or m.get("subfolder_applied")):
            return None
        return atp.save_path, _dir_names(atp.save_path)

    def _apply_subfolder(self, tid: str) -> None:
        """Применяет к magnet-ссылке выбор «отдельная папка», если сведения уже есть,
        а выбор ещё не применён. После этого ставит `subfolder_applied`."""
        m = self._meta.get(tid)
        if m is None or "subfolder" not in m or m.get("subfolder_applied"):
            return
        h = self._handles[tid]
        ti = h.torrent_file()
        if ti is None:
            return
        layout = ti.layout()
        renames = _subfolder_renames(layout, bool(m["subfolder"]))
        if renames and not m["subfolder"]:
            # Куски, записанные до переименования, лежали в корневой папке торрента: когда все
            # файлы перенесены, она убирается, если пуста (см. _renamed). Папка, которая была
            # до прихода сведений, может быть папкой пользователя: её не трогаем, даже пустую.
            # Смотрим на папку сохранения до сведений, а не сейчас: куски могли записаться ещё
            # до этого вызова. Не знаем, что там было, — папку, которая уже есть, не трогаем.
            top = Path(layout.file_path(next(iter(renames)))).parts[0]
            save_path = h.status().save_path
            root = Path(save_path) / top
            folder, names = self._names_before.get(tid, (None, None))
            if _same_folder(folder, save_path) and names is not None:
                existed = top.casefold() in names
            else:
                existed = root.exists()
            self._renaming[tid] = (set(renames), None if existed else root)
        self._names_before.pop(tid, None)
        # Асинхронно: уже записанные куски libtorrent переносит сам.
        for i, new_path in renames.items():
            h.rename_file(i, new_path)
        self._meta_update(tid, subfolder_applied=True)

    # --- программы в торрентах ---

    def _apply_skip_programs(self, tid: str) -> list[Event]:
        """Снимает программы у magnet-ссылки, добавленной с 0.5.0, когда пришли сведения, —
        один раз (`skip_programs_applied`). Сняты все файлы — торрент на паузу."""
        m = self._meta.get(tid)
        if m is None or not m.get("skip_programs") or m.get("skip_programs_applied"):
            return []
        h = self._handles[tid]
        ti = h.torrent_file()
        if ti is None:
            return []
        programs, disguised = safety.classify([p for _, p in _real_paths(h, ti.layout())])
        values: dict = {"skip_programs_applied": True}
        events: list[Event] = []
        # До этого все файлы стояли на «пропустить» (MAGNET_HOLD_FILES): теперь — все, кроме
        # программ, а если ссылка сама выбирала файлы («&so=»), — выбранные, кроме программ.
        skipped = set(programs)
        chosen = m.get("magnet_files")
        regular = _regular_files(ti.layout())
        if chosen:
            base = [chosen[r] if r < len(chosen) else 0 for r in regular]
        else:
            base = [4] * len(regular)
        prios = [0 if i in skipped else p for i, p in enumerate(base)]
        self.set_file_priorities(tid, prios)
        # Пока все файлы стояли на «пропустить», торрент считался готовым и libtorrent отключилась
        # от участника; у торрента «только по ссылке» других источников нет — подключиться снова.
        self._connect_share_peers(tid)
        if programs:
            values["skipped_programs"] = programs
            if not any(prios):
                self.pause([tid])
                self._downloading.discard(tid)
                values["programs_paused"] = True
            events.append(ProgramsSkipped(tid, h.status().name, len(programs), len(disguised)))
        self._meta_update(tid, **values)
        return events

    def skipped_programs(self, tid: str) -> list[int]:
        """Номера файлов, снятых правилом «программа» и всё ещё снятых."""
        listed = self._meta.get(tid, {}).get("skipped_programs") or []
        prios = [f.priority for f in self.files(tid)]
        return [i for i in listed if i < len(prios) and prios[i] == 0]

    def disguised_files(self, tid: str) -> list[int]:
        """Номера маскирующихся программ среди файлов торрента (без сведений — пусто)."""
        return safety.classify([f.path for f in self.files(tid)])[1]

    def download_programs(self, tid: str) -> None:
        """«Скачать и их»: программы, снятые правилом, кроме маскирующихся, — «обычный».
        Торрент, поставленный правилом на паузу, продолжает загрузку."""
        files = self.files(tid)
        if not files:
            return
        locked = set(self.disguised_files(tid))
        prios = [f.priority for f in files]
        for i in self.skipped_programs(tid):
            if i not in locked:
                prios[i] = 4
        # set_file_priorities снимает признак паузы правилом, когда что-то выбрано.
        paused_by_rule = bool(self._meta.get(tid, {}).get("programs_paused"))
        self.set_file_priorities(tid, prios)
        if paused_by_rule and any(prios):
            self.resume([tid])

    def _forget_ticked_programs(self, tid: str, priorities: list[int]) -> None:
        """Программы, на которые поставили галочку, правилу больше не принадлежат. Торрент из
        одних программ, где что-то выбрали вручную, больше не «поставлен на паузу правилом»:
        иначе докачанный файл остался бы без пометки «из интернета» и без «Скачано»."""
        m = self._meta.get(tid)
        if m is not None and m.get("programs_paused") and any(priorities):
            del m["programs_paused"]
            self._save_meta()
            # Состояние «загрузка» могло быть ещё до паузы, и state_changed не придёт.
            self._downloading.add(tid)
        listed = m.get("skipped_programs") if m is not None else None
        if not listed:
            return
        left = [i for i in listed if i < len(priorities) and priorities[i] == 0]
        if left != listed:
            if left:
                m["skipped_programs"] = left
            else:
                del m["skipped_programs"]
            self._save_meta()

    def _mark_downloaded(self, tid: str) -> None:
        """Пометка «из интернета» каждому докачанному выбранному файлу."""
        for f, path in zip(self.files(tid), self.file_paths(tid)):
            if f.priority > 0 and f.progress >= 1.0:
                safety.mark_from_internet(path)

    def _renamed(self, tid: str, index: int) -> None:
        """Ответ на rename_file (успешный или нет). После последнего — убирает прежнюю
        корневую папку торрента вместе с пустыми папками внутри; непустые остаются."""
        pending = self._renaming.get(tid)
        if pending is None:
            return
        left, root = pending
        left.discard(index)
        if not left:
            del self._renaming[tid]
            if root is not None:
                _remove_empty_dirs(root)

    # --- приоритет торрента и очередь ---

    def _priority(self, tid: str) -> Priority:
        p = self._meta.get(tid, {}).get("priority")
        return p if p in _PRIORITY_RANK else "normal"

    def _make_view(self, tid: str, st) -> TorrentView:
        # Для «Раздавать до…»: отдано, размер выбранного, время раздачи и когда это узнано.
        # Время с завершения загрузки: seeding_duration не идёт, если часть файлов не выбрана
        # (торрент «готов», но не «раздаёт всё»). В Python-привязках — timedelta.
        done = st.finished_duration
        seconds = int(done.total_seconds()) if hasattr(done, "total_seconds") else int(done)
        self._seed_stats[tid] = (st.all_time_upload, st.total_wanted, seconds, time.monotonic())
        progress = self.stream_progress(tid)
        stream = "" if progress is None else ("ready" if progress >= 1.0 else "preparing")
        m = self._meta.get(tid, {})
        return _view(tid, st, self._priority(tid), self._waiting_name(tid),
                     bool(m.get("seed_done")), stream, progress or 0.0,
                     bool(m.get("private_share")), bool(m.get("own_share")),
                     self.category(tid), tid in self._moving)

    def _waiting_name(self, tid: str) -> str:
        by = self._waiting.get(tid)
        view = self._views.get(by) if by is not None else None
        return view.name if view is not None else ""

    def _set_waiting(self, tid: str, by: str) -> None:
        """Запоминает (или с "" сбрасывает) потеснившего торрента и обновляет вид сразу."""
        if by:
            self._waiting[tid] = by
        elif self._waiting.pop(tid, None) is None:
            return
        view = self._views.get(tid)
        if view is not None:
            self._views[tid] = replace(view, waiting_for=self._waiting_name(tid))

    def set_priority(self, tids: list[str], priority: Priority) -> None:
        """Приоритет торрентов. «Высокий» занимает место в очереди сразу (libtorrent сам ставит
        в очередь последний из качающихся); торренты на паузе только меняют место в очереди."""
        _check_priority(priority)
        self._set_priority(tids, priority)
        self._reorder()

    def move_to_top(self, tids: list[str]) -> None:
        """«Скачивать первым»: высокий приоритет и первое место в очереди (в порядке `tids`)."""
        tids = [t for t in tids if t in self._handles]
        self._set_priority(tids, "high")
        self._reorder(first=tids)

    def _set_priority(self, tids: list[str], priority: Priority) -> None:
        for tid in tids:
            if tid not in self._handles:
                continue
            self._meta_update(tid, priority=priority)
            view = self._views.get(tid)
            if view is not None:
                self._views[tid] = replace(view, priority=priority)

    def _reorder(self, first: list[str] | None = None) -> None:
        """Выстраивает очередь: приоритет (высокий, обычный, низкий), затем `first` в своём
        порядке, затем прежняя позиция. Если порядок изменился, запоминает, кого какой торрент
        обогнал (см. _track_waiting)."""
        rank_first = {tid: i for i, tid in enumerate(first or [])}
        queue = []
        for tid, h in self._handles.items():
            pos = h.queue_position()
            if pos >= 0:
                queue.append((pos, tid, h))
        old = [tid for _, tid, _ in sorted(queue, key=lambda q: q[0])]
        queue.sort(key=lambda q: (_PRIORITY_RANK[self._priority(q[1])],
                                  rank_first.get(q[1], len(rank_first)), q[0]))
        new = [tid for _, tid, _ in queue]
        if new == old:
            return
        for _, _, h in queue:
            h.queue_position_bottom()
        # Обогнавший — тот, кто был позади, а стал впереди; на паузе места не займёт и не в счёт.
        # Из нескольких — первый в новом порядке: он и занимает место. Прежние обгоны (их окно
        # ещё не прошло) остаются, если обогнавший по-прежнему впереди: перестановка вскоре после
        # повышения (например, добавление) не должна их терять.
        now = time.monotonic()
        before = {tid: i for i, tid in enumerate(old)}
        after = {tid: i for i, tid in enumerate(new)}
        self._overtaken = {
            tid: (by, until) for tid, (by, until) in self._overtaken.items()
            if until >= now and tid in after and by in after and after[by] < after[tid]}
        ahead: list[str] = []  # пройденные в новом порядке, кроме торрентов на паузе
        for tid in new:
            by = next((m for m in ahead if before[m] > before[tid]), None)
            if by is not None:
                self._overtaken[tid] = (by, now + DISPLACE_WINDOW)
            if int(self._handles[tid].flags()) & _AUTO_MANAGED:
                ahead.append(tid)

    def _track_waiting(self, tid: str, state: State) -> None:
        """По смене состояния из poll(): «Скачивается» → «В очереди» вскоре после того, как
        торрент обогнали в очереди, запоминает имя обогнавшего; любое состояние, кроме очереди,
        имя сбрасывает. Торрент, добавленный после перестановки, ею не объясняется."""
        if state != "queued":
            self._set_waiting(tid, "")
            return
        old = self._views.get(tid)
        entry = self._overtaken.get(tid)
        if (old is None or old.state != "downloading" or entry is None
                or time.monotonic() > entry[1]):
            return
        if entry[0] in self._handles:
            self._set_waiting(tid, entry[0])

    # --- данные возобновления ---

    def save_dirty(self) -> None:
        """Запрашивает данные возобновления у торрентов, изменившихся с прошлого сохранения."""
        for tid, h in self._handles.items():
            if h.need_save_resume_data():
                self._save(tid)

    def _save(self, tid: str) -> None:
        self._handles[tid].save_resume_data(_SAVE_FLAGS)
        self._saving[tid] = self._saving.get(tid, 0) + 1

    def _resume_alert(self, a) -> None:
        tid = self._tid_of(a.handle)
        # Ответ для удалённого торрента (или прежней копии добавленного заново) не записывается.
        if tid is None or self._handles[tid] != a.handle:
            return
        left = self._saving.get(tid, 0) - 1
        if left > 0:
            self._saving[tid] = left
        else:
            self._saving.pop(tid, None)
        if isinstance(a, lt.save_resume_data_failed_alert):
            log.warning("Не удалось получить данные возобновления %s: %s", tid, a.message())
            return
        params = a.params
        pending = self._pending_prio.get(tid)
        if pending is not None:
            params.file_priorities = pending
        try:
            self._storage.save_resume(tid, lt.write_resume_data_buf(params))
        except OSError:
            log.exception("Не удалось записать данные возобновления %s", tid)

    def _tid_of(self, handle) -> str | None:
        if not handle.is_valid():
            return None
        return self._lookup(handle.info_hashes())

    def _forget(self, tid: str) -> None:
        self._waiting.pop(tid, None)
        self._overtaken.pop(tid, None)
        self._handles.pop(tid, None)
        self._views.pop(tid, None)
        self._downloading.discard(tid)
        self._flushing.discard(tid)
        self._pending_prio.pop(tid, None)
        self._renaming.pop(tid, None)
        self._names_before.pop(tid, None)
        self._errored.discard(tid)
        self._saving.pop(tid, None)
        self._seed_stats.pop(tid, None)
        self._share_retry.pop(tid, None)
        self._moving.discard(tid)
        # Ждавшие этот торрент больше никого не ждут: карточка покажет общий текст очереди.
        for t in [t for t, by in self._waiting.items() if by == tid]:
            self._set_waiting(t, "")

    # --- управление ---

    def _each(self, tids: list[str]):
        return [h for h in map(self._handles.get, tids) if h is not None]

    def pause(self, tids: list[str], by_person: bool = True) -> None:
        # Поставил на паузу человек: пауза из-за VPN больше не числится, и возвращение VPN этот
        # торрент не продолжит (set_vpn_addresses ставит признак уже после своей паузы).
        self._clear_vpn_paused(tids)
        if by_person:
            self._drop_check_then_pause(tids)
        # Без снятия auto_managed очередь сессии сама возобновила бы торрент.
        for h in self._each(tids):
            h.unset_flags(lt.torrent_flags.auto_managed)
            h.pause()
        for tid in tids:
            self._set_waiting(tid, "")

    def _drop_check_then_pause(self, tids: list[str]) -> None:
        """Человек сам поставил на паузу или продолжил перенесённый торрент, пока тот
        проверялся (0.6.3): решение человека главнее — после проверки пауза не ставится."""
        dropped = False
        for tid in tids:
            m = self._meta.get(tid)
            if m is not None and m.pop("check_then_pause", None) is not None:
                dropped = True
                h = self._handles.get(tid)
                if h is not None:
                    h.unset_flags(lt.torrent_flags.upload_mode)
        if dropped:
            self._save_meta()

    def _clear_vpn_paused(self, tids: list[str]) -> None:
        cleared = False
        for tid in tids:
            m = self._meta.get(tid)
            if m is not None and m.pop("vpn_paused", None) is not None:
                cleared = True
                if not m:
                    del self._meta[tid]
        if cleared:
            self._save_meta()

    def resume(self, tids: list[str], by_person: bool = True) -> None:
        # Продолжил человек или вернулся VPN: пауза из-за VPN больше не числится.
        self._clear_vpn_paused(tids)
        if by_person:
            self._drop_check_then_pause(tids)
        # Раздача, остановленная правилом «Раздавать до…», дальше идёт без ограничения.
        changed = False
        for tid in tids:
            m = self._meta.get(tid)
            if m is not None and m.pop("seed_done", None) is not None:
                m["seed_limit"] = "none"
                changed = True
        if changed:
            self._save_meta()
        for tid in tids:
            self._errored.discard(tid)
        for tid in tids:
            h = self._handles.get(tid)
            if h is None:
                continue
            # После ошибки (например, диска) libtorrent держит торрент на паузе, пока её не снять.
            h.clear_error()
            # Своя раздача «Поделиться» — всегда вне очереди: иначе друг мог бы не подключиться.
            if not self.is_own_share(tid):
                h.set_flags(lt.torrent_flags.auto_managed)
            h.resume()

    def pause_all(self) -> None:
        self.pause(list(self._handles))

    def resume_all(self) -> None:
        # Торренты, чья раздача завершена правилом, «Продолжить все» не трогает: иначе
        # «приостановить все / продолжить все» снимало бы ограничение со всех.
        self.resume([tid for tid in self._handles
                     if not self._meta.get(tid, {}).get("seed_done")])

    def remove(self, tids: list[str]) -> dict[str, list[str]]:
        """Убирает торренты из сессии; файлы на диске остаются.

        Возвращает для каждого tid пути верхнего уровня на диске (для удаления в Корзину),
        включая файл частей `.<tid>.parts`, если он есть.
        Из списка торрент пропадает сразу, `TorrentRemoved` выдаёт `poll()`.
        """
        out = {}
        for tid in tids:
            h = self._handles.get(tid)
            if h is None:
                continue
            ti = h.torrent_file()
            save_path = h.status().save_path
            out[tid] = ([] if ti is None else
                        _top_level_paths(save_path, [p for _, p in _real_paths(h, ti.layout())]))
            # Куски, общие с невыбранными файлами, libtorrent хранит в `.<хеш>.parts` в папке
            # сохранения: этот файл тоже принадлежит торренту.
            parts = Path(save_path) / f".{tid}.parts"
            if parts.is_file() and not parts.is_symlink():
                out[tid].append(str(parts))
            self._forget(tid)
            self._removing.add(tid)
            self._ses.remove_torrent(h)
            self._delete_stored(tid)
            self._meta_drop(tid)
        return out

    def _delete_stored(self, tid: str) -> None:
        """Удаляет `.resume` и `.torrent` торрента; ошибку только записывает в журнал
        (remove() повторяет попытку в poll(), когда придёт torrent_removed_alert)."""
        try:
            self._storage.delete_torrent(tid)
        except OSError:
            log.exception("Не удалось удалить данные торрента %s", tid)

    def recheck(self, tids: list[str]) -> None:
        for h in self._each(tids):
            h.force_recheck()

    def files(self, tid: str) -> list[FileView]:
        h = self._handles.get(tid)
        ti = h.torrent_file() if h is not None else None
        if ti is None:
            return []
        layout = ti.layout()
        done = h.file_progress()
        prio = h.get_file_priorities()
        pending = self._pending_prio.get(tid)
        if pending is not None:
            if pending == prio:
                del self._pending_prio[tid]
            else:
                prio = pending
        out = []
        for n, (i, path) in enumerate(_real_paths(h, layout)):
            size = layout.file_size(i)
            out.append(FileView(n, path, size, done[i] / size if size else 1.0, prio[i]))
        return out

    def file_paths(self, tid: str) -> list[str]:
        """Абсолютные пути обычных файлов торрента (без pad-файлов) — для удаления только своих
        файлов. Пусто для неизвестного tid и для торрента без метаданных."""
        h = self._handles.get(tid)
        ti = h.torrent_file() if h is not None else None
        if ti is None:
            return []
        save_path = h.status().save_path
        return [str(Path(save_path) / p) for _, p in _real_paths(h, ti.layout())]

    def content_path(self, tid: str) -> str | None:
        """Что открывать по «Открыть папку»: единственная верхняя папка торрента, если она одна,
        иначе папка сохранения. Неизвестный tid — None."""
        h = self._handles.get(tid)
        if h is None:
            return None
        save_path = h.status().save_path
        ti = h.torrent_file()
        if ti is None:
            return save_path
        paths = [p for _, p in _real_paths(h, ti.layout())]
        tops = _top_level_paths(save_path, paths)
        # Верхний компонент — папка, если он у всех файлов не последний (одиночный файл — не папка).
        if len(tops) == 1 and all(len(Path(p).parts) > 1 for p in paths):
            return tops[0]
        return save_path

    def relocate(self, tid: str, save_path: str) -> None:
        """Указывает торренту другую папку, где уже лежат его данные; ничего не переносит.
        Затем ошибка снимается, данные проверяются заново, торрент возобновляется."""
        h = self._handles.get(tid)
        if h is None:
            return
        h.move_storage(save_path, lt.move_flags_t.reset_save_path)
        h.clear_error()
        h.force_recheck()
        if not self.is_own_share(tid):
            h.set_flags(lt.torrent_flags.auto_managed)
        h.resume()
        self._errored.discard(tid)

    def magnet_uri(self, tid: str) -> str:
        """Magnet-ссылка торрента; неизвестный tid — пустая строка."""
        h = self._handles.get(tid)
        return lt.make_magnet_uri(h) if h is not None else ""

    def set_file_priorities(self, tid: str, priorities: list[int]) -> None:
        """Приоритеты обычных файлов (значения из FILE_PRIORITIES, 0 — пропустить).
        Без метаданных ничего не делает."""
        h = self._handles.get(tid)
        ti = h.torrent_file() if h is not None else None
        if ti is None:
            return
        prio = _file_priorities(ti.layout(), priorities)
        h.prioritize_files(prio)
        self._pending_prio[tid] = prio
        self._forget_ticked_programs(tid, priorities)

    def trackers(self, tid: str) -> list[TrackerView]:
        h = self._handles.get(tid)
        if h is None:
            return []
        return [TrackerView(t["url"], _tracker_status(t)) for t in h.trackers()]

    def peers(self, tid: str) -> list[PeerView]:
        h = self._handles.get(tid)
        if h is None:
            return []
        return [PeerView(_address(p.ip), p.client.decode("utf-8", "replace"),
                         p.payload_down_speed, p.payload_up_speed, p.progress)
                for p in h.get_peer_info()]

    def has_incoming(self) -> bool:
        """Было ли с запуска хоть одно входящее соединение (признак открытого порта)."""
        return self._incoming

    def listen_port(self) -> int:
        return self._ses.listen_port()

    def connect_peer(self, tid: str, host: str, port: int) -> None:
        self._handles[tid].connect_peer((host, port))

    def totals(self) -> tuple[int, int]:
        views = self._views.values()
        return sum(v.down_rate for v in views), sum(v.up_rate for v in views)

    def dht_nodes(self) -> int:
        return self._dht_nodes

    def shutdown(self, timeout: float = 10.0, move_timeout: float = 1800.0) -> None:
        """Сохраняет данные возобновления всех торрентов и состояние сессии, затем закрывает её.

        Сначала ждёт идущие переносы файлов (не дольше `move_timeout` секунд): данные
        возобновления должны запомнить новую папку. Ответов libtorrent ждёт не дольше `timeout`
        секунд. Повторный вызов ничего не делает.
        """
        if self._ses is None:
            return
        self._wait_moves(move_timeout)
        for tid in self._handles:
            self._save(tid)
        deadline = time.monotonic() + timeout
        while self._saving:
            left = deadline - time.monotonic()
            if left <= 0:
                log.warning("Не дождались данных возобновления: %s", ", ".join(self._saving))
                break
            self._ses.wait_for_alert(int(min(left, 0.5) * 1000) + 1)
            for a in self._ses.pop_alerts():
                if isinstance(a, (lt.save_resume_data_alert, lt.save_resume_data_failed_alert)):
                    self._resume_alert(a)
        try:
            # Только состояние DHT: настройки (в том числе пароль прокси) в файл не пишутся —
            # при запуске их всё равно задают текущие Settings.
            state = self._ses.session_state(lt.save_state_flags_t.save_dht_state)
            self._storage.save_session(lt.write_session_params_buf(state))
        except OSError:
            log.exception("Не удалось записать состояние сессии")
        self._handles.clear()
        self._views.clear()
        self._saving.clear()
        # Деструктор libtorrent.session ждёт остановки сессии.
        self._ses = None
