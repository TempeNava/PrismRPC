# PrismRPC

Discord Rich Presence for [Prism Launcher](https://prismlauncher.org/), with no mod to install in your modpacks.

PrismRPC shows your Prism instance name, the Minecraft version and loader, your mod count, and whether you're on the main menu, in singleplayer or on a server. It installs once and then works for every instance.

![PrismRPC status on a Discord profile](docs/screenshot.png)

![PrismRPC status on a Discord profile](docs/image.png)

> **macOS support is new and has not been tried on a real Mac.** It is built and tested automatically on GitHub's Macs against a stand-in for Discord. Please [report](../../issues) what works and what doesn't.

## Features

- **Instance name as the title.** Your profile shows e.g. *Cube Warper* instead of a generic "Minecraft".
- **Live status.** Reads the game log to switch between `Main Menu`, `Playing Singleplayer` and `Playing on <server>`.
- **Play-time timer.** Counts since the game launched, or since you joined a world or server (your choice).
- **Total play time per modpack.** Hover the pack icon on your profile to see how long you've played that instance in total (Prism's own count plus the current session), and see it at the top of the tray menu.
- **Pack icon and "View modpack" button** for modpacks installed through Prism from **Modrinth** or **CurseForge**.
- **Tray icon while playing** with *Pause status*, *Settings* and *Quit*.
- **Settings window** (Start menu → *PrismRPC Settings*). Changes apply to running games straight away, except that turning PrismRPC or an instance back on applies from the next launch if it was off when the game started.
- **Per-instance on/off.** Hide your status for the instances you don't want to share.
- **Play statistics.** Every session is recorded locally (`stats.json`, never uploaded): session count, total and average time, longest session, today and the last 7 days, day streaks, busiest weekday and usual start time, a bar chart per weekday, and your share per instance. Open the **Stats** tab in settings, or run `PrismRPC.exe --stats`.
- **Session number and streak on your profile.** Hovering the pack icon also shows e.g. *session #47 • 5-day streak* (can be switched off).
- **Milestone pop-ups.** A tray notification on session #10, 25, 50, 100, ... and on 3, 7, 14, 30, ... day streaks.
- **Rank title.** Hover the pack icon to see your rank for that instance, from *Newcomer* up to *Eternal*, by hours played.
- **Daily goal** (off by default). Pick 1 to 4 hours and get a pop-up when you reach it; sessions that cross midnight count toward the right day.
- **Break reminder** (off by default). A stretch reminder every 1, 2 or 3 hours of continuous play.
- **Personal record pop-up.** Tells you when a session becomes your longest one.
- **Everything is a switch.** Each line of your status and each feature above has its own toggle in the settings window.
- **Update check.** Tells you when a new release is out.
- **Stays out of the way.** If an instance already has a Rich Presence mod (CraftPresence, Simple RPC, ...), PrismRPC does nothing for that instance.
- **Resilient.** Reconnects if Discord is restarted, and clears your status when the game closes.

## Install

1. Download `PrismRPC-Setup.exe` from the [Releases](../../releases) page.
2. Close Prism Launcher completely.
3. Run `PrismRPC-Setup.exe` once. The settings window opens when it's done.
4. Launch any instance from Prism.

The installer is unsigned, so Windows SmartScreen may warn you the first time. Choose **More info → Run anyway**.

### What the installer does

- Copies the app to `%LOCALAPPDATA%\PrismRPC\app`.
- Sets Prism's global **Pre-launch** and **Post-exit** commands (Settings → Custom Commands), after saving a backup as `prismlauncher.cfg.bak`.
- Adds a Start menu shortcut, *PrismRPC Settings*.
- If you already use your own commands in Prism, it leaves them untouched and tells you instead of overwriting them.

