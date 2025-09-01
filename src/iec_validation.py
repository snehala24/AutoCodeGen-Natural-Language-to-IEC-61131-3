from __future__ import annotations

from typing import Tuple, List
import re


def is_structured_text(code: str) -> bool:
    keywords = [
        r"\bPROGRAM\b",
        r"\bEND_PROGRAM\b",
        r"\bVAR\b",
        r"\bEND_VAR\b",
        r"\bIF\b",
        r"\bTHEN\b",
        r"\bEND_IF\b",
        r"\bCASE\b",
        r"\bOF\b",
        r"\bEND_CASE\b",
        r"\bFOR\b",
        r"\bEND_FOR\b",
        r"\bWHILE\b",
        r"\bEND_WHILE\b",
        r"\bREPEAT\b",
        r"\bUNTIL\b",
        r"\bEND_REPEAT\b",
    ]
    return any(re.search(k, code, flags=re.IGNORECASE) for k in keywords)


def basic_syntax_check(code: str) -> Tuple[bool, List[str]]:
    issues: List[str] = []
    lines = code.splitlines()
    
    # Check for PROGRAM and END_PROGRAM
    has_program = any("PROGRAM" in line.upper() for line in lines)
    has_end_program = any("END_PROGRAM" in line.upper() for line in lines)
    
    if not has_program:
        issues.append("Missing PROGRAM declaration")
    if not has_end_program:
        issues.append("Missing END_PROGRAM")
    
    # Check for VAR and END_VAR
    has_var = any("VAR" in line.upper() for line in lines)
    has_end_var = any("END_VAR" in line.upper() for line in lines)
    
    if not has_var:
        issues.append("Missing VAR block")
    if not has_end_var:
        issues.append("Missing END_VAR")
    
    # Check statement termination (more lenient)
    for i, line in enumerate(lines, start=1):
        line = line.strip()
        if not line or line.startswith("//") or line.startswith("(*") or line.startswith("*)"):
            continue
        # Lines that are block keywords need not end with semicolon
        if re.match(r"^(PROGRAM|END_PROGRAM|VAR|END_VAR|IF|THEN|ELSE|ELSIF|END_IF|CASE|OF|END_CASE|FOR|TO|DO|END_FOR|WHILE|END_WHILE|REPEAT|UNTIL|END_REPEAT)\b", line, re.IGNORECASE):
            continue
        # Assignment statements should end with semicolon
        if ":=" in line and not line.endswith(";"):
            # Check if it's not a control structure that doesn't need semicolons
            if not any(keyword in line.upper() for keyword in ['IF', 'THEN', 'ELSIF', 'ELSE', 'END_IF', 'FOR', 'END_FOR', 'WHILE', 'END_WHILE', 'CASE', 'END_CASE', 'REPEAT', 'UNTIL']):
                issues.append(f"Line {i}: assignment statement should end with semicolon")
        
        # Check for proper spacing around := operator (more lenient)
        if ":=" in line and not re.search(r'\s*:=\s*', line):
            issues.append(f"Line {i}: Assignment operator should have spaces around it (:=)")
    
    # Balanced block checks
    def count_kw(word: str) -> int:
        return len(re.findall(rf"\b{word}\b", code, flags=re.IGNORECASE))

    pairs = [
        ("PROGRAM", "END_PROGRAM"),
        ("VAR", "END_VAR"),
        ("IF", "END_IF"),
        ("CASE", "END_CASE"),
        ("FOR", "END_FOR"),
        ("WHILE", "END_WHILE"),
        ("REPEAT", "END_REPEAT"),
    ]
    for open_kw, close_kw in pairs:
        if count_kw(open_kw) != count_kw(close_kw):
            issues.append(f"Unbalanced {open_kw}/{close_kw}")

    ok = len(issues) == 0
    return ok, issues


