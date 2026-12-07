# Fork changelog

Changes in this fork on top of [Open-STEM/XRPCode](https://github.com/Open-STEM/XRPCode). The original XRPCode history is in `CHANGELOG.txt`.

## 0.1.0 · 2026-12-03

First version. **Experimental:** developed and tested in simulation; a first run on a real XRP moved the robot, but nothing has been measured or calibrated yet.

### Added
- `diagnostico_giros.py` (per-turn overshoot, settling, hold effort, encoder vs gyro heading), `diagnostico_ciclo.py` (every control step during turns, comparing control settings) and `diagnostico_rectas.py` (back-and-forth straights: distance, heading and estimated sideways drift of each one).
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

- `Motor(counts_per_rev=..., reverse_encoder=...)` to use motors with a different encoder (for example Yahboom TT motors, 2340 counts per turn), `probar_encoder.py` to measure it, and a hardware page section comparing the XRP motor with the Yahboom TT motor.

- Block `motor … encoder … counts/turn` for `set up` and `Motor.set_encoder()`, to use motors with another encoder from block programs.

- Motor effort is limited at the start of each run when the battery is above 6 V (`MOTOR_VOLTAGE`, off with `None`), so 2x18650 packs (8.4 V) behave like 6 V. Hardware page section about batteries.

- The integral term of the motor control can add at most `INTEGRAL_MAX` (0.2) of effort, so a robot held for a long time does not take off at full power when released or lifted.

- The control loop measures the time between steps in microseconds (it used milliseconds, a 10 % error on a 10 ms step) and can record its steps (`pybricks_xrp.LOG_CONTROL`); example `diagnostico_control.py` prints a summary of speed, effort and loop timing.

- Optional `INTEGRATE_MOVING` (integral term active while moving) and `PWM_FREQ` / `set_pwm_frequency()` (XRPLib drives the motors at 50 Hz); example `probar_ganancias.py` compares control settings on the robot and prints one line each.

- The control loop now reads all the encoders first, at the same instant each step, so the speed estimate (used by the derivative term) no longer depends on how long the rest of the loop took. The diagnostic programs measure speed over ~100 ms windows and only in the cruise part of a move.

### Changed
- `index.html`: loads the two new files in `js/`.
- `js/editor_wrapper.js`: uses the Pybricks renderer and theme; custom zoom buttons and Python panel; no trash can (its image did not load).
- The Pybricks block palette replaces the original XRP palette.
- READMEs and `docs/pages/instalar.md`: step-by-step instructions to use the fork with a real XRP (firmware, connection, library upload, running, troubleshooting).

### Fixed
- Straights drifted sideways ~1 mm each (forward to the right, backward to the left): the per-wheel gyro offset alone left a small heading error. During a drive base move a heading PI (`HEADING_KP` 0.03, `HEADING_KI` 0.3, at most `HEADING_I_MAX` 0.1 of effort) adds opposite effort to each wheel. Measured with `diagnostico_rectas.py`: 20 straights of 250 mm ended at -0.14° and +8.6 mm sideways by the robot's estimate.
- Memory cleanup (garbage collection, ~100-170 ms on the XRP) could happen in the middle of a move. `wait()` of `GC_IN_WAIT_MS` (150) ms or more, while nothing moves, now runs it first, and the time it takes counts as part of the wait. `GC_IN_WAIT_MS = 0` turns it off.
- Gyro read through the LSM6DSO FIFO (`GYRO_FIFO`): the sensor stores every 208 Hz sample itself, and the library empties it `GYRO_READ_HZ` (104) times per second, so a stall of the program (memory cleanup takes ~100-160 ms on the XRP) no longer loses rotation. Before, a 161 ms stall in the middle of a turn left the heading ~9° off; with the FIFO a 175 ms stall left it at -0.6°. It also uses less CPU: XRPLib reads the sensor 208 times per second at ~0.9 ms each (~20 % of the processor). Note: an `import` inside the timer callback takes ~6 ms on the XRP and starved the robot in a first version.
- Turns stopped 1-2° past the target: near the end the control gives less effort than the TT motors need to move (5-8 %, measured). After a drive base move, a short end adjustment (`SETTLE_EFFORT`, `SETTLE_RAMP`, `SETTLE_TOL`, `SETTLE_TIME`) pushes a wheel that stopped out of place with at least that effort, for up to 0.4 s. Measured with a protractor: 90° on one turn and ~1° off after a full turn. The gyro correction now subtracts the gyro delay (`GYRO_LAG`, 7 ms). The robot still goes ~1.5° past and comes back at the end of each turn with `turn_acceleration` 750; 400 avoids it but looked slower and was not better to the eye.
- Gyro heading lost rotation when the program stalled for a moment: XRPLib adds `rate / frequency` on each timer tick, so ticks that come late are lost together with the turn the robot made meanwhile. On the robot, the first turn of a session lost ~27° this way and the robot turned ~117°. The library now integrates the gyro with the real time between ticks, averaging the rate before and after a gap (`imu.pb_lost_ms` adds up the late time, `imu.pb_late_log` lists the long gaps). Measured afterwards: a 137 ms stall in one turn, and enc-gyro had no jump. `diagnostico_giros.py` prints each turn as soon as it ends, shows the `gyro_tarde` column reports a turn that takes longer than 4 s and, under each turn, lists the stalls (when, how long, and how far into the turn).
- Motor control on a real XRP (measured over Bluetooth with `diagnostico_ciclo.py`): the control loop now runs at a fixed rate (it waited a full `LOOP_MS` after an 8-10 ms calculation, so each step took ~19 ms), the default `kd` is 0.0016 (was 0.0008), and a control step later than `LATE_S` (50 ms) is limited to `LOOP_MS` for the control and listed in `LATE_LOG`. The trajectories keep the real time: pausing them made the robot, which kept moving during the stall, turn back to the reference (measured: a turn went back and then forward, and the square was skewed). The mid-turn speed drop went from 33-40 % to 17-21 %.
- `hub.battery.voltage()` returned an error with XRPLib versions without `Board.get_battery_voltage()`; it now returns 0. Because of the same missing function, the battery voltage compensation (`MOTOR_VOLTAGE`) was never active on the tested robot.
- Drive base `hold`: a stopped drive base no longer corrects errors smaller than `HOLD_TOLERANCE` (5 wheel degrees). With high-friction TT motors, correcting the ~2° overshoot after a turn made the motors hum and then jerk backwards just before the next move. In simulation the backward correction after each turn went from ~1.5° to ~0.5°.
- Auto-connect over USB: the editor now connects by itself to an XRP the site was already allowed to use, when the cable is plugged in or when the page opens with the robot plugged in (it waits for the board to boot and retries). Only the tab in front connects, so two open editor tabs do not fight for the port. Also fixed the original port loop, which only checked the first allowed port (`ports++` instead of `ip++`).
- `js/pybricks_blocks.js`: blocks that are not devices (for example `wait for button press`) can no longer stay inside `set up`; they are moved out, and ignored when generating code, because an `await` at module level is a `SyntaxError`.
- `js/main.js`: the XRPLib update downloaded its files from `/index.html/lib/...` (404) when the editor was opened as `/index.html`, so the "Update in Progress" dialog never finished. The base URL now keeps only the page's folder.
- `js/repl.js`: text files are now uploaded to the robot as UTF-8. The original wrote one byte per character, so the block data appended to a program (it contains `°` and `²` from the block units) made MicroPython raise `UnicodeError` when running it.

### Known / pending
- No servo support in `pybricks_xrp`.
- Control values (maximum speed, gains, gyro direction) not calibrated on a real robot.
- The `if/else` block is shorter than the Pybricks one.
- No blocks for `move_by` or the battery (Python only).
