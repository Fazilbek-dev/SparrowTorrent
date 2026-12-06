"""Движок: обёртка над одной libtorrent.session. Единственный модуль, импортирующий libtorrent.

Особенности Python-API libtorrent 2.1.3, на которые опирается код:
- `settings_pack` в Python недоступен: настройки передаются словарём
  в `lt.session({...})` и `session.apply_settings(dict)`.
- Устаревшие вызовы (дают DeprecationWarning) не используются: `session.status()`,
  `torrent_info.files()`. Скорости суммируются по торрентам, число DHT-узлов берётся
  из `post_session_stats()` → `session_stats_alert.values["dht.dht_nodes"]`,
  `.torrent` читается через `load_torrent_buffer()`, список файлов — через `ti.layout()`.
- Торренты 2.x бывают гибридными (v1+v2) и содержат pad-файлы. Список `wanted`
  относится только к обычным файлам, pad-файлы пропускаются.
- `tid` — hex v1-хеша (как в `magnet:?xt=urn:btih:`), для чистого v2 — первые 40 знаков v2-хеша.
- Флаги `auto_managed` + `paused` означают «в очереди»: такой торрент сессия запустит сама.
  Поэтому добавление с `start=False` ставит `paused` и снимает `auto_managed`.
"""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import libtorrent as lt

from torrentclient.settings import Settings
from torrentclient.storage import Storage

log = logging.getLogger(__name__)

DHT_BOOTSTRAP_NODES = "dht.libtorrent.org:25401,dht.transmissionbt.com:6881"
PORT_RANGE = (49152, 65000)

_PAUSED = int(lt.torrent_flags.paused)
_AUTO_MANAGED = int(lt.torrent_flags.auto_managed)
_CHECKING = {
    lt.torrent_status.checking_files,
    lt.torrent_status.checking_resume_data,
    lt.torrent_status.queued_for_checking,
}
_COMPLETE = {lt.torrent_status.seeding, lt.torrent_status.finished}

State = Literal["metadata", "checking", "downloading", "seeding", "paused", "queued", "error"]


class AlreadyAddedError(Exception):
    def __init__(self, tid: str) -> None:
        super().__init__(f"Торрент уже добавлен: {tid}")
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


Event = TorrentFinished | TorrentErrored | MetadataReceived | TorrentRemoved


def _settings_pack(s: Settings) -> dict:
    """Настройки сессии из Settings. Значения вне допустимых границ приводятся к ним."""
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
        "download_rate_limit": max(0, s.download_limit_kib) * 1024,
        "upload_rate_limit": max(0, s.upload_limit_kib) * 1024,
        "active_downloads": max(1, s.max_active_downloads),
        "active_seeds": max(1, s.max_active_seeds),
        "active_limit": max(1, s.max_active_total),
        "connections_limit": 500,
        "unchoke_slots_limit": 20,
        "alert_mask": int(
            lt.alert_category.status
            | lt.alert_category.error
            | lt.alert_category.storage
            | lt.alert_category.port_mapping
            | lt.alert_category.peer
        ),
    }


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


def _tid(ih) -> str:
    return str(ih.v1) if ih.has_v1() else str(ih.v2)[:40]


def _candidate_tids(ih) -> list[str]:
    out = []
    if ih.has_v1():
        out.append(str(ih.v1))
    if ih.has_v2():
        out.append(str(ih.v2)[:40])
    return out


def _view(tid: str, st) -> TorrentView:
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
    )


def _file_priorities(layout, wanted: list[bool]) -> list[int]:
    pad = int(lt.file_storage.flag_pad_file)
    regular = [i for i in range(layout.num_files()) if not int(layout.file_flags(i)) & pad]
    if len(wanted) != len(regular):
        raise ValueError(f"wanted: ожидалось {len(regular)} значений, получено {len(wanted)}")
    prio = [0] * layout.num_files()
    for i, w in zip(regular, wanted):
        prio[i] = 4 if w else 0
    return prio


