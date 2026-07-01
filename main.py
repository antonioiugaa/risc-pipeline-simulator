import tkinter as tk
from gui import SimulatorGUI

if __name__ == "__main__":
    root = tk.Tk()
    app = SimulatorGUI(root)
    root.mainloop()