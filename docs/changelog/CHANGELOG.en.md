# Changelog

## 0.3.1

- The window no longer freezes when the download folder is on a disconnected network drive: free space is now checked in the background.
- Adding a magnet link to a folder on a network drive no longer holds up the window either.
- While the window is minimized, the bar at the bottom is no longer updated for nothing. When you restore the window, it shows fresh data right away.

## 0.3.0

The app is now called “Vorobey” (Russian for “sparrow”). Files, folders, `TorrentClient.exe` and the installer are still named `TorrentClient`, so updating from 0.2.1 works as usual and your downloads and settings are kept.

- New name and new icon.
- New look: torrents are shown as cards, with filters on the left and a status bar at the bottom. The window menu is replaced by a gear button: “Settings”, “Check for updates”, “About”, “Exit”.
- “Dark”, “Light” and “Same as Windows” themes, five accent colors, “Normal” or “Large” text. Settings are split into sections, and changes to the look show right away.
- The window remembers its size, position and monitor.
- Clear states instead of technical ones: what is happening with a torrent and what to do if it has stopped.
- Speed is shown in MB/s (bytes) and roughly in Mbit/s (bits). Time left includes seconds.
- Instead of a bare “ratio”, the card says “Uploaded: 0.12× of downloaded”. This only matters on private trackers.
- Torrent priority: “High” gets a download slot right away, and the lowest of the downloading torrents waits in the queue and shows “Will continue after ‘…’”. Paused torrents are not affected. Priority doesn’t speed anything up; it decides which torrents download now.
- File priority: “High”, “Normal”, “Low”, “Don’t download”. Unchecking a file means “Don’t download”.
- “Put in a separate folder” checkbox in the add window (remembered) and in “Settings → General”. On by default; single-file torrents get a folder too.
- Free disk space is shown in the add window and in the status bar.
- On an error card, the “Choose another folder” button doesn’t move anything: the torrent starts looking in the new folder and checks the files again.

## 0.2.1

- Fixed: the update check could say “no connection to GitHub” when too many requests to the GitHub API came from your address (a VPN or a provider’s shared address). The app now reads release details straight from the release files, without the API.

## 0.2.0

- Update the app from the “Help → Check for updates” menu; automatic checking is a checkbox in the settings (off by default).

## 0.1.0

- First version.
