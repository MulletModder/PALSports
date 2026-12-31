<p align="center"><img src="docs/title.png" width="640" alt="PAL Sports title screen with seven PALs"></p>

# PAL Sports

A free sports game for the Nintendo 3DS, starring PALs that you make yourself. You start in a club house with a door to every sport.

- **Six sports:** tennis, baseball, bowling, golf, boxing and basketball
- **Seven club house games:** Texas hold'em, pool, darts, beer pong, ping pong, air hockey and chess
- Two players in every game, on the same Wi-Fi or over the internet with a room code, without showing anyone's IP address
- A PAL maker with faces, hair, hats, outfits, poses and a uniform for every sport
- Four levels, up to Ultra Hard
- Special PALs with their own way of talking, and three very rare bosses
- Hats, suits, equipment and grand entrances from vending machines, for tokens you win by playing. No real money
- 55 achievements, a music and video player, and optional replays

## Room browser

**[Find a room to join: mulletmodder.github.io/PALSports](https://mulletmodder.github.io/PALSports/)**

<a href="https://mulletmodder.github.io/PALSports/"><img src="docs/room_browser.png" width="640" alt="The room browser with three example rooms, their codes, games and hosts"></a>

It shows the codes of players who are waiting for somebody, live. To show your own room, choose Play with a friend, then Make a room, and press Y. Rooms stay private unless you do that. (The rooms in the picture are examples.)

## Install

You need a 3DS with custom firmware and Wi-Fi. In FBI, choose Remote Install, then Scan QR Code:

<img src="docs/install-qr.png" width="240" alt="QR code that installs PAL Sports">

Or download [PALSports.cia](https://github.com/MulletModder/PALSports/raw/install/PALSports.cia), copy it to the SD card and install it with FBI. Installing over an older version keeps your PALs and prizes. No sound? Dump the sound file once: hold L + D-Pad Down, press Select, then Miscellaneous options, Dump DSP firmware.

**With Universal-Updater:** open Settings, then Select UniStore, press the + and scan this code. It adds a store with PAL Sports, Counter Force, Left2Extract, Mii-dia Center and the Hotstick remote, and shows when one of them has an update.

<img src="docs/universal-updater-qr.png" width="240" alt="QR code that adds the MulletModder store to Universal-Updater">

[How to play](HOW_TO_PLAY.txt)

## Screenshots

| Tennis | Baseball | Bowling | Golf |
|:-:|:-:|:-:|:-:|
| ![Tennis](docs/tennis.png) | ![Baseball](docs/baseball.png) | ![Bowling](docs/bowling.png) | ![Golf](docs/golf.png) |
| **Boxing** | **Basketball** | **Ping pong** | **Pool** |
| ![Boxing](docs/boxing.png) | ![Basketball](docs/basketball.png) | ![Ping pong](docs/ping_pong.png) | ![Pool](docs/pool.png) |

**New in v0.6: beer pong rebuilt, Mr X's secret shop behind the bar, and any PAL in every seat at the poker table**

| Beer pong | Mr X | Poker |
|:-:|:-:|:-:|
| ![Beer pong](docs/beer_pong.png) | ![Mr X behind the bar](docs/mr_x_bar.png) | ![Two PALs talking at the poker table](docs/poker.png) |

**The club house**

<img src="docs/club_house.png" width="640" alt="Walking around in the club house">

**Special PALs**

<img src="docs/special_pals.png" width="640" alt="Philtrumites, vikings, cowboys, soldiers and more">

**New in v0.5.2: pick your rival by face, talk to Lord Lip and Dr. Keliver, and a break between boxing rounds**

<img src="docs/rivals_and_talks.png" width="640" alt="The page of rivals, two talks in the club house, and the break between boxing rounds">

**The nerds, Mr X, the coat and the suits**

<img src="docs/nerds_and_mr_x.png" width="640" alt="PALs in white shirts with striped ties, and PALs in suits">

**The Conqueror and the hero visor**

<img src="docs/conqueror.png" width="640" alt="The boxing boss, his achievement and the visor">

**What your PAL says**

<img src="docs/what_my_pal_says.png" width="640" alt="Picking and writing lines for a PAL">

The pictures come from the PC test version, which draws the same screens as the 3DS. The game is tested in an emulator before each version. A real console can still behave differently.

## Source

Free software under the AGPL v3 or later. Credits are in [NOTICES.txt](romfs/legal/NOTICES.txt).

- `src/` the game, `ctr/` the 3DS side, `host/` a PC side for tests and pictures, `host/web/` the online PAL maker, `tools/` make every picture, model and sound, `cia/` the installer.
- Assets: `mkdir -p build/raw romfs`, then `python3 tools/tex_env.py romfs tools/Rubik.ttf`, `tools/tex_pal.py romfs tools/Rubik.ttf`, `tools/golf.py`, `tools/scenes.py build/raw` (works out the light too; needs `pip install embreex`), `tools/models.py build/raw src/modelids.h`, `tools/pack.py build/raw romfs` (shares equal corners and puts a box around every part of a place), `tools/snd.py romfs src/sndids.h`, `cp tools/dialogue.txt romfs/`. The signs of the achievements: `build/host icons && python3 tools/ach.py romfs`.
- 3DS: `docker run --rm -v $PWD:/g -v FFMPEG:/ff devkitpro/devkitarm bash /g/ctr/build.sh`, where FFMPEG holds FFmpeg 7.1 built for the 3DS (include, lib). Then `B=bannertool M=makerom sh cia/make_cia.sh`.
- PC: `sh host/build.sh`; `host/net/local.sh` plays a match between two copies.

## The 3D HOME Menu banner

`FRESH=1 build/host banner && python3 tools/banner/make.py build cia/banner.cgfx` builds it from the PALs in the game. `python3 tools/banner/check.py cia/banner.cgfx out.png` checks it and draws a preview.
