# NewtonLodge

Version 1.0.0. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

Six small games for the MessagePad 2000/2100 (Newton OS 2.1), all played on the nine windows of an inn at night. Made for the upright screen; it fits sideways too.

![Bedtime, Three Windows and Where's the Cat?, from the test simulator](screenshots.png)

## The games

| Game | What you do |
|---|---|
| Bedtime | Tapping a window switches it and its neighbors. Make them all dark |
| Lamplighter | Repeat the order the windows lit up in. It gets one longer each time |
| Three Windows | Three cats in a row beats the innkeeper's curtains |
| Where's the Cat? | Work out which three rooms the cat went through, in order, in eight guesses |
| Night Watch | Tap each window that lights up before it goes dark |
| Music Box | Play a tune of up to 60 notes and hear it again. It is kept |

**Games** chooses one, **New** begins again. **Hear** and **Play** appear where there is something to hear. The **i** button has Help, About and Prefs (sound). Records are saved; a game in progress is not.

## Installing

Install `NewtonLodge.pkg` (about 62 KB) like any other package.

## Files

`NewtonLodge.pkg` is the package. `NewtonLodge.ns` and `NewtonLodge.f` (Mac line ends, for NTK) are joined from `src/` by `python3 pkg/join.py`: change things in `src/`. `tools/` makes the sounds and the icon, `tests/` has a simulated Newton.

## Building with NTK 1.6.4

1. **File > New Project**, then **Project > Settings**: Application Name `NewtonLodge`, Application Symbol `NewtonLodge:fstltna`, Platform `Newton 2.1`.
2. Add `NewtonLodge.f` to the project.
3. **File > New Layout**, draw one plain **clView**, save it as `NewtonLodge.lyt`, add it and mark it as the main layout. Keep `NewtonLodge.f` above it.
4. Give the clView an **afterScript** slot:

   ```
   foreach slot, val in kLgBase do thisView.(slot) := val;
   ```

5. For the icon, copy `icon/NewtonLodge Icons` with its `.rsrc` and `.finf` entries into the BasiliskII shared folder and add it to the project.
6. **Project > Build Package**.

## Building without NTK

Build [tntk](https://github.com/ekoeppen/tntk) with `pkg/newt0-fixes.patch` applied, as in NewtonGo's README, then:

    python3 pkg/build.py ../tntk/build/tntk ../tntk/examples/native

## What's been tested

`python3 tests/test_game.py` plays all six games in a simulated Newton; with `-p` it plays the compiled package.

In Einstein, it has been run and looks right.

**Not tested yet:** a real Newton (including its speed and sound), and building in NTK.

## License

GPL v3, see `LICENSE`. (C) 2026 Marisa Giancarla
