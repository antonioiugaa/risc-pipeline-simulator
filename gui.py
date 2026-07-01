import tkinter as tk
from tkinter import scrolledtext, messagebox
from cpu_simulator import RISCPipelineSimulator


class SimulatorGUI:
    def __init__(self, root):
        self.sim = RISCPipelineSimulator()
        self.root = root
        self.root.title("Simulator RISC - Pipeline + Cache + Memorie Virtuala")
        self.root.geometry("1000x800")
        self.root.configure(padx=10, pady=10)

        font_main = ("Consolas", 11)
        font_bold = ("Consolas", 12, "bold")

        # --- PANOU STÂNGA (COD) ---
        frame_left = tk.LabelFrame(root, text="Cod Sursa (Adresa: Instructiune)", font=font_bold, padx=5, pady=5)
        frame_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.text_code = scrolledtext.ScrolledText(frame_left, width=35, height=15, font=font_main)
        self.text_code.pack(fill=tk.BOTH, expand=True)

        # Testăm cu un loop pentru a forța cache hit-uri
        default_code = "100: ADD R9, R8, R7\n104: LOAD R1, 0(R9)\n108: SUB R2, R1, R5\n10C: STORE R2, 0(R8)\n110: JMP 100"
        self.text_code.insert(tk.END, default_code)

        btn_load = tk.Button(frame_left, text="Incarca Programul", font=font_bold, bg="#4CAF50", fg="white",
                             command=self.load_code)
        btn_load.pack(fill=tk.X, pady=(10, 0))

        # --- PANOU DREAPTA (SIMULATOR) ---
        frame_right = tk.Frame(root)
        frame_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        frame_top = tk.Frame(frame_right)
        frame_top.pack(fill=tk.X, pady=(0, 10))

        self.lbl_clock = tk.Label(frame_top, text="Clock: 0", font=("Consolas", 14, "bold"), fg="blue")
        self.lbl_clock.pack(side=tk.LEFT, padx=10)

        self.lbl_pc = tk.Label(frame_top, text="PC: 0x100", font=("Consolas", 14, "bold"), fg="purple")
        self.lbl_pc.pack(side=tk.LEFT, padx=10)

        btn_step = tk.Button(frame_top, text="Urmatorul Tact", font=font_bold, bg="#2196F3", fg="white",
                             command=self.next_step)
        btn_step.pack(side=tk.RIGHT)

        frame_pipe = tk.LabelFrame(frame_right, text="Stadii Pipeline", font=font_bold, padx=10, pady=5)
        frame_pipe.pack(fill=tk.X)

        self.lbl_stages = {}
        for stage in ['IF', 'ID', 'EX', 'MEM', 'WB']:
            row = tk.Frame(frame_pipe)
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=f"[{stage}] :", font=font_bold, width=6, anchor="e").pack(side=tk.LEFT)
            lbl_val = tk.Label(row, text="GOL", font=font_main, bg="#f0f0f0", width=40, anchor="w", relief="sunken")
            lbl_val.pack(side=tk.LEFT, padx=5)
            self.lbl_stages[stage] = lbl_val

        # --- STATISTICI CACHE & TLB ---
        frame_stats = tk.LabelFrame(frame_right, text="Statistici Ierarhie Memorie & TLB", font=font_bold, padx=5,
                                    pady=5)
        frame_stats.pack(fill=tk.X, pady=(10, 0))

        self.lbl_tlb = tk.Label(frame_stats, text="TLB      -> Hits:  0 | Misses:  0 | Rate:   0.0%", font=font_main,
                                anchor="w")
        self.lbl_tlb.pack(fill=tk.X)
        self.lbl_icache = tk.Label(frame_stats, text="I-Cache  -> Hits:  0 | Misses:  0 | Rate:   0.0%", font=font_main,
                                   anchor="w")
        self.lbl_icache.pack(fill=tk.X)
        self.lbl_dcache = tk.Label(frame_stats, text="D-Cache  -> Hits:  0 | Misses:  0 | Rate:   0.0%", font=font_main,
                                   anchor="w")
        self.lbl_dcache.pack(fill=tk.X)

        # TABELA DE MARCAJ (HAZARDURI)
        frame_scoreboard = tk.LabelFrame(frame_right, text="Tabela de Marcaj (Biti Registri - HAZARD DETECTOR)",
                                         font=font_bold, padx=5, pady=5)
        frame_scoreboard.pack(fill=tk.X, pady=(10, 0))

        grid_frame = tk.Frame(frame_scoreboard)
        grid_frame.pack()

        self.reg_labels = {}
        for i in range(32):
            reg_name = f"R{i}"
            lbl = tk.Label(grid_frame, text=reg_name, width=5, font=("Consolas", 10), bg="#a5d6a7", borderwidth=1,
                           relief="solid")
            lbl.grid(row=i // 8, column=i % 8, padx=2, pady=2)
            self.reg_labels[reg_name] = lbl

        frame_logs = tk.LabelFrame(frame_right, text="Jurnal Evenimente", font=font_bold, padx=5, pady=5)
        frame_logs.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        self.text_logs = scrolledtext.ScrolledText(frame_logs, width=40, height=8, font=font_main, bg="#1e1e1e",
                                                   fg="#4CAF50")
        self.text_logs.pack(fill=tk.BOTH, expand=True)

    def load_code(self):
        raw_text = self.text_code.get("1.0", tk.END).strip()
        program = {}
        for line in raw_text.split('\n'):
            line = line.strip()
            if not line: continue
            try:
                addr_str, instr = line.split(':', 1)
                addr = int(addr_str.strip(), 16)
                program[addr] = instr.strip()
            except ValueError:
                messagebox.showerror("Eroare", f"Linie invalida: '{line}'. Format: 'Adresa: Instructiune'")
                return

        self.sim.load_program(program)
        self.update_ui(initial=True)
        self.log_message("--- Program incarcat! Sistem resetat. ---", color="#FFFFFF")

    def next_step(self):
        if not self.sim.memory:
            messagebox.showwarning("Atentie", "Incarca un program intai!")
            return
        self.sim.step()
        self.update_ui()

    def update_ui(self, initial=False):
        self.lbl_clock.config(text=f"Clock: {self.sim.clock}")
        self.lbl_pc.config(text=f"PC: {hex(self.sim.pc)}")

        # Update Pipeline
        for stage in ['IF', 'ID', 'EX', 'MEM', 'WB']:
            inst = self.sim.pipeline[stage]
            if inst:
                txt = f"({hex(inst.address)}) {inst.text}"
                bg_color = "#FFF59D"
            else:
                txt = "GOL (Bubble)"
                bg_color = "#E0E0E0"
            self.lbl_stages[stage].config(text=txt, bg=bg_color)

        # Update Tabela Marcaj
        busy_bits = self.sim.get_register_busy_bits()
        for reg, lbl in self.reg_labels.items():
            if busy_bits.get(reg) == 1:
                lbl.config(bg="#ef5350", fg="white")
            else:
                lbl.config(bg="#a5d6a7", fg="black")

                # Update Statistici Memorie
        self.lbl_tlb.config(text=self.sim.tlb.get_stats())
        self.lbl_icache.config(text=self.sim.i_cache.get_stats())
        self.lbl_dcache.config(text=self.sim.d_cache.get_stats())

        # Update Jurnal
        if not initial:
            self.log_message(f"\n[Ciclu {self.sim.clock}]", color="#00BFFF")
            for ev in self.sim.memory_events:
                self.log_message(f"  > {ev}", color="#E040FB")  # Memorie: Violet
            for ev in self.sim.hazard_events:
                self.log_message(f"  > {ev}", color="#FF5252")  # Hazard: Rosu
            for ev in self.sim.forwarding_events:
                self.log_message(f"  > {ev}", color="#FFD700")  # Bypass: Auriu

    def log_message(self, msg, color="#4CAF50"):
        self.text_logs.tag_config(color, foreground=color)
        self.text_logs.insert(tk.END, msg + "\n", color)
        self.text_logs.see(tk.END)