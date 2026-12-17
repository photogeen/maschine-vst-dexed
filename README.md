# DEXED for Maschine+

A standalone Maschine+ port of [sd88me’s Dexed for MPC](https://github.com/sd88me/mpc-vst-dx7). Play six-operator FM with 32 algorithms and 16 voices. Browse all 33 included cartridges on the hardware and import your own DX7 SysEx banks. No firmware dump is required.

[Download DEXED-0.1.1-MaschinePlus.zip](https://github.com/photogeen/maschine-vst-dexed/releases/download/v0.1.1/DEXED-0.1.1-MaschinePlus.zip) · [CreativeCave instruments](https://photogeen.github.io/creativecave-plugins/)

![PLAY controls and algorithm display](screens/preview-1.png)

## Start playing

1. Save your project and back up your SD card. Extract the **MaschinePlus.zip** release on your computer. Merge **Native Instruments** into the root of the SD card, preserving existing folders.
2. On standalone Maschine+ with NativeOS 2.4 and Maschine 3.7.3, enable **Settings → System → Advanced → Custom VSTs** and select **RESCAN**.
3. Select the first plug-in slot on an empty Sound. Press **SHIFT + BROWSER**, choose **VST3 Instruments**, then **CreativeCave → DEXED**. Use Keyboard mode to play.
4. For the interactive PANEL, export **Custom Resources** once. Open **Setup.html** from this release offline, select the exported **Built-in/3.7.3** folder and generate your private ZIP. MINI-JV owners should include their existing catalog.tsv. Merge the generated folder into your card and reload Custom Resources. Update older CreativeCave panels once using this setup. Save and restart if the old overlay is still in memory.

![Browser preview](screens/overview.png)

## Explore the instrument

Touch encoder **1** or **2** on PLAY to show bank and preset lists. Turn to step through the highlighted rows. Hold Shift for finer control. Encoder 3 sets master level. Toggle RANDOM from Off to Roll to select another existing program. Encoder 5 changes the routing diagram. Start with a low output level because patch volumes vary.

| BANK | PRESET |
| --- | --- |
| ![Cartridges](screens/bank-list.png) | ![Cartridge programs](screens/preset-list.png) |

| Screen button | Pages | What to edit |
| --- | --- | --- |
| 1 | Back | Return to plug-in view |
| 2 | PLAY, LFO, PITCH EG, SWITCHES | Program, algorithm, feedback, key sync, transpose, modulation, pitch envelope, six operator switches, sustain and bend |
| 3–8 | OP 1 through OP 6 | Press once for output, fixed or ratio frequency, coarse and fine tuning, detune, rate scaling, amplitude sensitivity and velocity. Press again for four envelope rates and levels. |

The arrow keys also step through all 16 pages. The VST3 exposes 128 controls. Per-key breakpoint, depths and curves are read from the cartridge. These are not separate controls. The MPC touchscreen editor, favorites, cart writer and voice generator are outside this version. Screens are rendered from the panel artwork.

## Cartridges

Copy .syx files directly to `Native Instruments/VST/DEXED.vst3/Contents/Resources/carts/`. On macOS use Show Package Contents. The reader accepts checksummed 4,104-byte DX7 bulk dumps with 32 programs and concatenated banks. Single-voice dumps and subfolders are skipped. The limit is 8,192 banks. Files sort by filename, then by bank inside each file. Numbered slots distinguish duplicate names. Save and restart after changing files. Preserve the same files and ordering for older projects because automation references positions.

PANEL reads a temporary local list of the VST’s actual bank and voice names. When that index is unavailable, the selected value comes from the plug-in and unvisited rows may show numbers.

## Build and testing

Run `sh build.sh` with Python 3, Rust 1.100.1, the x86_64-unknown-linux-gnu target and Zig 0.14.1 on PATH. The vendored Rust crates support an offline build. The shipped .so targets Linux x86-64. The MSFA core runs at 44.1 kHz, with buffered linear conversion for 48, 88.2 and 96 kHz. The mono signal feeds both output channels.

Run `sh test-mac.sh` on macOS with Clang and Rust to exercise the same processor through an offline VST3 host. The test visits all 1,056 programs at 48 kHz, checks state, master level and audio, and runs an additional program at each other rate. Version 0.1.1 fixes a crash when unloading the Linux plug-in after scanning. It passed three NI scans and the all-program offline audio test on Maschine+. The Lua controls were tested by simulation. This is a preview release. Verify on your device before using it live.

## Credits and licensing

Thank you to [sd88me](https://github.com/sd88me/mpc-vst-dx7/tree/131de3da9f6bc22e6b7cae0d0c202f59afc97a93) for the MPC port, algorithm diagrams and bundled cartridges, [Charles Vestal](https://github.com/charlesvestal/schwung-dx7) for the Move adaptation, [asb2m10 and Dexed contributors](https://github.com/asb2m10/dexed), [Google MSFA](https://github.com/google/music-synthesizer-for-android) and [SynprezFM](https://www.synprez.com/SynprezFM) for the cartridge collection.

[GPL-3.0](LICENSE). See [DSP provenance](upstream/VENDORED.md), individual Apache-2.0 notices, [vst3-rs](VST3-RS-LICENSE), [Jost OFL](artwork/OFL.txt) and the [shared PANEL installer](https://github.com/photogeen/creativecave-plugins). The browser instrument illustration was AI-generated. Independent community project.
