import sys
from types import ModuleType
mock_modules=['qiskit']
class Dummy(ModuleType):
    def __getattr__(self,name):
        return Dummy(name)
for m in mock_modules:
    if m not in sys.modules:
        sys.modules[m]=Dummy(m)
