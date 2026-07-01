import random


class TLB:
    def __init__(self, size=4):
        self.size = size
        self.entries = {}  # Mapare Virtual Page Number (VPN) -> Physical Page Number (PPN)
        self.hits = 0
        self.misses = 0

    def translate(self, v_addr):
        # Simulare abstractă: adresa virtuală e împărțită în Page Number și Offset
        vpn = v_addr >> 4
        offset = v_addr & 0x0F

        if vpn in self.entries:
            self.hits += 1
            return True, (self.entries[vpn] << 4) | offset
        else:
            self.misses += 1
            ppn = random.randint(0, 15)  # Alocăm o pagină fizică random
            if len(self.entries) >= self.size:
                # Algoritm de înlocuire Random
                del self.entries[random.choice(list(self.entries.keys()))]
            self.entries[vpn] = ppn
            return False, (ppn << 4) | offset

    def get_stats(self):
        total = self.hits + self.misses
        rate = (self.hits / total * 100) if total > 0 else 0
        return f"TLB      -> Hits: {self.hits:2} | Misses: {self.misses:2} | Rate: {rate:5.1f}%"


class Cache:
    def __init__(self, name, size=4):
        self.name = name
        self.size = size
        self.lines = {}  # Adresa fizică a blocului -> Status
        self.hits = 0
        self.misses = 0

    def access(self, p_addr):
        # Simulare cache set-associative abstract
        block_addr = p_addr >> 2

        if block_addr in self.lines:
            self.hits += 1
            return True
        else:
            self.misses += 1
            if len(self.lines) >= self.size:
                # Algoritm de înlocuire Random
                del self.lines[random.choice(list(self.lines.keys()))]
            self.lines[block_addr] = True
            return False

    def get_stats(self):
        total = self.hits + self.misses
        rate = (self.hits / total * 100) if total > 0 else 0
        return f"{self.name.ljust(8)} -> Hits: {self.hits:2} | Misses: {self.misses:2} | Rate: {rate:5.1f}%"