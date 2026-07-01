import re

class Instruction:
    def __init__(self, address, text):
        self.address = address
        self.text = text.strip()
        parts = re.split(r'[\s,]+', self.text)
        self.opcode = parts[0].upper()
        
        regs = re.findall(r'R\d+', self.text.upper())
        self.dest = None
        self.sources = []
        self.imm = None
        
        if self.opcode in ['ADD', 'SUB']:
            if len(regs) >= 1: self.dest = regs[0]
            if len(regs) >= 2: self.sources.append(regs[1])
            if len(regs) >= 3: self.sources.append(regs[2])
        elif self.opcode == 'LOAD':
            if len(regs) >= 1: self.dest = regs[0]
            if len(regs) >= 2: self.sources.append(regs[1])
        elif self.opcode == 'STORE':
            if len(regs) >= 1: self.sources.append(regs[0]) 
            if len(regs) >= 2: self.sources.append(regs[1])
        elif self.opcode == 'JMP':
            match = re.search(r'(0x[0-9A-Fa-f]+|\d+)', self.text)
            if match:
                self.imm = int(match.group(1), 16) if '0x' in match.group(1) else int(match.group(1))

    def __str__(self):
        return f"{hex(self.address)}: {self.text}"