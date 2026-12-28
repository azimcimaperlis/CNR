# shared transforms. Internal grid: E as labelled; Ni = south-sheet N labels (north-sheet labels are Ni-50)
K=2.7648; E0=-42235.0; N0=61045.0; E1=-41565.0; N1=60085.0
def E_of(x): return -42100+(x-460.4)/K
def N_north(y): return 61050-(y-267.52)/K
def N_south(y): return 60400-(y-478.0)/K
SEAM=60555.0
