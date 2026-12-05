"""Build Black Apocriton using the reusable solid noir apparel kit."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from black_mech_builders import BUILDERS
if __name__=="__main__": BUILDERS["apocriton"]()
