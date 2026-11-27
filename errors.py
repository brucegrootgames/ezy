class EzyError(Exception):
    def __init__(self, message, line=None, hint=None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.hint = hint

    def friendly(self):
        """Return the multi-line, beginner-friendly text for this error."""
        where = f" on line {self.line}" if self.line is not None else ""
        out = [f"Oops! Something went wrong{where}.", f"  {self.message}"]
        if self.hint:
            out.append(f"  Hint: {self.hint}")
        return "\n".join(out)
