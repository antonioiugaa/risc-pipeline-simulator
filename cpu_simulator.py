from instruction import Instruction
from memory_hierarchy import TLB, Cache


class RISCPipelineSimulator:
    def __init__(self):
        self.tlb = TLB(size=4)
        self.i_cache = Cache("I-Cache", size=4)
        self.d_cache = Cache("D-Cache", size=4)
        self.reset()

    def reset(self):
        self.memory = {}
        self.registers = {f"R{i}": 0 for i in range(32)}
        self.pc = 0x100
        self.clock = 0
        self.pipeline = {'IF': None, 'ID': None, 'EX': None, 'MEM': None, 'WB': None}
        self.forwarding_events = []
        self.hazard_events = []
        self.memory_events = []

        # Reset statistici memorie
        self.tlb.__init__()
        self.i_cache.__init__("I-Cache")
        self.d_cache.__init__("D-Cache")

    def load_program(self, program_dict):
        self.reset()
        for addr, text in program_dict.items():
            self.memory[addr] = Instruction(addr, text)

    def get_register_busy_bits(self):
        busy_bits = {f"R{i}": 0 for i in range(32)}
        for stage in ['EX', 'MEM']:
            inst = self.pipeline[stage]
            if inst and inst.dest:
                busy_bits[inst.dest] = 1
        return busy_bits

    def step(self):
        self.clock += 1
        self.forwarding_events.clear()
        self.hazard_events.clear()
        self.memory_events.clear()
        busy_bits = self.get_register_busy_bits()

        # WB
        inst_wb = self.pipeline['WB']

        # MEM
        self.pipeline['WB'] = self.pipeline['MEM']
        inst_mem = self.pipeline['MEM']

        # Extensia 2: Acces Memorie de Date (D-Cache)
        if inst_mem and inst_mem.opcode in ['LOAD', 'STORE']:
            # Simulare adresă virtuală generică pentru test
            v_addr_data = 0x200 + self.clock
            tlb_hit, p_addr_data = self.tlb.translate(v_addr_data)
            dc_hit = self.d_cache.access(p_addr_data)

            tlb_str = "HIT " if tlb_hit else "MISS"
            dc_str = "HIT " if dc_hit else "MISS"
            self.memory_events.append(f"[MEM] TLB {tlb_str} | D-Cache {dc_str} ptr acces Date")

        # EX
        inst_ex = self.pipeline['EX']
        self.pipeline['MEM'] = inst_ex

        # ID
        inst_id = self.pipeline['ID']
        stall = False

        if inst_id:
            hazard_detected = False
            problematic_reg = None

            for src in inst_id.sources:
                if busy_bits[src] == 1:
                    hazard_detected = True
                    problematic_reg = src
                    break

            if hazard_detected:
                can_forward = False
                if self.pipeline['EX'] and self.pipeline['EX'].dest == problematic_reg and self.pipeline[
                    'EX'].opcode != 'LOAD':
                    can_forward = True
                    self.forwarding_events.append(f"[FORWARD EX->EX] Pt {problematic_reg}.")

                if not can_forward and self.pipeline['MEM'] and self.pipeline['MEM'].dest == problematic_reg:
                    can_forward = True
                    self.forwarding_events.append(f"[FORWARD MEM->EX] Pt {problematic_reg}.")

                if can_forward:
                    self.hazard_events.append(f"[EVITAT] Hazard pe {problematic_reg} rezolvat (Forward).")
                else:
                    stall = True
                    self.hazard_events.append(f"[STALL] Load-Use Hazard pe {problematic_reg}. Bula in EX.")

            if not stall and inst_id.opcode == 'JMP':
                self.hazard_events.append(f"[CONTROL] JMP! Flush IF si salt la {hex(inst_id.imm)}.")
                self.pc = inst_id.imm
                self.pipeline['EX'] = inst_id
                self.pipeline['ID'] = None
                self.pipeline['IF'] = None
                return

        if stall:
            self.pipeline['EX'] = None
        else:
            self.pipeline['EX'] = inst_id
            self.pipeline['ID'] = self.pipeline['IF']

            # IF (Instruction Fetch) & I-Cache / TLB
            if self.pc in self.memory:
                # Extensii 2 & 3: Acces TLB si Cache de Instructiuni
                tlb_hit, p_addr_inst = self.tlb.translate(self.pc)
                ic_hit = self.i_cache.access(p_addr_inst)

                tlb_str = "HIT " if tlb_hit else "MISS"
                ic_str = "HIT " if ic_hit else "MISS"
                self.memory_events.append(f"[FETCH] TLB {tlb_str} | I-Cache {ic_str} ptr PC {hex(self.pc)}")

                self.pipeline['IF'] = self.memory[self.pc]
                self.pc += 4
            else:
                self.pipeline['IF'] = None