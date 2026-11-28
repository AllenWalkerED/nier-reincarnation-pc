# NieR Re[in]carnation PC port 1.4

Big one: **Linux is here.** Plus a pile of fixes from your reports.

## Downloads

* **Windows:** `NieR-Reincarnation-PC-v1.4.zip`
* **Linux / Steam Deck:** `NieR-Reincarnation-PC-Linux-v1.4.tar.gz`

## Linux

A native Linux launcher and server, with the game's runtime running through Proton, umu or Wine. The
launcher finds them by itself and keeps its own Wine prefix in the game folder. The setup's Python
packages ship in the archive, so all you need is Python 3 and 7-Zip from your distro. Unpack it, run
`./nier-launcher`, same setup as on Windows.

The Linux launcher is [AnnoyedDev](https://github.com/AnnoyedDev)'s work
([nier-reincarnation-linux](https://github.com/AnnoyedDev/nier-reincarnation-linux)), now part of the
port. Huge thanks, and thanks to nierjero for all the Proton testing (#7, #9).

## Fixed

* **Picture shrinking back into the corner after a second** (#2, #12). The game set its own 720p again
  right after the title showed up. Now, with Render resolution on, it stays at your real screen size.
  Also the fix for the blurry look: Render resolution 100%.
* **Voice and text language (and the quality preset) not sticking** (#7). The game encrypts its settings
  with a key that's different on every install, so what the launcher wrote only worked on one PC and
  the game kept putting English back. The launcher now learns your install's own codes the first time
  you play, and from the next start your choice sticks.
* **Stuck at 60% with "0 compilers at once (free memory)"** (#14). On PCs with less free memory the
  background translation never started at all. It always runs at least one compiler now.
* **The game re-downloading its master data every session** and piling up a 7.7 MB copy each time.
  Only downloads when the data actually changes now. Old copies can go: the `mst-...` files in
  `runtime-data\android\sdcard\Android\data\com.square_enix.android_googleplay.nierspww\cache`
  (keep the newest).
* Three system functions the game calls that were just returning zero (`difftime`, `fscanf`,
  `sched_getaffinity`) actually work now.

## Changed

* **Events tab:** everything can be closed now, the permanent summons too, but one banner always stays
  open. Default is just the first chapter summons. There's a "Back to the default" button. Already
  chose your banners? Nothing changes until you touch the Events tab again.

## Still on it

* The loading screen stopping at 60% after New Game on some newer AMD CPUs (#4).
* Ultrawide screens crop the picture (#16), event rotation (#13), and the Mac version.

## Updating

Close the game and the launcher, unpack the 1.4 archive for your system over your game folder and say
yes to replacing files. Saves and settings stay, and the first start backs up your save by itself since
the server version changed. New here? Same file, unpack it anywhere and check the README.

## Heads up

* The Windows exes aren't signed, so SmartScreen or your antivirus might complain.
* Found a bug? Settings › System › **Export logs**, then attach the zip to an issue, and say if you're on
  Windows or Linux.
