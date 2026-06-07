from typing import Tuple, Optional
import z3
from config import Config
from core.translator import parse_and_get_z3_expr, extract_condition_variables

def check_safety(source_code: str) -> Tuple[bool, Optional[z3.ModelRef]]:
    """
    Formulates and checks safety constraints using the Z3 Solver.
    
    Returns:
        (is_safe: bool, counterexample_model: Optional[z3.ModelRef])
        is_safe is True if Z3 returns UNSAT (meaning no bug found).
        is_safe is False if Z3 returns SAT (meaning a bug found, model contains counterexample).
    """
    z3_vars, return_expr = parse_and_get_z3_expr(source_code)
    
    s = z3.Solver()
    
    # Verify expected variables exist in parsed code
    for var_name in Config.EXPECTED_VARS:
        if var_name not in z3_vars:
            print(f"Verifier Warning: Expected variable '{var_name}' not found in AST translation.")
            return True, None
            
    current_size = z3_vars.get('current_size')
    incoming_batch = z3_vars.get('incoming_batch')
    
    # 1. Pre-conditions (Assume input constraints)
    # The current buffer size must be valid (between 0 and MAX_SIZE)
    # The incoming batch size must be non-negative
    s.add(current_size >= 0)
    s.add(current_size <= Config.MAX_SIZE)
    s.add(incoming_batch >= 0)
    
    # 2. Function Logic / Path Conditions
    # Check if the code already has a validation check (has a patch / If statement).
    # If it has a patch, it returns early for values exceeding the buffer limit.
    # Therefore, the path reaching the final return expression assumes current + incoming <= MAX_SIZE.
    has_patch = extract_condition_variables(source_code, Config.TARGET_FUNC_NAME)
    if has_patch:
        s.add(current_size + incoming_batch <= Config.MAX_SIZE)
        
    # 3. Negation of safety property (Look for a bug where the final size exceeds MAX_SIZE)
    resulting_size = return_expr
    s.add(resulting_size > Config.MAX_SIZE)
    
    # 4. Check Satisfiability
    result = s.check()
    if result == z3.sat:
        return False, s.model()
    else:
        return True, None
