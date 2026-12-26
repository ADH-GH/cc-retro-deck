# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Both plugins share one
version number.

## [0.12.18] — 2026-12-26

### Changed
- All editions: in the sky of tools above the crabs the star "FLEXbyte" is now called
  "FLEXbyond", as the brand is spelled today.

### Fixed
- Windows: the version constant in `head.py` lagged behind the plugin version.

Update: `claude plugin marketplace update cc-retro-deck`, then `claude plugin update
cc-retro-deck-<mac|linux|windows>@cc-retro-deck` and restart Claude Code.

## [0.12.17] — 2026-12-26

Includes 0.12.16, which was not released on its own. Linux and Windows carry the same number
without changes of their own.

### Changed
- macOS: the tab shows only the colored dot and the name of the session. 🔴 while the session
  waits for your decision, 🟢 in every other state (working or idle), from the first title on.
  A change of state redraws the title at once.
- macOS: the profiles "C64" and "C64 Rahmen" no longer put the folder or the tty in front of
  the name in the tab (`~/folder — name`). The dot now sits in the tab's own title, because
  that is what Terminal draws the tab from once the folder is gone.

Terminal does not replace an existing profile on import. To get the new one into a running
Terminal: import the two `.terminal` files from `mac/terminal/` (Terminal adds "C64 1" and
"C64 Rahmen 1"), delete the old "C64" and "C64 Rahmen", rename the new ones, and set the
profile on open tabs.

Update: `claude plugin marketplace update cc-retro-deck`, then `claude plugin update
cc-retro-deck-<mac|linux|windows>@cc-retro-deck` and restart Claude Code.

## [0.12.15] — 2026-12-26

Includes 0.12.14, which was not released on its own. Linux and Windows carry the same number
without changes of their own.

### Added
- macOS: the tab title shows the state of the session. In the frame a 🟢 leads the title while
  the session works, a 🔴 while it waits for your decision. Terminal.app cannot color single
  tabs, hence the sign.

### Changed
- macOS: the name of a session stays current. Every 10 minutes (only when the transcript grew)
  the session has its latest messages named anew; the deck shows that name for every session
  that runs the mod.
- macOS: the Terminal tab carries that name instead of `tmux … attach -t c64`. The profiles
  "C64" and "C64 Rahmen" no longer put the process, its arguments and the window size into
  the title.

### Fixed
- macOS: tabs in the background showed the tmux command instead of the name. A profile "C64"
  from an older setup still adds process, arguments and size to the title, and Terminal cuts
  the long title of a background tab down to the command. Importing the profiles does not
  overwrite an existing one (Terminal adds "C64 2"). Remedy: in Terminal, Settings, Profiles,
  "C64", Tab and Window, untick active process name, arguments and dimensions; or delete the
  old profile and run `/deck setup` again.

Update: `claude plugin marketplace update cc-retro-deck`, then `claude plugin update
cc-retro-deck-<mac|linux|windows>@cc-retro-deck` and restart Claude Code.

## [0.12.6] — 2026-11-13

### Added
- All editions: guest disk `LOAD "ARNO",8,1` for Arno at Deutsche Telekom, in magenta. A city
  at night with a lattice radio tower, magenta loader stripes in the border, a satellite sprite
  crossing the sky and a demo scroller in a 5×7 pixel font ("HELLO ARNO * FROM 8 BIT TO AI *
  VISIONARY OF THE MAGENTA NET"). At READY. a four-layer AI network appears and the border
  turns magenta; at RUN the network lights up layer by layer and feeds the tower, which beams
  to the satellite and sends radio arcs, the windows turn magenta and the T with its squares
  lights up in the sky. Ends with "WELCOME, ARNO!  ERLEBEN, WAS VERBINDET."

Update: `claude plugin marketplace update cc-retro-deck`, then `claude plugin update
cc-retro-deck-<mac|linux|windows>@cc-retro-deck` and restart Claude Code.

## [0.12.5] — 2026-11-12

Includes 0.12.3 and 0.12.4, which were not released on their own.

### Added
- All editions: two guest disks. `LOAD "ERIC",8,1` and `LOAD "BERTRAND",8,1` show New York
  instead of the Enterprise: Manhattan at night in VIC-II colors (Empire State, Chrysler,
  One World Trade, the Statue of Liberty, reflections in the water), loading into 24-bit
  color. At READY. a four-node workflow appears above the skyline and greets you by name; at
  RUN it runs node by node, then the top of the Empire State lights up in n8n pink and the
  windows come on from left to right. Made for Eric, n8n Ambassador NYC, and Bertrand. Text and
  color only, no n8n logo.
- `cc-retro-deck-mac`: `/deck update`. Plain `/deck update` lists the Terminal tabs whose
  Claude Code is older than the installed one and changes nothing; `/deck update go` runs
  `claude update`, then restarts each of those tabs in the same tab with `--resume` (inside
  the `LOAD` frame again with the frame), waits for busy sessions, and restarts its own tab
  last, which then shows the result. `/deck update resume` continues an interrupted run. Text
  typed but not sent in a tab is lost. Log: `~/.claude/retro-deck/update.log`.

### Fixed
- An empty session list no longer overwrites the snapshot `/deck restore` falls back on.

Update: `claude plugin marketplace update cc-retro-deck`, then `claude plugin update
cc-retro-deck-<mac|linux|windows>@cc-retro-deck` and restart Claude Code; a set-up shell picks
up the new files on that start, `LOAD` uses them in the next new tab.

## [0.12.2] — 2026-11-07

### Changed
- `cc-retro-deck-mac`: inside the `LOAD` frame the crab header animates only in the Terminal tab
  in front. Tabs in the background show a still picture and check once a second, so many open
  frames no longer keep Terminal redrawing (one test machine: 28 frames, Terminal at 48 % CPU).
  `cc-retro-deck-linux` and `cc-retro-deck-windows` carry the same number without changes.

## [0.12.1] — 2026-11-05

### Added
- `cc-retro-deck-windows` (Windows 10/11, Windows Terminal with cmd or PowerShell): footer, task
  deck with jumps between Windows Terminal tabs, `/deck setup` and `/deck uninstall`, and
  `LOAD "*",8,1` with the boot screen and a frame of Windows Terminal panes around Claude Code
  (crab header and banner on top, light blue edges). Windows Terminal cannot size panes, so the
  frame scales with the window and is exact again at the size it was built in.

### Fixed
- After a minute without input the footer turned to a red `ASK idle_prompt`: Claude Code's
  notice that it waits for your next prompt is no question. It now stays DONE or IDLE.

## [0.12.0] — 2026-10-31

First public release.

### Added
- `cc-retro-deck-mac` (macOS, Terminal.app) and `cc-retro-deck-linux` (Linux, GNOME Terminal).
- Two ways to start: `claude` (standard, with C64 footer and task deck) or `LOAD "*",8,1`
  (Retro Deck: C64 profile, boot screen, tmux frame with crab header and banner).
- `/deck setup` and `/deck uninstall`: set up and remove everything outside the plugin
  (shell line, Terminal profiles, runtime data), each showing its changes before `apply`.
- Star Trek tribute: on `LOAD "*",8,1` the boot screen shows an Enterprise-D drawn in VIC-II
  colors, loading into 24-bit color and going to warp. Unofficial fan art (see NOTICE).
- Sessions started by `LOAD` use the theme `dark-ansi` for that session only; a plain `claude`
  keeps your own theme.
- The footer shows only the limit windows your plan reports (`5h`, `7d`, `$`).
