# Fork changelog

Changes in this fork on top of [Open-STEM/XRPCode](https://github.com/Open-STEM/XRPCode). The original XRPCode history is in `CHANGELOG.txt`.

## 0.1.0 · 2026-12-03

First version. **Experimental:** developed and tested in simulation; a first run on a real XRP moved the robot, but nothing has been measured or calibrated yet.

### Added
- `js/pybricks_look.js`: renderer and theme with the measurements and colours of the Pybricks blocks, original icons, custom zoom buttons and a Python panel (`</>`).
- `js/pybricks_blocks.js`: blocks for `set up`, `program`, drive base, motors, sensors, hub, waits, `multitask`, custom tasks, and the palette; Python generator (`set up` → tasks → `main()` → `run_with_button(main)`, or `run_task(main())` with the `run program` block set to *once*).
- `pybricks_xrp/pybricks_xrp.py`: MicroPython library (`Motor`, `DriveBase`, `multitask`, `run_task`, `StopWatch`, `XRPHub`…).
- `pybricks_xrp/examples/`: 13 examples.
- `pybricks_xrp/simulacion/`: simulated XRP and tests (library, block program, documentation examples).
- `docs/`: documentation site, 17 pages in Spanish, with blocks drawn live and search.
- Block `wait for button press` and `hub.buttons.wait_for_press()` to start a program with the XRP button; the stop button now reacts to a new press only, and not while a program waits for it. Example `iniciar_con_boton.py`.
- `run_with_button(main)`: programs made with blocks now use the XRP user button by default: press to start, press again to stop, press again to run the program again (distance, angle and heading restart at 0; errors are printed and the robot waits for the button). `run program` block in `set up` to choose the old one-shot mode (`run_task`).
- `run_with_button` prints its state in the Shell (waiting, started, stopped, finished); `verbose=False` turns it off.
- The motor control loop no longer dies silently if a control step raises: the first errors are printed (`[control] error…`) and the loop keeps running. `run_with_button` numbers the runs and also catches errors while resetting for a new run.
- The gyro is no longer created or calibrated (about 1 s) just by starting a program or resetting the drive base: only when the program uses it (`use_gyro(True)`, `hub.imu.*`). This removed a 1-2 s delay after pressing the button.
- `GYRO_SCALE` constant to correct the gyro scale error; examples `prueba_giros.py` and `prueba_recta.py`; calibration guide section for a square that does not close.

### Changed
- `index.html`: loads the two new files in `js/`.
- `js/editor_wrapper.js`: uses the Pybricks renderer and theme; custom zoom buttons and Python panel; no trash can (its image did not load).
- The Pybricks block palette replaces the original XRP palette.
- READMEs and `docs/pages/instalar.md`: step-by-step instructions to use the fork with a real XRP (firmware, connection, library upload, running, troubleshooting).

### Fixed
- `js/pybricks_blocks.js`: blocks that are not devices (for example `wait for button press`) can no longer stay inside `set up`; they are moved out, and ignored when generating code, because an `await` at module level is a `SyntaxError`.
- `js/main.js`: the XRPLib update downloaded its files from `/index.html/lib/...` (404) when the editor was opened as `/index.html`, so the "Update in Progress" dialog never finished. The base URL now keeps only the page's folder.
- `js/repl.js`: text files are now uploaded to the robot as UTF-8. The original wrote one byte per character, so the block data appended to a program (it contains `°` and `²` from the block units) made MicroPython raise `UnicodeError` when running it.

### Known / pending
- No servo support in `pybricks_xrp`.
- Control values (maximum speed, gains, gyro direction) not calibrated on a real robot.
- The `if/else` block is shorter than the Pybricks one.
- No blocks for `move_by` or the battery (Python only).
