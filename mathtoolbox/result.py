"""Common result object returned by every numerical method."""
from dataclasses import dataclass, field


@dataclass
class Result:
    method: str
    value: object = None          # final answer (number, vector, list ...)
    table: list = field(default_factory=list)     # list of dicts -> iteration table
    steps: list = field(default_factory=list)     # text explanation lines
    warnings: list = field(default_factory=list)
    converged: bool = True
    iterations: int = 0
    error_estimate: float = None
    extra: dict = field(default_factory=dict)     # anything else (plots data ...)

    def table_df(self):
        import pandas as pd
        return pd.DataFrame(self.table)

    def __repr__(self):
        return f"Result({self.method}: value={self.value}, iterations={self.iterations})"
