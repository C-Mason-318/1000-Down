# input_nulls.py
class _NullJoystick:
    def get_axis(self, i): return 0.0
    def get_button(self, i): return False
    def get_numaxes(self): return 0
    def get_numbuttons(self): return 0
    def get_hat(self, i): return (0, 0)

NULL_JS = _NullJoystick()