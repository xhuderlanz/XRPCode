// Parte del fork de XRPCode con bloques estilo Pybricks. Licencia: GNU GPL 3 (ver LICENSE).
// Archivo nuevo, 2026-12-03.
// Bloques estilo Pybricks para el XRP.
// Los textos y la forma de cada bloque siguen la documentacion de Pybricks;
// el codigo que generan usa la libreria pybricks_xrp.py (copiarla al XRP en /lib).
//
// Se carga despues de pybricks_look.js, xrp_blocks*.js y xrp_blockly_toolbox.js.

(function () {
    const PY = Blockly.Python;
    const GEN = PY.forBlock || PY;          // Blockly 10: forBlock
    const ORDER_ATOMIC = PY.ORDER_ATOMIC;
    const ORDER_NONE = PY.ORDER_NONE;
    const ORDER_MEMBER = PY.ORDER_MEMBER !== undefined ? PY.ORDER_MEMBER : ORDER_ATOMIC;

    // -----------------------------------------------------------------------
    // Utilidades
    // -----------------------------------------------------------------------
    function pyName(text) {
        let s = String(text || "").trim().toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
        s = s.replace(/[^a-z0-9_]+/g, "_").replace(/^_+|_+$/g, "");
        if (!s) s = "item";
        if (/^[0-9]/.test(s)) s = "_" + s;
        const reserved = ["and", "as", "assert", "async", "await", "break", "class", "continue", "def", "del", "elif",
            "else", "except", "false", "finally", "for", "from", "global", "if", "import", "in", "is", "lambda",
            "none", "nonlocal", "not", "or", "pass", "raise", "return", "true", "try", "while", "with", "yield",
            "hub", "main", "wait", "motor", "port", "stop", "direction", "button", "color", "side", "multitask"];
        if (reserved.includes(s)) s = s + "_";
        return s;
    }

    function addHead(block, iconName, value) {
        const ic = pybIcon(iconName, value);
        block.appendDummyInput("HEAD")
            .appendField(new Blockly.FieldImage(ic.src, ic.w, ic.h, "*"))
            .appendField(new Blockly.FieldImage(PYB_SEPARATOR, 3, 30, "|"));
    }

    // Tipos de dispositivo: tipo de bloque de configuracion y nombre por defecto
    const DEVICE_KINDS = {
        motor: { setup: "pyb_setup_motor", label: "motor" },
        servo: { setup: "pyb_setup_servo", label: "servo" },
        drivebase: { setup: "pyb_setup_drivebase", label: "drive base" },
        distance: { setup: "pyb_setup_distance", label: "distance sensor" },
        light: { setup: "pyb_setup_light", label: "light sensor" },
        watch: { setup: "pyb_setup_watch", label: "watch" },
        hub: { setup: null, label: "xrp hub" },
    };

    function deviceNames(workspace, kind) {
        const k = DEVICE_KINDS[kind];
        if (!workspace || !k) return [];
        if (kind === "hub") return ["xrp hub"];
        const ws = workspace.isFlyout && workspace.targetWorkspace ? workspace.targetWorkspace : workspace;
        const names = [];
        for (const b of ws.getAllBlocks(false)) {
            if (b.type === k.setup) {
                const n = b.getFieldValue("NAME");
                if (n && !names.includes(n)) names.push(n);
            }
        }
        return names;
    }

    class PybDeviceField extends Blockly.FieldDropdown {
        constructor(kind) {
            const field = {};
            super(function () {
                const block = this.getSourceBlock && this.getSourceBlock();
                const ws = block ? block.workspace : null;
                const names = deviceNames(ws, kind);
                const cur = this.getValue ? this.getValue() : null;
                if (cur && !names.includes(cur)) names.push(cur);
                if (!names.length) names.push(DEVICE_KINDS[kind].label);
                return names.map(n => [n, n]);
            });
            this.kind = kind;
        }
        doClassValidation_(v) {
            return v;
        }
        getOptions() {
            return super.getOptions(false);     // siempre al dia (nombres que cambian)
        }
    }

    // Selector de dispositivo (pastilla oscura con el nombre, como en Pybricks)
    for (const kind of Object.keys(DEVICE_KINDS)) {
        Blockly.Blocks["pyb_dev_" + kind] = {
            pybInheritStyle: true,
            init: function () {
                this.appendDummyInput().appendField(new PybDeviceField(kind), "DEV");
                this.setOutput(true, "pyb_" + kind);
                this.setStyle("pyb_action");
            },
        };
        GEN["pyb_dev_" + kind] = function (block) {
            if (kind === "hub") return ["hub", ORDER_ATOMIC];
            return [pyName(block.getFieldValue("DEV")), ORDER_ATOMIC];
        };
    }

    // Numero con unidad dentro de una pastilla ("250 mm")
    Blockly.Blocks["pyb_num"] = {
        pybInheritStyle: true,
        init: function () {
            this.appendDummyInput()
                .appendField(new Blockly.FieldNumber(0), "NUM")
                .appendField(new Blockly.FieldLabelSerializable(""), "UNIT");
            this.setOutput(true, "Number");
            this.setStyle("pyb_action");
        },
    };
    GEN["pyb_num"] = function (block) {
        const n = Number(block.getFieldValue("NUM"));
        return [String(n), n < 0 ? PY.ORDER_UNARY_SIGN : ORDER_ATOMIC];
    };

    // Opcion en pastilla (por ejemplo "then hold")
    function choiceShadow(type, options, style) {
        Blockly.Blocks[type] = {
            pybInheritStyle: true,
            init: function () {
                this.appendDummyInput().appendField(new Blockly.FieldDropdown(options), "CHOICE");
                this.setOutput(true, type);
                this.setStyle(style || "pyb_action");
            },
        };
        GEN[type] = function (block) {
            return [block.getFieldValue("CHOICE"), ORDER_ATOMIC];
        };
    }

    choiceShadow("pyb_then", [["hold", "Stop.HOLD"], ["brake", "Stop.BRAKE"], ["coast", "Stop.COAST"], ["continue", "Stop.NONE"]]);
    choiceShadow("pyb_stop_kind", [["hold", "hold"], ["brake", "brake"], ["coast", "stop"]]);
    choiceShadow("pyb_port", [["A", "Port.A"], ["B", "Port.B"], ["C", "Port.C"], ["D", "Port.D"]]);
    choiceShadow("pyb_servo_port", [["S1", "Port.S1"], ["S2", "Port.S2"], ["S3", "Port.S3"], ["S4", "Port.S4"]]);
    choiceShadow("pyb_direction", [["⟳ clockwise", "Direction.CLOCKWISE"], ["⟲ counterclockwise", "Direction.COUNTERCLOCKWISE"]]);
    choiceShadow("pyb_side", [["left", "Side.LEFT"], ["right", "Side.RIGHT"]], "pyb_sensor");
    choiceShadow("pyb_button", [["center", "Button.CENTER"]], "pyb_sensor");
    choiceShadow("pyb_stop_button", [["center", "Button.CENTER"], ["none", "None"]], "pyb_hub");
    choiceShadow("pyb_color", [["red", "Color.RED"], ["orange", "Color.ORANGE"], ["yellow", "Color.YELLOW"],
        ["green", "Color.GREEN"], ["cyan", "Color.CYAN"], ["blue", "Color.BLUE"], ["violet", "Color.VIOLET"],
        ["magenta", "Color.MAGENTA"], ["white", "Color.WHITE"], ["none", "Color.NONE"]]);

    function deviceInput(block, kind, name) {
        const input = block.appendValueInput(name || "DEV").setCheck("pyb_" + kind);
        input.connection.setShadowState({ type: "pyb_dev_" + kind });
        return input;
    }

    function numInput(block, name, value, unit, label) {
        const input = block.appendValueInput(name).setCheck("Number");
        if (label) input.appendField(label);
        input.connection.setShadowState({ type: "pyb_num", fields: { NUM: value, UNIT: unit } });
        return input;
    }

    function choiceInput(block, name, type, value, label) {
        const input = block.appendValueInput(name).setCheck(type);
        if (label) input.appendField(label);
        const st = { type: type };
        if (value !== undefined) st.fields = { CHOICE: value };
        input.connection.setShadowState(st);
        return input;
    }

    function v(block, name, fallback) {
        return PY.valueToCode(block, name, ORDER_NONE) || (fallback !== undefined ? fallback : "0");
    }

    function dev(block, name) {
        return PY.valueToCode(block, name || "DEV", ORDER_MEMBER) || "None";
    }

    function statement(block, kind) {
        block.setPreviousStatement(true, null);
        block.setNextStatement(true, null);
        block.setInputsInline(true);
        block.setStyle(kind);
    }

    function value(block, kind, check) {
        block.setOutput(true, check === undefined ? null : check);
        block.setInputsInline(true);
        block.setStyle(kind);
    }

    // Bloque cuyo contenido cambia con un menu (como "drive straight / turn / curve")
    function modalBlock(type, cfg) {
        Blockly.Blocks[type] = {
            init: function () {
                this.pybMode = cfg.defaultMode;
                const row = cfg.head(this);
                const self = this;
                row.appendField(new Blockly.FieldDropdown(cfg.modes, function (m) {
                    if (m !== self.pybMode) {
                        self.pybMode = m;
                        self.updateShape_();
                    }
                    return m;
                }), "MODE");
                this.updateShape_();
                cfg.finish(this);
            },
            saveExtraState: function () {
                return { mode: this.pybMode };
            },
            loadExtraState: function (state) {
                if (state && state.mode) {
                    this.pybMode = state.mode;
                    this.setFieldValue(state.mode, "MODE");
                    this.updateShape_();
                }
            },
            mutationToDom: function () {
                const m = Blockly.utils.xml.createElement("mutation");
                m.setAttribute("mode", this.pybMode);
                return m;
            },
            domToMutation: function (xml) {
                this.loadExtraState({ mode: xml.getAttribute("mode") });
            },
            updateShape_: function () {
                for (const name of (this.pybDynamic || [])) {
                    if (this.getInput(name)) this.removeInput(name);
                }
                const before = this.inputList.length;
                cfg.shape(this, this.pybMode);
                this.pybDynamic = this.inputList.slice(before).map(i => i.name).filter(n => n);
            },
        };
        GEN[type] = function (block) {
            return cfg.code(block, block.pybMode);
        };
    }

    // -----------------------------------------------------------------------
    // Programa y configuracion
    // -----------------------------------------------------------------------
    Blockly.Blocks["pyb_program"] = {
        init: function () {
            addHead(this, "program");
            this.getInput("HEAD").appendField("program");
            this.setNextStatement(true, null);
            this.setStyle("pyb_program");
            this.setTooltip("Aqui empieza el programa.");
        },
    };
    GEN["pyb_program"] = function () {
        return "";
    };

    Blockly.Blocks["pyb_setup"] = {
        init: function () {
            addHead(this, "setup");
            this.getInput("HEAD").appendField("set up");
            this.appendStatementInput("DEVICES").setCheck("pyb_setup");
            this.setStyle("pyb_program");
            this.setTooltip("Configura el robot: motores, base y sensores. Aqui solo van bloques de dispositivos; los movimientos van en program.");
            // Blockly deja conectar aqui cualquier bloque de instrucciones (su conexion no tiene tipo).
            // Los que no son dispositivos se sacan del bloque: en set up un "await" daria SyntaxError.
            this.setOnChange(function (e) {
                if (this.isInFlyout || this.workspace.isDragging()) return;
                let blk = this.getInputTargetBlock("DEVICES");
                while (blk) {
                    const next = blk.getNextBlock();
                    if (!/^pyb_setup_/.test(blk.type)) {
                        blk.unplug(false);
                        blk.moveBy(60, 40);
                        this.setWarningText("En set up solo van motores, base y sensores. Pon los movimientos debajo de program.");
                        setTimeout(() => { try { this.setWarningText(null); } catch (err) { /* bloque borrado */ } }, 4000);
                    }
                    blk = next;
                }
            });
        },
    };
    GEN["pyb_setup"] = function () {
        return "";
    };

    // Los bloques de dispositivo solo valen dentro de set up. Su conexion tiene tipo "pyb_setup", pero
    // Blockly deja conectarlos debajo de cualquier bloque sin tipo (por ejemplo debajo de program); ahi
    // el dispositivo se creaba dentro de main() y las tareas no lo veian (NameError). Se sacan con aviso.
    function keepInSetup(block) {
        block.setOnChange(function (e) {
            if (this.isInFlyout || !this.workspace || this.workspace.isDragging()) return;
            let p = this.getPreviousBlock();
            if (!p) return;                                   // suelto en el espacio de trabajo
            while (p && /^pyb_setup_/.test(p.type)) p = p.getPreviousBlock();
            if (!p || p.type === "pyb_setup") return;
            this.unplug(true);
            this.moveBy(60, 40);
            this.setWarningText("Este bloque va dentro de set up, junto a los motores y la base.");
            setTimeout(() => { try { this.setWarningText(null); } catch (err) { /* bloque borrado */ } }, 5000);
        });
    }

    function setupBlock(type, icon, defaultName, label, build, code) {
        Blockly.Blocks[type] = {
            init: function () {
                addHead(this, icon);
                this.getInput("HEAD").appendField(new Blockly.FieldTextInput(defaultName), "NAME");
                if (label) this.getInput("HEAD").appendField(label);
                build(this);
                this.setPreviousStatement(true, "pyb_setup");
                this.setNextStatement(true, "pyb_setup");
                this.setInputsInline(true);
                this.setStyle(icon === "motor" || icon === "drivebase" || icon === "servo" ? "pyb_action" : "pyb_sensor");
                keepInSetup(this);
            },
        };
        GEN[type] = function (block) {
            return pyName(block.getFieldValue("NAME")) + " = " + code(block) + "\n";
        };
    }

    setupBlock("pyb_setup_motor", "motor", "motor", null, function (b) {
        choiceInput(b, "PORT", "pyb_port", "Port.C", "on");
        choiceInput(b, "DIR", "pyb_direction", "Direction.CLOCKWISE", "with forward");
    }, function (b) {
        return "Motor(" + v(b, "PORT", "Port.A") + ", " + v(b, "DIR", "Direction.CLOCKWISE") + ")";
    });

    setupBlock("pyb_setup_servo", "servo", "servo", null, function (b) {
        choiceInput(b, "PORT", "pyb_servo_port", "Port.S1", "on");
    }, function (b) {
        return "Servo(" + v(b, "PORT", "Port.S1") + ")";
    });

    setupBlock("pyb_setup_drivebase", "drivebase", "drive base", null, function (b) {
        deviceInput(b, "motor", "LEFT").appendField("left");
        deviceInput(b, "motor", "RIGHT").appendField("right");
        numInput(b, "WHEEL", 60, "mm", "wheel");
        numInput(b, "AXLE", 155, "mm", "axle track");
    }, function (b) {
        return "DriveBase(" + dev(b, "LEFT") + ", " + dev(b, "RIGHT") + ", " + v(b, "WHEEL", "60") + ", " + v(b, "AXLE", "155") + ")";
    });

    setupBlock("pyb_setup_distance", "distance", "distance sensor", null, function () { }, function () {
        return "UltrasonicSensor()";
    });

    setupBlock("pyb_setup_light", "light", "light sensor", null, function (b) {
        choiceInput(b, "SIDE", "pyb_side", "Side.LEFT", "on");
        numInput(b, "BLACK", 0, "", "black");
        numInput(b, "WHITE", 100, "", "white");
        b.setTooltip("black y white: lo que lee ESE sensor sobre tu negro y sobre tu blanco (sale de examples/calibrar_sensor_linea.py). Asi 0 es tu linea y 100 tu suelo. Con 0 y 100 no se corrige nada.");
    }, function (b) {
        return "LightSensor(" + v(b, "SIDE", "Side.LEFT") + ", black=" + v(b, "BLACK", "0") + ", white=" + v(b, "WHITE", "100") + ")";
    });

    setupBlock("pyb_setup_watch", "watch", "watch", null, function () { }, function () {
        return "StopWatch()";
    });

    // Encoder de un motor que no es el del XRP (va en set up, DESPUES de crear el motor)
    Blockly.Blocks["pyb_setup_encoder"] = {
        init: function () {
            addHead(this, "motor");
            deviceInput(this, "motor");
            this.appendDummyInput().appendField("encoder");
            numInput(this, "CPR", 585, "counts/turn");
            this.appendDummyInput().appendField(new Blockly.FieldDropdown(
                [["counts up", "False"], ["counts down (reversed)", "True"]]), "REV");
            this.setPreviousStatement(true, "pyb_setup");
            this.setNextStatement(true, "pyb_setup");
            this.setInputsInline(true);
            this.setStyle("pyb_action");
            keepInSetup(this);
            this.setTooltip("Para motores con otro encoder (por ejemplo TT de Yahboom: unas 2535 cuentas por vuelta). 'counts down (reversed)': el encoder cuenta hacia abajo con potencia positiva. Ponlo despues del bloque del motor.");
        },
    };
    GEN["pyb_setup_encoder"] = function (b) {
        return dev(b) + ".set_encoder(" + v(b, "CPR", "585") + ", " + b.getFieldValue("REV") + ")\n";
    };

    // Aceleraciones de la base segun el sentido (va en set up): la libreria elige sola
    Blockly.Blocks["pyb_setup_drive_accel"] = {
        init: function () {
            addHead(this, "drivebase");
            deviceInput(this, "drivebase");
            numInput(this, "FWD_START", 750, "mm/s²", "forward: start");
            numInput(this, "FWD_BRAKE", 750, "mm/s²", "brake");
            numInput(this, "REV_START", 750, "mm/s²", "backward: start");
            numInput(this, "REV_BRAKE", 750, "mm/s²", "brake");
            this.setPreviousStatement(true, "pyb_setup");
            this.setNextStatement(true, "pyb_setup");
            this.setInputsInline(true);
            this.setStyle("pyb_action");
            keepInSetup(this);
            this.setTooltip("Aceleracion al arrancar y al frenar, hacia adelante y hacia atras. El robot usa sola la que toca segun el sentido. Ponlo despues del bloque de la base.");
        },
    };
    GEN["pyb_setup_drive_accel"] = function (b) {
        const pair = (x, y) => "(" + v(b, x, "750") + ", " + v(b, y, "750") + ")";
        return dev(b) + ".settings(straight_acceleration=" + pair("FWD_START", "FWD_BRAKE") +
            ", reverse_acceleration=" + pair("REV_START", "REV_BRAKE") + ")\n";
    };

    // Factor de escala del giroscopio (va en set up)
    Blockly.Blocks["pyb_setup_gyro_scale"] = {
        init: function () {
            addHead(this, "gyro");
            deviceInput(this, "hub");
            numInput(this, "SCALE", 1, "", "gyro scale");
            this.setPreviousStatement(true, "pyb_setup");
            this.setNextStatement(true, "pyb_setup");
            this.setInputsInline(true);
            this.setStyle("pyb_sensor");
            keepInSetup(this);
            this.setTooltip("Corrige el giroscopio. 1 = sin corregir. Si el robot se queda corto al girar, pon un poco menos de 1 (por ejemplo 0.9955); si se pasa, un poco mas.");
        },
    };
    GEN["pyb_setup_gyro_scale"] = function (b) {
        return "hub.imu.set_scale(" + v(b, "SCALE", "1") + ")\n";
    };

    // -----------------------------------------------------------------------
    // Motores
    // -----------------------------------------------------------------------
    modalBlock("pyb_motor_run", {
        defaultMode: "angle",
        modes: [["by", "angle"], ["towards", "target"], ["forever", "forever"], ["for", "time"], ["to end stop", "stalled"]],
        head: function (b) {
            addHead(b, "motor");
            deviceInput(b, "motor");
            numInput(b, "SPEED", 500, "°/s", "run at");
            return b.appendDummyInput("MODEROW");
        },
        shape: function (b, m) {
            if (m === "angle") {
                numInput(b, "ANGLE", 360, "°");
                choiceInput(b, "THEN", "pyb_then", "Stop.HOLD", "then");
            } else if (m === "target") {
                numInput(b, "ANGLE", 90, "°");
                choiceInput(b, "THEN", "pyb_then", "Stop.HOLD", "then");
            } else if (m === "time") {
                numInput(b, "TIME", 1000, "ms");
                choiceInput(b, "THEN", "pyb_then", "Stop.HOLD", "then");
            } else if (m === "stalled") {
                numInput(b, "DUTY", 50, "%", "with power limit");
                choiceInput(b, "THEN", "pyb_then", "Stop.COAST", "then");
            }
        },
        finish: function (b) {
            statement(b, "pyb_action");
        },
        code: function (b, m) {
            const d = dev(b), s = v(b, "SPEED", "500");
            if (m === "forever") return d + ".run(" + s + ")\n";
            if (m === "angle") return "await " + d + ".run_angle(" + s + ", " + v(b, "ANGLE") + ", then=" + v(b, "THEN", "Stop.HOLD") + ")\n";
            if (m === "target") return "await " + d + ".run_target(" + s + ", " + v(b, "ANGLE") + ", then=" + v(b, "THEN", "Stop.HOLD") + ")\n";
            if (m === "time") return "await " + d + ".run_time(" + s + ", " + v(b, "TIME") + ", then=" + v(b, "THEN", "Stop.HOLD") + ")\n";
            return "await " + d + ".run_until_stalled(" + s + ", then=" + v(b, "THEN", "Stop.COAST") + ", duty_limit=" + v(b, "DUTY", "50") + ")\n";
        },
    });

    Blockly.Blocks["pyb_motor_stop"] = {
        init: function () {
            addHead(this, "motor");
            deviceInput(this, "motor");
            choiceInput(this, "KIND", "pyb_stop_kind", "hold", "stop");
            statement(this, "pyb_action");
        },
    };
    GEN["pyb_motor_stop"] = function (b) {
        return dev(b) + "." + v(b, "KIND", "stop") + "()\n";
    };

    Blockly.Blocks["pyb_motor_dc"] = {
        init: function () {
            addHead(this, "motor");
            deviceInput(this, "motor");
            numInput(this, "DUTY", 50, "%", "power at");
            this.appendDummyInput().appendField("duty cycle");
            statement(this, "pyb_action");
        },
    };
    GEN["pyb_motor_dc"] = function (b) {
        return dev(b) + ".dc(" + v(b, "DUTY") + ")\n";
    };

    Blockly.Blocks["pyb_motor_reset_angle"] = {
        init: function () {
            addHead(this, "motor");
            deviceInput(this, "motor");
            numInput(this, "ANGLE", 0, "°", "reset angle to");
            statement(this, "pyb_sensor");
        },
    };
    GEN["pyb_motor_reset_angle"] = function (b) {
        return dev(b) + ".reset_angle(" + v(b, "ANGLE") + ")\n";
    };

    Blockly.Blocks["pyb_motor_measure"] = {
        init: function () {
            addHead(this, "motor", true);
            deviceInput(this, "motor");
            this.appendDummyInput().appendField("get").appendField(new Blockly.FieldDropdown(
                [["angle", "angle()"], ["speed", "speed()"], ["load", "load()"], ["stalled", "stalled()"], ["done", "done()"]]), "WHAT");
            value(this, "pyb_sensor");
        },
    };
    GEN["pyb_motor_measure"] = function (b) {
        return [dev(b) + "." + b.getFieldValue("WHAT"), ORDER_MEMBER];
    };

    modalBlock("pyb_motor_configure", {
        defaultMode: "speed",
        modes: [["maximum speed", "speed"], ["acceleration", "acceleration"], ["maximum power", "torque"]],
        head: function (b) {
            addHead(b, "motor");
            deviceInput(b, "motor");
            return b.appendDummyInput("MODEROW").appendField("configure");
        },
        shape: function (b, m) {
            if (m === "speed") numInput(b, "VALUE", 1000, "°/s");
            else if (m === "acceleration") numInput(b, "VALUE", 2000, "°/s²");
            else numInput(b, "VALUE", 100, "%");
        },
        finish: function (b) {
            statement(b, "pyb_action");
        },
        code: function (b, m) {
            const arg = m === "speed" ? "speed" : m === "acceleration" ? "acceleration" : "torque";
            return dev(b) + ".control.limits(" + arg + "=" + v(b, "VALUE") + ")\n";
        },
    });

    // -----------------------------------------------------------------------
    // Servos (no miden su posicion: el angulo es el ultimo enviado)
    // -----------------------------------------------------------------------
    modalBlock("pyb_servo_run", {
        defaultMode: "target",
        modes: [["towards", "target"], ["by", "angle"], ["forever", "forever"], ["for", "time"]],
        head: function (b) {
            addHead(b, "servo");
            deviceInput(b, "servo");
            numInput(b, "SPEED", 180, "°/s", "run at");
            return b.appendDummyInput("MODEROW");
        },
        shape: function (b, m) {
            if (m === "target") numInput(b, "ANGLE", 90, "°");
            else if (m === "angle") numInput(b, "ANGLE", 30, "°");
            else if (m === "time") numInput(b, "TIME", 1000, "ms");
            if (m !== "forever") choiceInput(b, "THEN", "pyb_then", "Stop.HOLD", "then");
        },
        finish: function (b) {
            statement(b, "pyb_action");
            b.setTooltip("Mueve el servo a esa velocidad (con 0 °/s salta de golpe). towards: hasta ese angulo. by: tantos grados desde donde esta (negativo: al otro lado). forever: sigue moviendose y el programa continua, hasta el limite o hasta hold/coast. for: durante ese tiempo. then hold/brake: se queda haciendo fuerza; coast: lo suelta al llegar. Angulos de 0 a 200 °; muchos servos giran solo hasta 180.");
        },
        code: function (b, m) {
            const d = dev(b), s = v(b, "SPEED", "180"), then = ", then=" + v(b, "THEN", "Stop.HOLD");
            if (m === "forever") return d + ".run(" + s + ")\n";
            if (m === "time") return "await " + d + ".run_time(" + s + ", " + v(b, "TIME", "1000") + then + ")\n";
            const fn = m === "angle" ? "run_angle" : "run_target";
            return "await " + d + "." + fn + "(" + s + ", " + v(b, "ANGLE", "90") + then + ")\n";
        },
    });

    Blockly.Blocks["pyb_servo_stop"] = {
        init: function () {
            addHead(this, "servo");
            deviceInput(this, "servo");
            // por defecto "coast" (soltar): los programas guardados con el bloque "release" siguen igual
            choiceInput(this, "KIND", "pyb_stop_kind", "stop", "stop");
            statement(this, "pyb_action");
            this.setTooltip("Para el servo. hold / brake: se queda quieto haciendo fuerza en ese angulo. coast: lo suelta (deja de hacer fuerza).");
        },
    };
    GEN["pyb_servo_stop"] = function (b) {
        return dev(b) + "." + v(b, "KIND", "stop") + "()\n";
    };

    Blockly.Blocks["pyb_servo_track"] = {
        init: function () {
            addHead(this, "servo");
            deviceInput(this, "servo");
            numInput(this, "ANGLE", 90, "°", "track target");
            statement(this, "pyb_action");
            this.setTooltip("Salta a ese angulo al instante y el programa sigue sin esperar. Para seguir un valor que cambia dentro de un bucle.");
        },
    };
    GEN["pyb_servo_track"] = function (b) {
        return dev(b) + ".track_target(" + v(b, "ANGLE", "90") + ")\n";
    };

    Blockly.Blocks["pyb_servo_reset_angle"] = {
        init: function () {
            addHead(this, "servo");
            deviceInput(this, "servo");
            numInput(this, "ANGLE", 90, "°", "it is now at");
            statement(this, "pyb_sensor");
            this.setTooltip("Le dice al programa en que angulo esta el servo, sin moverlo. Asi el primer movimiento es suave en vez de un salto.");
        },
    };
    GEN["pyb_servo_reset_angle"] = function (b) {
        return dev(b) + ".reset_angle(" + v(b, "ANGLE", "90") + ")\n";
    };

    Blockly.Blocks["pyb_servo_angle"] = {
        init: function () {
            addHead(this, "servo", true);
            deviceInput(this, "servo");
            this.appendDummyInput().appendField("get").appendField(new Blockly.FieldDropdown(
                [["angle", "angle()"], ["speed", "speed()"], ["done", "done()"]]), "WHAT");
            value(this, "pyb_sensor");
            this.setTooltip("angle: el ultimo angulo enviado (el servo no puede medir su posicion). speed: grados/s con que se mueve ahora. done: si ya termino de moverse.");
        },
    };
    GEN["pyb_servo_angle"] = function (b) {
        return [dev(b) + "." + (b.getFieldValue("WHAT") || "angle()"), ORDER_MEMBER];
    };

    // -----------------------------------------------------------------------
    // Base de traccion
    // -----------------------------------------------------------------------
    modalBlock("pyb_drive_move", {
        defaultMode: "straight",
        modes: [["straight", "straight"], ["turn", "turn"], ["turn to", "turn_to"], ["curve", "arc_deg"], ["curve for", "arc_mm"]],
        head: function (b) {
            addHead(b, "drivebase");
            deviceInput(b, "drivebase");
            return b.appendDummyInput("MODEROW").appendField("drive");
        },
        shape: function (b, m) {
            if (m === "straight") {
                numInput(b, "DIST", 250, "mm", "for");
            } else if (m === "turn") {
                numInput(b, "ANGLE", 90, "°", "by");
            } else if (m === "turn_to") {
                numInput(b, "ANGLE", 90, "°");
            } else if (m === "arc_deg") {
                numInput(b, "RADIUS", 100, "mm", "radius");
                numInput(b, "ANGLE", 90, "°", "by");
            } else {
                numInput(b, "RADIUS", 100, "mm", "radius");
                numInput(b, "DIST", 250, "mm", "for");
            }
            choiceInput(b, "THEN", "pyb_then", "Stop.HOLD", "then");
        },
        finish: function (b) {
            statement(b, "pyb_action");
        },
        code: function (b, m) {
            const d = dev(b), then = ", then=" + v(b, "THEN", "Stop.HOLD");
            if (m === "straight") return "await " + d + ".straight(" + v(b, "DIST") + then + ")\n";
            if (m === "turn") return "await " + d + ".turn(" + v(b, "ANGLE") + then + ")\n";
            if (m === "turn_to") return "await " + d + ".turn(" + v(b, "ANGLE") + then + ", absolute=True)\n";
            if (m === "arc_deg") return "await " + d + ".arc(" + v(b, "RADIUS") + ", angle=" + v(b, "ANGLE") + then + ")\n";
            return "await " + d + ".arc(" + v(b, "RADIUS") + ", distance=" + v(b, "DIST") + then + ")\n";
        },
    });

    Blockly.Blocks["pyb_drive_start"] = {
        init: function () {
            addHead(this, "drivebase");
            deviceInput(this, "drivebase");
            numInput(this, "SPEED", 100, "mm/s", "start at");
            numInput(this, "RATE", 0, "°/s", "and");
            statement(this, "pyb_action");
        },
    };
    GEN["pyb_drive_start"] = function (b) {
        return dev(b) + ".drive(" + v(b, "SPEED") + ", " + v(b, "RATE") + ")\n";
    };

    // Seguir una linea con los dos sensores de luz (uno a cada lado de la linea)
    Blockly.Blocks["pyb_follow_line"] = {
        init: function () {
            addHead(this, "drivebase");
            deviceInput(this, "drivebase");
            deviceInput(this, "light", "LEFT").appendField("follow line, left");
            deviceInput(this, "light", "RIGHT").appendField("right");
            numInput(this, "DIST", 300, "mm", "for");
            numInput(this, "SPEED", 100, "mm/s", "at");
            numInput(this, "GAIN", 0.8, "", "gain");
            choiceInput(this, "THEN", "pyb_then", "Stop.HOLD", "then");
            statement(this, "pyb_action");
            this.setInputsInline(false);          // muchos datos: uno por fila, para que el bloque no sea larguisimo
            this.setTooltip("Va por una linea con un sensor de luz a cada lado de ella, hasta recorrer esa distancia. Si se mueve en zigzag, baja gain o la velocidad; si se sale en las curvas, sube gain.");
        },
    };
    GEN["pyb_follow_line"] = function (b) {
        return "await " + dev(b) + ".follow_line(" + dev(b, "LEFT") + ", " + dev(b, "RIGHT") + ", " + v(b, "DIST", "300") +
            ", speed=" + v(b, "SPEED", "100") + ", gain=" + v(b, "GAIN", "0.8") + ", then=" + v(b, "THEN", "Stop.HOLD") + ")\n";
    };

    Blockly.Blocks["pyb_drive_stop"] = {
        init: function () {
            addHead(this, "drivebase");
            deviceInput(this, "drivebase");
            choiceInput(this, "KIND", "pyb_stop_kind", "stop", "stop");
            statement(this, "pyb_action");
        },
    };
    GEN["pyb_drive_stop"] = function (b) {
        return dev(b) + "." + v(b, "KIND", "stop") + "()\n";
    };

    Blockly.Blocks["pyb_drive_use_gyro"] = {
        init: function () {
            addHead(this, "drivebase");
            deviceInput(this, "drivebase");
            this.appendDummyInput().appendField("use").appendField(new Blockly.FieldDropdown(
                [["gyro", "True"], ["no gyro", "False"]]), "GYRO");
            statement(this, "pyb_sensor");
        },
    };
    GEN["pyb_drive_use_gyro"] = function (b) {
        return dev(b) + ".use_gyro(" + b.getFieldValue("GYRO") + ")\n";
    };

    Blockly.Blocks["pyb_drive_reset"] = {
        init: function () {
            addHead(this, "drivebase");
            deviceInput(this, "drivebase");
            numInput(this, "DIST", 0, "mm", "reset distance");
            numInput(this, "ANGLE", 0, "°", "angle");
            statement(this, "pyb_sensor");
        },
    };
    GEN["pyb_drive_reset"] = function (b) {
        return dev(b) + ".reset(" + v(b, "DIST") + ", " + v(b, "ANGLE") + ")\n";
    };

    Blockly.Blocks["pyb_drive_measure"] = {
        init: function () {
            addHead(this, "drivebase", true);
            deviceInput(this, "drivebase");
            this.appendDummyInput().appendField("get").appendField(new Blockly.FieldDropdown(
                [["distance", "distance()"], ["angle", "angle()"], ["speed", "state()[1]"], ["turn rate", "state()[3]"],
                    ["done", "done()"], ["stalled", "stalled()"]]), "WHAT");
            value(this, "pyb_sensor");
        },
    };
    GEN["pyb_drive_measure"] = function (b) {
        return [dev(b) + "." + b.getFieldValue("WHAT"), ORDER_MEMBER];
    };

    modalBlock("pyb_drive_configure", {
        defaultMode: "straight_speed",
        modes: [["drive speed", "straight_speed"], ["drive acceleration", "straight_acceleration"],
            ["drive start + brake", "straight_accel_decel"],
            ["turn speed", "turn_rate"], ["turn acceleration", "turn_acceleration"],
            ["turn start + brake", "turn_accel_decel"]],
        head: function (b) {
            addHead(b, "drivebase");
            deviceInput(b, "drivebase");
            return b.appendDummyInput("MODEROW").appendField("configure");
        },
        shape: function (b, m) {
            if (m === "straight_accel_decel" || m === "turn_accel_decel") {
                const unit = m === "turn_accel_decel" ? "°/s²" : "mm/s²";
                numInput(b, "VALUE", 750, unit, "start");
                numInput(b, "DECEL", 750, unit, "brake");
                return;
            }
            const d = { straight_speed: [200, "mm/s"], straight_acceleration: [750, "mm/s²"], turn_rate: [150, "°/s"], turn_acceleration: [750, "°/s²"] }[m];
            numInput(b, "VALUE", d[0], d[1]);
        },
        finish: function (b) {
            statement(b, "pyb_action");
            b.setTooltip("Velocidad y aceleracion de la base. 'start + brake' pone por separado la aceleracion al arrancar y al frenar; las otras opciones de aceleracion ponen la misma para las dos. Vale para los movimientos siguientes.");
        },
        code: function (b, m) {
            if (m === "straight_accel_decel" || m === "turn_accel_decel") {
                const arg = m === "turn_accel_decel" ? "turn_acceleration" : "straight_acceleration";
                return dev(b) + ".settings(" + arg + "=(" + v(b, "VALUE", "750") + ", " + v(b, "DECEL", "750") + "))\n";
            }
            return dev(b) + ".settings(" + m + "=" + v(b, "VALUE") + ")\n";
        },
    });

    // -----------------------------------------------------------------------
    // Sensores y hub
    // -----------------------------------------------------------------------
    Blockly.Blocks["pyb_distance"] = {
        init: function () {
            addHead(this, "distance", true);
            deviceInput(this, "distance");
            this.appendDummyInput().appendField("distance");
            value(this, "pyb_sensor", "Number");
        },
    };
    GEN["pyb_distance"] = function (b) {
        return [dev(b) + ".distance()", ORDER_MEMBER];
    };

    Blockly.Blocks["pyb_reflection"] = {
        init: function () {
            addHead(this, "light", true);
            deviceInput(this, "light");
            this.appendDummyInput().appendField("reflected light");
            value(this, "pyb_sensor", "Number");
        },
    };
    GEN["pyb_reflection"] = function (b) {
        return [dev(b) + ".reflection()", ORDER_MEMBER];
    };

    Blockly.Blocks["pyb_hub_heading"] = {
        init: function () {
            addHead(this, "gyro", true);
            deviceInput(this, "hub");
            this.appendDummyInput().appendField("get heading");
            value(this, "pyb_sensor", "Number");
        },
    };
    GEN["pyb_hub_heading"] = function () {
        return ["hub.imu.heading()", ORDER_MEMBER];
    };

    Blockly.Blocks["pyb_hub_reset_heading"] = {
        init: function () {
            addHead(this, "gyro");
            deviceInput(this, "hub");
            numInput(this, "ANGLE", 0, "°", "reset heading to");
            statement(this, "pyb_sensor");
        },
    };
    GEN["pyb_hub_reset_heading"] = function (b) {
        return "hub.imu.reset_heading(" + v(b, "ANGLE") + ")\n";
    };

    Blockly.Blocks["pyb_hub_button"] = {
        init: function () {
            addHead(this, "button", true);
            deviceInput(this, "hub");
            choiceInput(this, "BUTTON", "pyb_button", "Button.CENTER");
            this.appendDummyInput().appendField("is pressed");
            value(this, "pyb_sensor", "Boolean");
        },
    };
    GEN["pyb_hub_button"] = function (b) {
        return [v(b, "BUTTON", "Button.CENTER") + " in hub.buttons.pressed()", PY.ORDER_RELATIONAL];
    };

    // Modo de ejecucion (va en set up). Por defecto, sin este bloque, el boton del XRP empieza,
    // detiene y vuelve a ejecutar el programa (run_with_button).
    Blockly.Blocks["pyb_setup_runmode"] = {
        init: function () {
            addHead(this, "button");
            this.getInput("HEAD").appendField("run program")
                .appendField(new Blockly.FieldDropdown([
                    ["start / stop / repeat with the button", "button"],
                    ["once, when RUN is pressed", "once"],
                ]), "MODE");
            this.setPreviousStatement(true, "pyb_setup");
            this.setNextStatement(true, "pyb_setup");
            this.setInputsInline(true);
            this.setStyle("pyb_hub");
            keepInSetup(this);
            this.setTooltip("Con el boton (por defecto): pulsa el boton del XRP para empezar, otra vez para detener y otra vez para repetir. 'once': el programa corre una vez al pulsar RUN y el boton solo lo detiene.");
        },
    };
    GEN["pyb_setup_runmode"] = function () {
        return "";
    };

    Blockly.Blocks["pyb_hub_wait_button"] = {
        init: function () {
            addHead(this, "button");
            deviceInput(this, "hub");
            this.appendDummyInput().appendField("wait for button press");
            statement(this, "pyb_control");
            this.setTooltip("Espera a que se pulse y se suelte el boton del XRP, por ejemplo para empezar. Mientras espera, el boton no detiene el programa.");
        },
    };
    GEN["pyb_hub_wait_button"] = function () {
        return "await hub.buttons.wait_for_press()\n";
    };

    Blockly.Blocks["pyb_hub_stop_button"] = {
        init: function () {
            addHead(this, "stop");
            deviceInput(this, "hub");
            choiceInput(this, "BUTTON", "pyb_stop_button", "Button.CENTER", "stop button is");
            statement(this, "pyb_hub");
        },
    };
    GEN["pyb_hub_stop_button"] = function (b) {
        return "hub.system.set_stop_button(" + v(b, "BUTTON", "Button.CENTER") + ")\n";
    };

    Blockly.Blocks["pyb_hub_beep"] = {
        init: function () {
            addHead(this, "speaker");
            deviceInput(this, "hub");
            numInput(this, "FREQ", 500, "Hz", "beep at");
            numInput(this, "TIME", 100, "ms", "for");
            statement(this, "pyb_action");
        },
    };
    GEN["pyb_hub_beep"] = function (b) {
        return "await hub.speaker.beep(" + v(b, "FREQ") + ", " + v(b, "TIME") + ")\n";
    };

    Blockly.Blocks["pyb_hub_light"] = {
        init: function () {
            addHead(this, "lamp");
            deviceInput(this, "hub");
            choiceInput(this, "COLOR", "pyb_color", "Color.GREEN", "light on");
            statement(this, "pyb_action");
        },
    };
    GEN["pyb_hub_light"] = function (b) {
        return "hub.light.on(" + v(b, "COLOR", "Color.GREEN") + ")\n";
    };

    Blockly.Blocks["pyb_watch_time"] = {
        init: function () {
            addHead(this, "watch", true);
            deviceInput(this, "watch");
            this.appendDummyInput().appendField("time");
            value(this, "pyb_sensor", "Number");
        },
    };
    GEN["pyb_watch_time"] = function (b) {
        return [dev(b) + ".time()", ORDER_MEMBER];
    };

    Blockly.Blocks["pyb_watch_do"] = {
        init: function () {
            addHead(this, "watch");
            deviceInput(this, "watch");
            this.appendDummyInput().appendField(new Blockly.FieldDropdown(
                [["reset", "reset"], ["pause", "pause"], ["resume", "resume"]]), "DO");
            statement(this, "pyb_sensor");
        },
    };
    GEN["pyb_watch_do"] = function (b) {
        return dev(b) + "." + b.getFieldValue("DO") + "()\n";
    };

    // -----------------------------------------------------------------------
    // Esperar, multitask, tareas, imprimir
    // -----------------------------------------------------------------------
    Blockly.Blocks["pyb_wait"] = {
        init: function () {
            addHead(this, "wait");
            numInput(this, "TIME", 1000, "ms", "wait");
            statement(this, "pyb_control");
        },
    };
    GEN["pyb_wait"] = function (b) {
        return "await wait(" + v(b, "TIME") + ")\n";
    };

    Blockly.Blocks["pyb_wait_until"] = {
        init: function () {
            addHead(this, "wait");
            this.appendValueInput("COND").setCheck("Boolean").appendField("wait until");
            statement(this, "pyb_control");
        },
    };
    GEN["pyb_wait_until"] = function (b) {
        const c = PY.valueToCode(b, "COND", ORDER_NONE) || "False";
        return "while not (" + c + "):\n" + PY.INDENT + "await wait(10)\n";
    };

    Blockly.Blocks["pyb_wait_forever"] = {
        init: function () {
            addHead(this, "wait");
            this.getInput("HEAD").appendField("wait forever");
            this.setPreviousStatement(true, null);
            this.setStyle("pyb_control");
        },
    };
    GEN["pyb_wait_forever"] = function () {
        return "while True:\n" + PY.INDENT + "await wait(1000)\n";
    };

    Blockly.Blocks["pyb_forever"] = {
        init: function () {
            this.appendDummyInput().appendField("forever");
            this.appendStatementInput("DO");
            this.setPreviousStatement(true, null);
            this.setStyle("pyb_control");
        },
    };
    GEN["pyb_forever"] = function (b) {
        let body = PY.statementToCode(b, "DO");
        body = PY.addLoopTrap(body, b) || PY.INDENT + "pass\n";
        return "while True:\n" + body;
    };

    // multitask con 2 a 6 ramas; los botones + y - agregan o quitan ramas
    const PLUS = "data:image/svg+xml;utf8," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18"><circle cx="9" cy="9" r="8" fill="#fff" fill-opacity=".25"/><path d="M9 5v8M5 9h8" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>');
    const MINUS = "data:image/svg+xml;utf8," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18"><circle cx="9" cy="9" r="8" fill="#fff" fill-opacity=".25"/><path d="M5 9h8" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>');

    Blockly.Blocks["pyb_multitask"] = {
        init: function () {
            this.pybCount = 2;
            addHead(this, "multitask");
            this.getInput("HEAD").appendField("multitask until")
                .appendField(new Blockly.FieldDropdown([["all", "False"], ["one", "True"]]), "RACE")
                .appendField("done");
            this.updateShape_();
            this.setPreviousStatement(true, null);
            this.setNextStatement(true, null);
            this.setStyle("pyb_program");
            this.setTooltip("Hace varias cosas a la vez. 'all': espera a que terminen todas. 'one': termina con la primera y detiene las demas.");
        },
        saveExtraState: function () {
            return { count: this.pybCount };
        },
        loadExtraState: function (s) {
            this.pybCount = (s && s.count) || 2;
            this.updateShape_();
        },
        mutationToDom: function () {
            const m = Blockly.utils.xml.createElement("mutation");
            m.setAttribute("count", this.pybCount);
            return m;
        },
        domToMutation: function (xml) {
            this.loadExtraState({ count: parseInt(xml.getAttribute("count"), 10) });
        },
        updateShape_: function () {
            if (this.getInput("BUTTONS")) this.removeInput("BUTTONS");
            let i = 0;
            while (this.getInput("TASK" + i)) i++;
            while (i > this.pybCount) {
                i--;
                this.removeInput("TASK" + i);
            }
            while (i < this.pybCount) {
                this.appendStatementInput("TASK" + i);
                i++;
            }
            const self = this;
            const row = this.appendDummyInput("BUTTONS");
            if (this.pybCount > 2) row.appendField(new Blockly.FieldImage(MINUS, 18, 18, "-", function () {
                self.pybCount--;
                self.updateShape_();
            }));
            if (this.pybCount < 6) row.appendField(new Blockly.FieldImage(PLUS, 18, 18, "+", function () {
                self.pybCount++;
                self.updateShape_();
            }));
        },
    };

    let taskCounter = 0;

    function globalsLine(block) {
        const vars = Blockly.Variables.allUsedVarModels(block.workspace).map(m => PY.nameDB_.getName(m.getId(), "VARIABLE"));
        return vars.length ? PY.INDENT + "global " + vars.join(", ") + "\n" : "";
    }

    GEN["pyb_multitask"] = function (b) {
        const names = [];
        let defs = "";
        for (let i = 0; i < b.pybCount; i++) {
            const body = PY.statementToCode(b, "TASK" + i) || PY.INDENT + "pass\n";
            const name = "_task_" + (++taskCounter);
            names.push(name + "()");
            defs += "async def " + name + "():\n" + globalsLine(b) + body;
        }
        return defs + "await multitask(" + names.join(", ") + ", race=" + b.getFieldValue("RACE") + ")\n";
    };

    Blockly.Blocks["pyb_task"] = {
        init: function () {
            addHead(this, "task");
            this.getInput("HEAD").appendField(new Blockly.FieldTextInput("my task"), "NAME");
            this.appendStatementInput("DO");
            this.setStyle("pyb_program");
            this.setTooltip("Una tarea propia. Se usa con el bloque 'call' o dentro de multitask.");
        },
    };
    GEN["pyb_task"] = function () {
        return "";      // se genera aparte, antes de main
    };

    function taskNames(ws) {
        if (!ws) return [];
        const w = ws.isFlyout && ws.targetWorkspace ? ws.targetWorkspace : ws;
        return w.getAllBlocks(false).filter(b => b.type === "pyb_task").map(b => b.getFieldValue("NAME"));
    }

    class PybTaskField extends Blockly.FieldDropdown {
        constructor() {
            super(function () {
                const blk = this.getSourceBlock && this.getSourceBlock();
                const names = taskNames(blk ? blk.workspace : null);
                const cur = this.getValue ? this.getValue() : null;
                if (cur && !names.includes(cur)) names.push(cur);
                if (!names.length) names.push("my task");
                return names.map(n => [n, n]);
            });
        }
        doClassValidation_(v) {
            return v;
        }
        getOptions() {
            return super.getOptions(false);     // siempre al dia (nombres que cambian)
        }
    }

    Blockly.Blocks["pyb_call"] = {
        init: function () {
            addHead(this, "call");
            this.getInput("HEAD").appendField("call").appendField(new PybTaskField(), "NAME");
            statement(this, "pyb_function");
        },
    };
    GEN["pyb_call"] = function (b) {
        return "await " + pyName(b.getFieldValue("NAME")) + "()\n";
    };

    Blockly.Blocks["pyb_stop_program"] = {
        init: function () {
            addHead(this, "stop");
            this.getInput("HEAD").appendField("stop program");
            this.setPreviousStatement(true, null);
            this.setStyle("pyb_hub");
        },
    };
    GEN["pyb_stop_program"] = function () {
        return "raise SystemExit\n";
    };

    Blockly.Blocks["pyb_print"] = {
        init: function () {
            addHead(this, "print");
            const input = this.appendValueInput("TEXT").appendField("print");
            input.connection.setShadowState({ type: "text", fields: { TEXT: "Hello, Pybricks!" } });
            statement(this, "pyb_action");
        },
    };
    GEN["pyb_print"] = function (b) {
        return "print(" + (PY.valueToCode(b, "TEXT", ORDER_NONE) || "''") + ")\n";
    };

    Blockly.Blocks["pyb_comment"] = {
        init: function () {
            addHead(this, "comment");
            this.getInput("HEAD").appendField(new Blockly.FieldTextInput("Describe your program."), "TEXT");
            this.setPreviousStatement(true, null);
            this.setNextStatement(true, null);
            this.setStyle("pyb_comment");
        },
    };
    GEN["pyb_comment"] = function (b) {
        return "# " + String(b.getFieldValue("TEXT")).replace(/\n/g, " ") + "\n";
    };

    // -----------------------------------------------------------------------
    // Programa completo: set up -> tareas -> main -> run_task(main())
    // -----------------------------------------------------------------------
    function hasPybProgram(ws) {
        return ws.getTopBlocks(false).some(b => b.type === "pyb_program" || b.type === "pyb_setup");
    }

    const originalWorkspaceToCode = PY.workspaceToCode.bind(PY);
    PY.workspaceToCode = function (ws) {
        if (!ws || !hasPybProgram(ws)) return originalWorkspaceToCode(ws);
        const oldTrap = PY.INFINITE_LOOP_TRAP;
        PY.INFINITE_LOOP_TRAP = "await wait(0)\n";     // los bucles ceden el turno (multitask)
        taskCounter = 0;
        try {
            PY.init(ws);
            const top = ws.getTopBlocks(true);
            let runMode = "button";
            let setup = "hub = XRPHub()\n";
            let tasks = "";
            let main = "";
            for (const b of top) {
                if (b.type === "pyb_setup") {
                    // solo bloques de dispositivos: cualquier otro (por ejemplo un "await") romperia el programa
                    let dev = b.getInputTargetBlock("DEVICES");
                    while (dev) {
                        if (dev.type === "pyb_setup_runmode") runMode = dev.getFieldValue("MODE");
                        if (/^pyb_setup_/.test(dev.type)) setup += GEN[dev.type](dev);
                        dev = dev.getNextBlock();
                    }
                } else if (b.type === "pyb_task") {
                    const body = PY.statementToCode(b, "DO") || PY.INDENT + "pass\n";
                    tasks += "async def " + pyName(b.getFieldValue("NAME")) + "():\n" + globalsLine(b) + body + "\n\n";
                } else if (b.type === "pyb_program") {
                    let body = PY.blockToCode(b.getNextBlock()) || "";
                    if (Array.isArray(body)) body = body[0];
                    body = PY.prefixLines(body, PY.INDENT) || PY.INDENT + "pass\n";
                    main += "async def main():\n" + globalsLine(b) + body + "\n\n";
                }
            }
            let code = "from pybricks_xrp import *\n\n# set up\n" + setup.replace(/\n+$/, "\n") + "\n\n" + tasks + main;
            if (main) code += runMode === "once" ? "run_task(main())\n" : "run_with_button(main)\n";
            code = PY.finish(code);
            code = code.replace(/^\s+\n/, "").replace(/\n\s+$/, "\n");
            return code;
        } finally {
            PY.INFINITE_LOOP_TRAP = oldTrap;
        }
    };

    // -----------------------------------------------------------------------
    // Paleta como la de Pybricks
    // -----------------------------------------------------------------------
    function blk(type, extra) {
        return Object.assign({ kind: "block", type: type }, extra || {});
    }

    function mode(type, m) {
        return blk(type, { extraState: { mode: m } });
    }

    const C = PYB_STYLES;
    const toolbox = {
        kind: "categoryToolbox",
        contents: [
            {
                kind: "category", name: "Set up", colour: C.pyb_program[0], contents: [
                    blk("pyb_setup", {
                        inputs: {
                            DEVICES: {
                                block: {
                                    type: "pyb_setup_motor", fields: { NAME: "left motor" },
                                    inputs: { PORT: { shadow: { type: "pyb_port", fields: { CHOICE: "Port.A" } } } },
                                    next: {
                                        block: {
                                            type: "pyb_setup_motor", fields: { NAME: "right motor" },
                                            inputs: { PORT: { shadow: { type: "pyb_port", fields: { CHOICE: "Port.B" } } } },
                                            next: {
                                                block: {
                                                    type: "pyb_setup_drivebase", fields: { NAME: "drive base" },
                                                    inputs: {
                                                        LEFT: { shadow: { type: "pyb_dev_motor", fields: { DEV: "left motor" } } },
                                                        RIGHT: { shadow: { type: "pyb_dev_motor", fields: { DEV: "right motor" } } },
                                                    },
                                                },
                                            },
                                        },
                                    },
                                },
                            },
                        },
                    }),
                    blk("pyb_program"),
                    blk("pyb_setup_motor"),
                    blk("pyb_setup_encoder"),
                    blk("pyb_setup_servo"),
                    blk("pyb_setup_drivebase"),
                    blk("pyb_setup_drive_accel"),
                    blk("pyb_setup_distance"),
                    blk("pyb_setup_light"),
                    blk("pyb_setup_gyro_scale"),
                    blk("pyb_setup_watch"),
                    blk("pyb_setup_runmode"),
                ],
            },
            {
                kind: "category", name: "Drive base", colour: C.pyb_action[0], contents: [
                    mode("pyb_drive_move", "straight"),
                    mode("pyb_drive_move", "turn"),
                    mode("pyb_drive_move", "turn_to"),
                    mode("pyb_drive_move", "arc_deg"),
                    mode("pyb_drive_move", "arc_mm"),
                    blk("pyb_drive_start"),
                    blk("pyb_drive_stop"),
                    blk("pyb_follow_line"),
                    blk("pyb_drive_use_gyro"),
                    blk("pyb_drive_reset"),
                    blk("pyb_drive_measure"),
                    mode("pyb_drive_configure", "straight_speed"),
                    mode("pyb_drive_configure", "straight_accel_decel"),
                    mode("pyb_drive_configure", "turn_rate"),
                ],
            },
            {
                kind: "category", name: "Motors", colour: C.pyb_action[1], contents: [
                    mode("pyb_motor_run", "angle"),
                    mode("pyb_motor_run", "target"),
                    mode("pyb_motor_run", "forever"),
                    mode("pyb_motor_run", "time"),
                    mode("pyb_motor_run", "stalled"),
                    blk("pyb_motor_stop"),
                    blk("pyb_motor_dc"),
                    blk("pyb_motor_reset_angle"),
                    blk("pyb_motor_measure"),
                    mode("pyb_motor_configure", "speed"),
                ],
            },
            {
                kind: "category", name: "Servos", colour: C.pyb_action[1], contents: [
                    blk("pyb_setup_servo"),
                    mode("pyb_servo_run", "target"),
                    mode("pyb_servo_run", "angle"),
                    mode("pyb_servo_run", "forever"),
                    mode("pyb_servo_run", "time"),
                    blk("pyb_servo_stop"),
                    blk("pyb_servo_track"),
                    blk("pyb_servo_reset_angle"),
                    blk("pyb_servo_angle"),
                ],
            },
            {
                kind: "category", name: "Sensors", colour: C.pyb_sensor[0], contents: [
                    blk("pyb_distance"),
                    blk("pyb_reflection"),
                    blk("pyb_hub_heading"),
                    blk("pyb_hub_reset_heading"),
                    blk("pyb_hub_button"),
                    blk("pyb_watch_time"),
                    blk("pyb_watch_do"),
                ],
            },
            {
                kind: "category", name: "Hub", colour: C.pyb_hub[0], contents: [
                    blk("pyb_hub_light"),
                    blk("pyb_hub_beep"),
                    blk("pyb_hub_stop_button"),
                    blk("pyb_stop_program"),
                    blk("pyb_print"),
                    blk("pyb_comment"),
                ],
            },
            {
                kind: "category", name: "Wait", colour: C.pyb_control[0], contents: [
                    blk("pyb_wait"),
                    blk("pyb_wait_until"),
                    blk("pyb_hub_wait_button"),
                    blk("pyb_wait_forever"),
                ],
            },
            {
                kind: "category", name: "Multitask", colour: C.pyb_program[0], contents: [
                    blk("pyb_multitask"),
                    blk("pyb_task"),
                    blk("pyb_call"),
                ],
            },
            {
                kind: "category", name: "Loops", colour: C.pyb_control[0], contents: [
                    blk("controls_repeat_ext", { inputs: { TIMES: { shadow: { type: "math_number", fields: { NUM: 10 } } } } }),
                    blk("pyb_forever"),
                    blk("controls_whileUntil", { fields: { MODE: "UNTIL" } }),
                    blk("controls_whileUntil"),
                    blk("controls_for", {
                        inputs: {
                            FROM: { shadow: { type: "math_number", fields: { NUM: 1 } } },
                            TO: { shadow: { type: "math_number", fields: { NUM: 10 } } },
                            BY: { shadow: { type: "math_number", fields: { NUM: 1 } } },
                        },
                    }),
                    blk("controls_flow_statements"),
                ],
            },
            {
                kind: "category", name: "Logic", colour: C.pyb_logic[0], contents: [
                    blk("controls_if"),
                    blk("controls_if", { extraState: { hasElse: true } }),
                    blk("logic_compare"),
                    blk("logic_operation"),
                    blk("logic_negate"),
                    blk("logic_boolean"),
                ],
            },
            {
                kind: "category", name: "Math", colour: C.pyb_math[0], contents: [
                    blk("math_number"),
                    blk("math_arithmetic", {
                        inputs: {
                            A: { shadow: { type: "math_number", fields: { NUM: 1 } } },
                            B: { shadow: { type: "math_number", fields: { NUM: 1 } } },
                        },
                    }),
                    blk("math_single"),
                    blk("math_round"),
                    blk("math_random_int", {
                        inputs: {
                            FROM: { shadow: { type: "math_number", fields: { NUM: 1 } } },
                            TO: { shadow: { type: "math_number", fields: { NUM: 100 } } },
                        },
                    }),
                    blk("math_constrain", {
                        inputs: {
                            LOW: { shadow: { type: "math_number", fields: { NUM: 0 } } },
                            HIGH: { shadow: { type: "math_number", fields: { NUM: 100 } } },
                        },
                    }),
                    blk("text"),
                    blk("text_join"),
                ],
            },
            { kind: "category", name: "Lists", colour: C.pyb_list[0], contents: [
                blk("lists_create_with"), blk("lists_getIndex"), blk("lists_setIndex"), blk("lists_length")] },
            { kind: "category", name: "Variables", colour: C.pyb_function[0], custom: "VARIABLE" },
        ],
    };

    window.PYBRICKS_TOOLBOX = toolbox;
    // reemplaza la paleta del XRP
    window.baseToolbox = toolbox;
    window.blocklyToolbox = toolbox;
    try {
        baseToolbox = toolbox;          // eslint-disable-line no-global-assign
        blocklyToolbox = toolbox;       // eslint-disable-line no-global-assign
    } catch (e) { /* ignorar */ }

    window.pybPyName = pyName;
})();
