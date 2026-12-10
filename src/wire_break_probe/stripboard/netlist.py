# Schematic netlist: part -> nets of its pins (order irrelevant). Pads are one-pin off-board connections.
MAIN = {
 # power
 'D1': ['V9','VIN'], 'C1': ['VIN','GND'], 'U3': ['V5','GND','VIN'], 'C2': ['V5','GND'],
 'R1': ['V5','V5R'], 'C3': ['V5R','GND'],
 # injector
 'U1': ['OSCIN','OSCOUT','OSCOUT','BUF','BUF','DRV','GND','NC','GND','PZB','VCOOUT','NC','GND','V5'],
 'R2': ['OSCIN','OSCOUT'], 'R3': ['OSCOUT','XR'], 'X1': ['XR','OSCIN'], 'C4': ['OSCIN','GND'], 'C5': ['XR','GND'],
 'R4': ['DRV','INJ1'], 'C6': ['INJ1','INJ'], 'C18': ['V5','GND'],
 # receiver
 'C8': ['SIG','B2'], 'R8': ['V5R','B2'], 'R9': ['B2','GND'], 'Q2': ['C2N','B2','E2'],
 'R10': ['E2','E2B'], 'R11': ['E2B','GND'], 'C9': ['E2B','GND'],
 'L1': ['V5R','C2N'], 'C10': ['V5R','C2N'], 'R12': ['V5R','C2N'], 'C11': ['C2N','POT1'],
 'C12': ['POT2','B3'], 'R13': ['V5R','B3'], 'R14': ['B3','GND'], 'Q3': ['C3N','B3','E3'],
 'R15': ['E3','E3B'], 'R16': ['E3B','GND'], 'C13': ['E3B','GND'],
 'L2': ['V5R','C3N'], 'C14': ['V5R','C3N'], 'R17': ['V5R','C3N'],
 'C15': ['C3N','DA'], 'D4': ['GND','DA'], 'D5': ['DA','DET'], 'C16': ['DET','GND'], 'R18': ['DET','GND'],
 # indicator
 'R19': ['DET','DB'], 'D6': ['DB','V5'],
 'U2': ['CMP','DB','TH','GND','DB','BO','BO','V5'],
 'R20': ['V5','VT1'], 'VR2': ['VT1','TH','VT3'], 'R21': ['VT3','GND'], 'R22': ['TH','CMP'],
 'R23': ['V5','LEDA'], 'R24': ['BO','VI'], 'R25': ['VI','V5'], 'R26': ['VI','GND'],
 'U4': ['NC','NC','GND','VCOOUT','CMP','C1A','C1B','GND','VI','NC','R1N','NC','NC','GND','NC','V5'],
 'C17': ['C1A','C1B'], 'R27': ['R1N','GND'], 'C19': ['V5','GND'], 'C20': ['V5','GND'],
 # off-board pads
 'P_V9': ['V9'], 'P_BATN': ['GND'], 'P_INJ': ['INJ'], 'P_CLIP': ['GND'],
 'P_SIG': ['SIG'], 'P_PV': ['V5R'], 'P_PG': ['GND'],
 'P_POT1': ['POT1'], 'P_POT2': ['POT2'], 'P_POTG': ['GND'],
 'P_LEDA': ['LEDA'], 'P_LEDK': ['CMP'], 'P_PZA': ['VCOOUT'], 'P_PZB': ['PZB'],
}
PEN = {
 'Q1': ['V5R','S','G'], 'R5': ['TIP','G'], 'R6': ['G','GND'], 'D2': ['G','GND'], 'D3': ['GND','G'],
 'R7': ['S','GND'], 'C7': ['V5R','GND'],
 'P_TIP': ['TIP'], 'P_V': ['V5R'], 'P_S': ['S'], 'P_G': ['GND'],
}