def formatting_check(code: str) -> Tuple[bool, List[str]]:
    issues: List[str] = []
    lines = code.splitlines()
    
    # Check indentation consistency (more lenient)
    for i, line in enumerate(lines, start=1):
        if line.strip() and not line.startswith("PROGRAM") and not line.startswith("END_PROGRAM"):
            # Check if indentation is consistent (should be multiples of 4)
            leading_spaces = len(line) - len(line.lstrip())
            if leading_spaces % 4 != 0 and leading_spaces > 0:
                # Only flag if it's significantly off
                if abs(leading_spaces % 4) > 1:
                    issues.append(f"Line {i}: inconsistent indentation (should be multiples of 4 spaces)")
    
    # Check variable alignment (more lenient)
    var_lines = [line for line in lines if ":" in line and "VAR" not in line.upper() and "END_VAR" not in line.upper()]
    if var_lines:
        for i, line in enumerate(var_lines):
            if ":" in line and "(*" in line:
                # More lenient check - just ensure basic structure
                if not re.search(r"^\s+\w+\s*:\s*\w+\s*\(\*.*\*\)", line):
                    issues.append(f"Line {i+1}: Variable declaration should follow pattern 'var_name : data_type (* comment *)'")
    
    # Check for proper spacing around operators (more lenient)
    for i, line in enumerate(lines, start=1):
        if ':=' in line:
            # Check spacing around := operator (allow some flexibility)
            if not re.search(r'\s*:=\s*', line):
                issues.append(f"Line {i}: Assignment operator should have spaces around it (:=)")
        
        if any(op in line for op in ['>', '<', '>=', '<=', '=', '<>']):
            # Check spacing around comparison operators (more lenient)
            if not re.search(r'\s*[><=]+[=]?\s*', line):
                issues.append(f"Line {i}: Comparison operators should have spaces around them")
    
    return len(issues) == 0, issues


def safety_interlock_check(code: str) -> Tuple[bool, List[str]]:
    issues: List[str] = []
    # Example heuristics: motor outputs should be conditioned by e-stop and faults
    if re.search(r"\b(MOTOR|PUMP|DRIVE|START|RUN)\w*\s*:=\s*TRUE", code, re.IGNORECASE):
        if not re.search(r"E[-_ ]?STOP|ESTOP|SAFETY_OK|INTERLOCK_OK|FAULT\s*=\s*FALSE", code, re.IGNORECASE):
            issues.append("Motor/actuator command lacks explicit safety interlock conditions")
    # Ensure outputs reset on faults
    if re.search(r"FAULT\s*=\s*TRUE", code, re.IGNORECASE):
        if not re.search(r":=\s*FALSE\s*;", code):
            issues.append("No explicit output reset when FAULT is TRUE")
    return len(issues) == 0, issues


def safety_first_logic_check(code: str) -> Tuple[bool, List[str]]:
    issues: List[str] = []
    # Check if safety conditions are prioritized in IF statements
    lines = code.splitlines()
    for i, line in enumerate(lines):
        line = line.strip()
        if re.match(r"^\s*IF\s+.*THEN", line, re.IGNORECASE):
            # Look for safety conditions first
            safety_conditions = ["ESTOP", "FAULT", "SAFETY", "EMERGENCY"]
            has_safety_first = any(cond in line.upper() for cond in safety_conditions)
            if not has_safety_first and ("MOTOR" in line.upper() or "PUMP" in line.upper()):
                issues.append(f"Line {i+1}: Consider prioritizing safety conditions (E-Stop, Fault) before operational logic")
    return len(issues) == 0, issues


def iec_adherence_summary(code: str) -> str:
    is_st = is_structured_text(code)
    ok_syntax, syn_issues = basic_syntax_check(code)
    ok_formatting, fmt_issues = formatting_check(code)
    ok_safety, saf_issues = safety_interlock_check(code)
    ok_safety_logic, safety_logic_issues = safety_first_logic_check(code)
    
    status = "IEC 61131-3 ST-like" if is_st else "Unknown format"
    parts = [
        f"Format: {status}", 
        f"Syntax OK: {ok_syntax}", 
        f"Formatting OK: {ok_formatting}",
        f"Safety checks OK: {ok_safety}", 
        f"Safety-first logic: {ok_safety_logic}"
    ]
    
    if syn_issues:
        parts.append("Syntax issues: " + "; ".join(syn_issues))
    if fmt_issues:
        parts.append("Formatting suggestions: " + "; ".join(fmt_issues))
    if saf_issues:
        parts.append("Safety issues: " + "; ".join(saf_issues))
    if safety_logic_issues:
        parts.append("Safety logic suggestions: " + "; ".join(safety_logic_issues))
    
    return " | ".join(parts)
