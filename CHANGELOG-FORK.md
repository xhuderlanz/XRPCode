# Fork changelog

Changes in this fork on top of [Open-STEM/XRPCode](https://github.com/Open-STEM/XRPCode). The original XRPCode history is in `CHANGELOG.txt`.

## 0.1.0 · 2026-12-03

First version. **Experimental: tested in simulation only.**

### Added
- `js/pybricks_look.js`: renderer and theme with the measurements and colours of the Pybricks blocks, original icons, custom zoom buttons and a Python panel (`</>`).
- `js/pybricks_blocks.js`: blocks for `set up`, `program`, drive base, motors, sensors, hub, waits, `multitask`, custom tasks, and the palette; Python generator (`set up` → tasks → `main()` → `run_task(main())`).
- `pybricks_xrp/pybricks_xrp.py`: MicroPython library (`Motor`, `DriveBase`, `multitask`, `run_task`, `StopWatch`, `XRPHub`…).
- `pybricks_xrp/examples/`: 9 examples.
- `pybricks_xrp/simulacion/`: simulated XRP and tests (library, block program, documentation examples).
- `docs/`: documentation site, 17 pages in Spanish, with blocks drawn live and search.

- Block `wait for button press` and `hub.buttons.wait_for_press()` to start a program with the XRP button; the stop button now reacts to a new press only, and not while a program waits for it. Example `iniciar_con_boton.py`.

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
