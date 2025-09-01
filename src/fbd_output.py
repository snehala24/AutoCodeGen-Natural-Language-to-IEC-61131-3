from __future__ import annotations

from typing import List, Dict


class FbdBlock:
    def __init__(self, block_type: str, name: str, inputs: Dict[str, str], outputs: Dict[str, str]):
        self.block_type = block_type
        self.name = name
        self.inputs = inputs
        self.outputs = outputs

    def to_text(self) -> str:
        in_str = ", ".join(f"{k}={v}" for k, v in self.inputs.items())
        out_str = ", ".join(f"{k}->{v}" for k, v in self.outputs.items())
        return f"[{self.block_type} {self.name} | {in_str} | {out_str}]"


class FbdDiagram:
    def __init__(self, blocks: List[FbdBlock], connections: List[tuple[str, str]]):
        self.blocks = blocks
        self.connections = connections  # list of (from, to) names

    def to_ascii(self) -> str:
        lines = [b.to_text() for b in self.blocks]
        for src, dst in self.connections:
            lines.append(f"{src} --> {dst}")
        return "\n".join(lines)


# Helper to emit a simple tank filling with interlock FBD

def tank_filling_example() -> FbdDiagram:
    level_ok = FbdBlock("CMP", "LevelBelowHigh", {"LT": "TankLevel", "SETPOINT": "HighLevel"}, {"Q": "LevelOK"})
    interlock = FbdBlock(
        "AND",
        "SafetyInterlock",
        {"E_STOP_OK": "NotEStop", "NO_FAULT": "NotFault", "LEVEL_OK": "LevelOK"},
        {"Q": "InterlockOK"},
    )
    valve_cmd = FbdBlock("COIL", "FillValve", {"EN": "InterlockOK"}, {"Q": "ValveOpen"})
    return FbdDiagram([level_ok, interlock, valve_cmd], [("LevelBelowHigh.Q", "SafetyInterlock.LEVEL_OK"), ("SafetyInterlock.Q", "FillValve.EN")])