Your settings are stored in `%LOCALAPPDATA%\PrismRPC\settings.json`. PrismRPC adds no startup entry and touches no registry keys. It uses the network only for pack icons (Modrinth, [CFWidget](https://cfwidget.com) for CurseForge) and the GitHub update check, and caches the results.

### Uninstall

Close Prism, then run:

```
"%LOCALAPPDATA%\PrismRPC\app\PrismRPC.exe" --uninstall
```

and delete the `%LOCALAPPDATA%\PrismRPC` folder.

## Install on macOS

1. From the [Releases](../../releases) page download `PrismRPC-macOS-arm64.zip` (Apple Silicon) or `PrismRPC-macOS-x86_64.zip` (Intel).
2. Unzip it and move `PrismRPC.app` to Applications.
3. Quit Prism Launcher completely, then open PrismRPC.
4. The app is not notarized, so macOS blocks it the first time. Go to **System Settings → Privacy & Security** and choose **Open Anyway**.

It installs to `~/Library/Application Support/PrismRPC` and sets Prism's launch commands the same way as on Windows. To change settings, open PrismRPC again (with Prism closed) or use the menu bar icon while playing.

To uninstall, quit Prism, run the line below, then delete the folder above and the app:

```
/Applications/PrismRPC.app/Contents/MacOS/PrismRPC --uninstall
```

## How it works

When an instance starts, Prism runs PrismRPC as its pre-launch command. It starts a small background process and returns immediately, so game start-up isn't delayed. That process follows the instance's `latest.log` to work out what you're doing and updates Discord. When the game closes, Prism runs PrismRPC with `--stop` and the status is cleared. Each instance is tracked separately, so several can run at once.

## Settings

| Option | What it does |
|---|---|
| Enable PrismRPC | Master switch |
| Tray icon | Show the tray icon while playing (applies next launch) |
| Check for new versions | Daily update check |
| Server address | `Playing on <server>` vs `Playing Multiplayer` (off by default, so private servers stay private) |
| Number of mods | Show the mod count |
| Total play time | Show the instance's total play time when hovering the pack icon |
| Session number and streak | Add them to the pack icon's hover text |
| Rank title | Add your rank to the pack icon's hover text |
| Stats on the card | Every 20 s the version line shows play time, rank, `#session` and streak instead (for when Discord shows no hover text) |
| Activity line | `Main Menu` / `Playing Singleplayer` / server line |
| Minecraft version and loader | The `Minecraft 1.21 (Fabric)` part of the status |
| Modpack icon | Look the pack up on Modrinth / CurseForge (with the button also off, no request is made) |
| Record play statistics | Keep the session history in `stats.json`; the goal and record pop-ups need it |
| Milestones / New personal record | Pop-ups from the tray icon (they need the tray icon) |
| Daily play-time goal, Goal | Pop-up when today's play time reaches 1 to 4 hours (off by default) |
| Break reminder, Remind every | Pop-up every 1 to 3 hours of play (off by default) |
| "View modpack" button | Shown to other people on your profile (Discord doesn't show you your own buttons) |
| Timer | Since launch / since joining a world / hidden |
| Instances | Untick an instance to hide its status |

Fixed values (Discord application ID, polling intervals, the list of Rich Presence mods to defer to) are in [`config.py`](config.py).

**Forking?** Create your own application in the [Discord Developer Portal](https://discord.com/developers/applications), change `FALLBACK_IMAGE` to an `https://` link to your own icon (or the key of a Rich Presence art asset you uploaded), set your own `CLIENT_ID`, and set `GITHUB_REPO` (e.g. `"yourname/yourrepo"`, a full GitHub URL works too) to turn on the update check.

## Build from source

Requires Python 3.8+ on Windows.

```
pip install -r requirements.txt
build.bat
```

This produces `dist\PrismRPC-Setup.exe`. It first builds the app as a folder, then wraps that folder in a one-file installer. The installed app is a folder build on purpose: a one-file exe unpacks itself to a temp folder on every launch, which is slow and can trigger "Failed to remove temporary directory" warnings when Prism runs it for a split second.

For development, `python main.py --settings` opens the settings window, `python main.py --diagnose <instance folder>` prints what PrismRPC sees for an instance, and `python main.py --stats` prints your play statistics, and `python test_prismrpc.py` runs the self-check.

## Is it safe?

PrismRPC is an unsigned program, so Windows SmartScreen warns about it, and a few antivirus engines on [VirusTotal](https://www.virustotal.com) flag it with generic *heuristic* labels (such as `Trojan.Win32.Generic`). That is common for unsigned apps built with PyInstaller. It also does things that look suspicious to heuristics: it edits Prism's config file, starts a background process and creates a Start menu shortcut.

I can't promise a scanner will never flag it, but you don't have to take my word for it:

- **Read the source.** It's all in this repo, and everything it does is described above.
- **Build it yourself** with `build.bat`.
- **Check your download** (releases from 1.2.2). `Get-FileHash PrismRPC-Setup.exe` in PowerShell should print the hash in the release's `SHA256SUMS.txt`. With the [GitHub CLI](https://cli.github.com), `gh attestation verify PrismRPC-Setup.exe --repo TempeNava/PrismRPC` also confirms that GitHub Actions built the file from this repo.
- **VirusTotal scan:** [view the scan](https://www.virustotal.com/gui/file/db6e0df5129e87257566311dae7c68f6d4a99eae464e7e260522bb975d98afdd?nocache=1)

## Troubleshooting

- **No status in Discord.** Discord must be running, and *Settings → Activity Privacy → Share your detected activity* must be on.
- **Installer says a command is already set.** You have your own Pre-launch/Post-exit command in Prism. Clear it (Settings → Custom Commands) or chain the commands yourself, then run the installer again.
- **Installer says Prism is running.** Prism rewrites its settings when it exits, which would undo the change. Close it completely, including the tray icon, and retry.
- **No pack icon or button.** Only packs installed through Prism's Modrinth or CurseForge browser have an ID to look up. Hand-made instances show the default icon.
- **Wrong or missing server/singleplayer state.** The state comes from `logs/latest.log`; unusual launch setups or log-changing mods may hide the lines it looks for.

### If a status is missing, ask PrismRPC what it sees

`--diagnose` prints what PrismRPC found for one instance, and what would stop its status. It is read-only: it changes no setting and never touches Prism's config.

```
"%LOCALAPPDATA%\PrismRPC\app\PrismRPC.exe" --diagnose "%APPDATA%\PrismLauncher\instances\Cube Warper"
```

If nothing prints, the report opens as a text file instead (`%LOCALAPPDATA%\PrismRPC\diagnose.txt`). It leaves out the server address unless that setting is on.

It lists the settings, Prism's Pre-launch/Post-exit commands, the instance's version, loader and mod count, and the status it reads out of `logs/latest.log`, then ends with the things to check: PrismRPC switched off, the instance unticked, a Rich Presence mod installed, a missing launch command, `pypresence` not installed. Add `--json` for a machine-readable report, or `--log FILE` to read a log from somewhere else. `--version` prints the version on its own.

## Platform support

Windows, and macOS (new, not yet confirmed on a real Mac). The Python source also contains Linux paths for Prism's config but this has not been tested.

Only **Prism Launcher** is supported. It relies on Prism's pre-launch and post-exit commands, which other launchers (such as the CurseForge app) don't offer.

## About this project

I started PrismRPC as a small script of my own, because I wanted a Discord status for my modpacks without installing a Rich Presence mod in every one. The first version was my own code. Much of the later work, including restructuring it, the installer, the tray icon and the settings window, was done with help from AI. I run and test it on my own setup, and I'll do my best to maintain it. All the source is here, so you can read exactly what it does.

## Reporting problems and contributing

Found a bug or have an idea? Please [open an issue](../../issues). Say which Prism and Windows version you use, and what happened. Pull requests are welcome too.

## License

[MIT](LICENSE)

## Disclaimer

PrismRPC is an unofficial fan project. It is not affiliated with or endorsed by Mojang, Microsoft, Prism Launcher, Modrinth, CurseForge or Discord. Minecraft is a trademark of Mojang AB. The anvil icon is based on a Minecraft texture.