class Engine:
    def __init__(self, storage: Storage, settings: Settings, overrides: dict | None = None) -> None:
        self._storage = storage
        self._settings = settings
        if not 1024 <= settings.listen_port <= 65535:
            settings.listen_port = random.randint(*PORT_RANGE)
            storage.save_settings(settings)
        self._ses = lt.session(_settings_pack(settings) | (overrides or {}))
        self._handles: dict[str, lt.torrent_handle] = {}
        self._views: dict[str, TorrentView] = {}
        # Торренты, которые побывали в состоянии «загрузка»: только для них выдаётся TorrentFinished.
        self._downloading: set[str] = set()
        # Докачанные торренты, для которых ждём cache_flushed_alert перед TorrentFinished.
        self._flushing: set[str] = set()
        self._dht_nodes = 0

    # --- добавление ---

    def add_torrent_file(self, path: str, save_path: str, start: bool = True,
                         wanted: list[bool] | None = None) -> str:
        data = Path(path).read_bytes()
        atp = lt.load_torrent_buffer(data)
        if wanted is not None:
            atp.file_priorities = _file_priorities(atp.ti.layout(), wanted)
        tid = self._add(atp, atp.ti.info_hashes(), save_path, start)
        self._storage.save_torrent_file(tid, data)
        return tid

    def add_magnet(self, uri: str, save_path: str, start: bool = True) -> str:
        atp = lt.parse_magnet_uri(uri)
        return self._add(atp, atp.info_hashes, save_path, start)

    def _add(self, atp, ih, save_path: str, start: bool) -> str:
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
        self._handles[tid] = h
        self._views[tid] = _view(tid, h.status())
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
        self._ses.post_torrent_updates()
        self._ses.post_session_stats()
        events: list[Event] = []
        for a in self._ses.pop_alerts():
            if isinstance(a, lt.session_stats_alert):
                self._dht_nodes = a.values.get("dht.dht_nodes", 0)
            elif isinstance(a, lt.state_update_alert):
                for st in a.status:
                    tid = self._lookup(st.info_hashes)
                    if tid is not None:
                        self._views[tid] = _view(tid, st)
            elif isinstance(a, lt.torrent_removed_alert):
                tid = self._lookup(a.info_hashes)
                if tid is not None:
                    self._forget(tid)
                    events.append(TorrentRemoved(tid))
            elif isinstance(a, (lt.state_changed_alert, lt.torrent_finished_alert,
                                lt.cache_flushed_alert, lt.metadata_received_alert,
                                lt.torrent_error_alert)):
                tid = self._tid_of(a.handle)
                if tid is not None:
                    events += self._torrent_alert(tid, a)
        return events

    def _torrent_alert(self, tid: str, a) -> list[Event]:
        if isinstance(a, lt.state_changed_alert):
            if a.state == lt.torrent_status.downloading:
                self._downloading.add(tid)
        elif isinstance(a, lt.torrent_finished_alert):
            # «Готово» наступает, когда куски проверены, но ещё могут лежать в буфере записи.
            # Событие выдаётся после flush_cache, чтобы файлы на диске уже были целыми.
            if tid in self._downloading:
                self._downloading.discard(tid)
                self._flushing.add(tid)
                a.handle.flush_cache()
        elif isinstance(a, lt.cache_flushed_alert):
            if tid in self._flushing:
                self._flushing.discard(tid)
                return [TorrentFinished(tid, a.torrent_name)]
        elif isinstance(a, lt.metadata_received_alert):
            return [MetadataReceived(tid)]
        elif isinstance(a, lt.torrent_error_alert):
            log.warning("Ошибка торрента %s: %s", tid, a.message())
            return [TorrentErrored(tid, a.error.message())]
        return []

    def _tid_of(self, handle) -> str | None:
        if not handle.is_valid():
            return None
        return self._lookup(handle.info_hashes())

    def _forget(self, tid: str) -> None:
        self._handles.pop(tid, None)
        self._views.pop(tid, None)
        self._downloading.discard(tid)
        self._flushing.discard(tid)

    def listen_port(self) -> int:
        return self._ses.listen_port()

    def connect_peer(self, tid: str, host: str, port: int) -> None:
        self._handles[tid].connect_peer((host, port))

    def totals(self) -> tuple[int, int]:
        views = self._views.values()
        return sum(v.down_rate for v in views), sum(v.up_rate for v in views)

    def dht_nodes(self) -> int:
        return self._dht_nodes

    def shutdown(self) -> None:
        """До задачи 5 только закрывает сессию (деструктор libtorrent.session ждёт её остановки)."""
        self._handles.clear()
        self._views.clear()
        self._ses = None
