# Changelog

## 0.6.4

Leftover small things after 0.6.1–0.6.3.

- The watched folder takes a .torrent only once it has been fully copied instead of marking a half-copied file as damaged. It can be the same folder as your downloads: a .torrent saved by the browser is added by itself, while a .torrent inside your own downloads isn't. If the folder is disconnected, that goes to the log.
- Default category names follow the language, and their folders no longer change: after switching the language “Movies” leads to the same folder as before. Categories you renamed stay as they are.
- The hint after a failed move says how to retry in that case: with “Move to destination folder” in the menu or by choosing the category again.
- In the bring-in window, “Check again” no longer resets your ticks.
- A torrent force-started in uTorrent comes over running. An unfinished auto-managed torrent from qBittorrent knows where to move once it finishes.

## 0.6.3

Polish after 0.6.1 and 0.6.2: clear messages and small fixes.

- Errors when downloading by link or moving files are now in the app's language: “the site answered with error 404”, “the file is too big”, “files with the same names are already in the folder”, “the disk is full” and others.
- If moving a finished torrent out of the temporary folder failed, you can try again: “Move to destination folder” in the torrent's menu.
- A magnet link in the temporary folder no longer moves to its destination too early, only once it has finished downloading. If no category was found for it, the finished files go to the folder the add window showed.
- The add window remembers only a folder you chose yourself: a category's folder is no longer offered for “No category”.
- The add-by-link window shows the torrent's name and the site instead of an internal file name.
- Looking for qBittorrent and uTorrent happens in the background: the window doesn't freeze even if the old program's folders are on a disconnected drive. The summary says so honestly when nothing new was brought in.
- A torrent brought in from uTorrent and paused or resumed during its check no longer pauses itself.
- Magnet links from qBittorrent follow the “separate folder” setting.

## 0.6.2

Bring your torrents over from other programs: from qBittorrent and uTorrent in one go, without downloading anything again. And add a .torrent just by pasting a link to it.

