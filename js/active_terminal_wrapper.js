// ##### ACTIVE_TERMINAL_WRAPPER.js #####
// Wraps the Xterm.js class into a class that handles making
// the terminal look active. 

class ActiveTerminal{

 
    // Define common objects used within this class right on object init
    // and open a terminal with addon to fit to parent HTML container
    constructor(_container, state){
        // Related to golden-layout
        this._container = _container;

        this.SHELL_DIV = document.createElement("div");
        this.SHELL_DIV.classList = "shell";
        this._container.element.appendChild(this.SHELL_DIV);

        // The lib/xterm.js file rendererType was hard forced
        // to be 'dom' instead of canvas for compatibility reasons
        this.TERM = new Terminal();                 // The Xterm.js object
        this.TERM.open(this.SHELL_DIV);             // Hook Xterm.js onto HTML object 'terminal'
        this.FITADDON = new FitAddon.FitAddon();    // The Xterm fit addon object
        this.TERM.loadAddon(this.FITADDON);         // Load fit addon in Xterm.js

        // Boton "Clear" (esquina superior derecha) y Cmd+K / Ctrl+K: borran lo que se ve en el Shell.
        // No envian nada al robot.
        this._container.element.style.position = "relative";
        this.CLEAR_BTN = document.createElement("button");
        this.CLEAR_BTN.className = "shell-clear-btn";
        this.CLEAR_BTN.type = "button";
        this.CLEAR_BTN.textContent = "Clear";
        const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
        this.CLEAR_BTN.title = "Borrar el Shell (" + (isMac ? "Cmd" : "Ctrl") + "+K)";
        this.CLEAR_BTN.addEventListener("mousedown", (e) => e.preventDefault());   // no robar el foco
        this.CLEAR_BTN.addEventListener("click", (e) => {
            e.stopPropagation();
            this.clear();
            this.TERM.focus();
        });
        this._container.element.appendChild(this.CLEAR_BTN);
        this.TERM.attachCustomKeyEventHandler((e) => {
            const mod = isMac ? (e.metaKey && !e.ctrlKey) : (e.ctrlKey && !e.metaKey);
            if (mod && !e.altKey && !e.shiftKey && (e.key === "k" || e.key === "K")) {
                if (e.type === "keydown") {
                    e.preventDefault();
                    this.clear();
                }
                return false;       // xterm no la procesa (no llega al robot)
            }
            return true;
        });

        //this.setDarkTheme();

        // Wait until all components have divs before fitting
        setTimeout(() => {
            this.autoFit();
        }, 350)

        // Listen for window resize event and re-fit terminal
        window.addEventListener('resize', this.autoFit.bind(this));

        // Listen for layout resize event and re-fit terminal
        this._container._layoutManager.on('stateChanged', () => {
            if(this.AUTO_RESIZING){
                this.autoFit();
            }
        });


        this._container._layoutManager.on('itemDestroyed', (event) => {
            if(this._container.title == event._target._title){
                this.TERM.dispose();
            }
        });


        // Make sure mouse click anywhere on panel focuses the panel
        this._container.element.addEventListener('click', (event) => {
            this._container.focus();
        });
        this._container.element.addEventListener('focusin', (event) => {
            this._container.focus();
        });


        // Write information to terminal on page load for user
        // and setup callbacks for typing into terminal
        this.initTerminalView();

        // ### CALLBACKS ###
        // Functions defined outside this module but used inside
        this.onType = undefined;

        this.writeln("XRPCode Development Environment");
        this.writeln("Waiting for connection...");

        this.AUTO_RESIZING = true;
    }


    // Borra la pantalla y el historial; deja la linea actual (el ">>>" o lo que se este escribiendo)
    clear(){
        this.TERM.clear();
    }


    doPrintSeparator(){
        this.write("\r\n------------------------------------------------------");
    }


    stopAutoResizing(){
        this.AUTO_RESIZING = false;
    }

    startAutoResizing(){
        this.AUTO_RESIZING = true;
    }


    callbackSetWriteCMD(callback){
        this.CALLBACK_WRITE_CMD = callback;
    }


    setLightTheme(){
        this.TERM.setOption('theme', {
            background: '#fdf6e3',
            cursor: "gray",
            foreground: "black"
        });
    }

    setDarkTheme(){
        this.TERM.setOption('theme', {
            background: '#121212',
            cursor: "white",
            foreground: "white"
        });
    }


    // Resizes the terminal to fit its parent container
    autoFit(){
        this.FITADDON.fit();
    }


    initTerminalView(){
        if (this.TERM._initialized) {
            return;
        }

        this.TERM._initialized = true;

        // Setup special character callback
        this.TERM.onData(e => {
            switch (e) {
                case '':   // Ctrl-V (paste)
                    throw "Paste (uncaught on purpose)";
                break;
                default:    // Send all other characters to RP2040
                    this.onType(e);
            }
        });
    }


    // Allow using write function of Xterm.js through this class
    write(data, color='\x1b[37;1m'){
        this.TERM.write(color + data);
    }

    // Allow using writeln function of Xterm.js through this class
    writeln(data, color='\x1b[37;1m'){
        this.TERM.writeln(color + data);
    }
}