- “Bring in from another program…” in the gear menu: the app finds the torrents of qBittorrent, uTorrent and BitTorrent on this computer and lists them with checkboxes. Files stay where they are; folders, pause, file choices and categories come along with the torrents. Torrents from qBittorrent are ready right away, without a recheck; torrents from uTorrent after their files are checked.
- Close the old program before bringing torrents in: Sparrow Torrent asks you to. Nothing in its data is changed or deleted — remove the torrents there yourself once you've checked everything is in place.
- At the first start Sparrow Torrent asks once whether to bring in the torrents it found. If you say no, it won't ask again; the menu item stays.
- “Share until…” counts from the moment a torrent is brought in: torrents that shared a lot in the old program don't stop right away.
- The “By link” button (formerly “Magnet link”) takes both a magnet link and a .torrent file address (http:// or https://). You can also drag a link from the browser onto the window. The app downloads only that file, and the same way torrents go: with “Hide my address” — through the proxy or only through the VPN.
- Sites that need you to sign in return a sign-in page instead of the torrent when opened by link without signing in, and the app says so. Download such a .torrent in your browser and open it with a double click.

## 0.6.1

Order in your files: movies, music, programs and books go into their own folders by themselves.

- Categories: “Movies”, “Music”, “Programs”, “Books” and “Other”, each with its own folder inside the downloads folder. In the add window the app suggests a category from the torrent's contents (whichever files take up the most space), and the files download straight into its folder. You can change the suggestion or pick a folder yourself — then the torrent downloads there.
- A magnet link's contents aren't known yet, so it defaults to “Decide automatically”: the category is chosen when the torrent's info arrives.
- Categories are on the left, under the filters, with the number of torrents. You can change a torrent's category in its menu: downloaded files move to the new category's folder. If files with the same names are already there, the app leaves them alone and tells you the move failed.
- Your own categories, their names and folders are in “Settings → Categories”.
- “While downloading, keep files in a folder”: unfinished downloads stay in a separate folder, and the app moves finished ones to the category folder.
- “Add .torrent files from a folder”: a new .torrent that appears in the chosen folder is added by itself, without a window, with the suggested category. The added file is renamed to “.torrent.added” so it isn't added twice.

## 0.6.0

You can share your files with friends so that only someone with the link can get them. And the computer no longer falls asleep in the middle of a download and can shut itself down when everything is downloaded.

- “Share…” on the toolbar and in the gear menu: choose a file or a folder, the app makes a torrent from it, starts sharing and gives you a link for a friend. Such a torrent is never announced anywhere — not in peer search, not to trackers, not on the home network — so only the person you gave the link to can find and download the files. Your friend opens it in Sparrow Torrent and connects to you directly.
- For your friend to connect, your computer must be reachable from the internet: usually that's port forwarding on the router (UPnP), which is on by default. The “Share” window shows whether the port could be opened. If your provider changes your address, copy the link again with “Copy link for a friend” in the torrent menu. Sharing isn't available in “Through a proxy” mode.
- Removing your own share doesn't delete your files: they're the originals.
- “Keep the computer awake while downloading” in “Settings → General”, on by default. Sharing and paused torrents don't keep it awake.
- “Shut down the computer when everything is downloaded” in the gear menu and the tray. When everything is done, a window counts down 60 seconds with a “Cancel” button. Torrents paused because the VPN dropped delay the shutdown.
- When a magnet link has only one source, the app reconnects to it after 10 seconds instead of a minute.

## 0.5.2

Torrents get in the way less: a quiet mode for when you need the internet, sharing for as long as you decide, and you can watch a movie before it finishes downloading.

- Quiet mode: a turtle at the bottom of the window, next to the speeds. While it’s on, the quiet limits apply (by default 1 MB/s download, 205 KB/s upload). In “Settings → Speed” you can change them and turn on a schedule: time and days of the week, for example weekdays from 9 to 18. Clicking the turtle lasts until the next change in the schedule.
- “Share until…” in “Settings → General”: no limit (as before), until I’ve shared as much, 24 hours or 7 days. Then the torrent pauses with “Sharing finished” or is removed from the list; the files stay. A single torrent can have its own value in its menu. “Resume” on such a torrent lifts the limit, while “Resume all” leaves it alone.
- “Watch while downloading” in the torrent menu and on the “Files” tab (right-click a video file). The file downloads in order, its start and end first. When the start is ready, the card shows “Ready to watch”, and the “Watch” button opens the file in your player. If downloading is slower than playback, the player will stop and wait.

## 0.5.1

You can now hide your address from other peers and trackers: through a VPN or through a SOCKS5 proxy. By default everything works as before; turn it on in “Settings → Advanced → Hide my address”.

- “Through VPN”: choose the VPN connection from the Windows list. Torrents work only through it. If the VPN drops, all torrents pause and nothing goes around the VPN. When it’s back, exactly the torrents that were running continue, even after the app was restarted. The bottom of the window shows “Through VPN” or “VPN is off — torrents are paused”.
- “Through a SOCKS5 proxy”: address, port, login and password. The password is stored encrypted by Windows. The “Check” button and the check after saving tell you whether the proxy works. If the proxy doesn’t pass UDP, torrents without trackers won’t find peers: for full speed a VPN is better.
- While your address is hidden, UPnP and peer search in your home network are off: they could reveal your address.
- “Anonymous mode” doesn’t tell peers and trackers the app’s name and version. It doesn’t hide your address and is off by default.
- Updates are still checked directly on GitHub.

## 0.5.0

Programs inside torrents are no longer downloaded on their own: a fake “movie” can’t slip a harmful program onto your computer.

- If a torrent contains programs (`.exe`, `.msi`, `.bat`, `.lnk` shortcuts and others), they aren’t downloaded by default. In the add window, a yellow bar above the file list names these files and has a “Download them too” button: if you want a game or an installer, it takes one click.
- For a magnet link the file list arrives later. Programs are unchecked as soon as it arrives, and a notification appears in the tray: click it to open the “Files” tab of that torrent. A torrent that contains nothing but programs is paused.
- Files that pose as something else (`movie.mp4.exe`, hidden letter reversal in the name, many spaces before the extension) are shown in red. Neither “Download them too” nor a folder checkbox turns them on: only the checkbox on the file itself.
- Every downloaded file gets the same “from the internet” mark as files from a browser. Windows asks before running a program, and Word and Excel open the document in Protected View. On stripped-down Windows builds without SmartScreen this question may not appear: then the unchecked boxes are what protects you.
- Torrents that were already in your list don’t change.
- “About”, the Windows apps list and the app file’s properties now name the author: Fazilbek (Fazilbek-dev).

## 0.4.1

The app file is now called `SparrowTorrent.exe`, and the app folder is “Sparrow Torrent”. The update moves everything by itself: your downloads and settings are kept.

- The app is installed into the “Sparrow Torrent” folder next to the old “TorrentClient” folder, and the files of the old version are removed from there. If you chose a folder with a different name yourself, the app stays in it.
- On first launch, your downloads and settings move from `%APPDATA%\TorrentClient` to `%APPDATA%\SparrowTorrent`.
- Opening .torrent files and magnet links and the icon pinned to the taskbar are switched to the new file.
- Windows may ask once whether to allow `SparrowTorrent.exe` network access (firewall). Allow it: that way other peers can connect to you.
- The project on GitHub is now called [SparrowTorrent](https://github.com/Fazilbek-dev/SparrowTorrent). Old links still work.
- The gear icon is now exactly in the center of its button.

## 0.4.0

The app is now called Sparrow Torrent (formerly “Vorobey”). Files, folders, `TorrentClient.exe` and the installer are still named `TorrentClient`, so updating works as usual and your downloads and settings are kept.

- The app speaks 11 languages: English, Русский, Español, Português (Brasil), Français, Deutsch, Türkçe, Українська, O‘zbekcha, 简体中文, 日本語. Choose one in “Settings → Appearance → Language”; it changes right after “Save”, no restart needed.
- “Same as Windows” uses the language of Windows, or English if the app doesn't have it. After updating from 0.3.x the app stays in Russian until you choose another language.
- Numbers, sizes, speed and time follow the chosen language: for example, “0.12×” in English and “0,12×” in Russian.
- From the next update on, the “Update available” window shows what's new in the app's language.
- The installer speaks the language of Windows (9 languages; on Uzbek and Chinese Windows it is in English). The Start menu and the desktop get one “Sparrow Torrent” shortcut; old shortcuts are removed.
- If the drive has no Recycle Bin, the button for deleting files now plainly says “Delete permanently”.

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
