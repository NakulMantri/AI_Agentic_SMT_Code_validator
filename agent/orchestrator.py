import os
import time
import inspect
import importlib
from config import Config
from core.verifier import check_safety
from agent.self_healing import apply_patch

def log_message(message: str, to_console: bool = True):
    """Logs a message both to console and the run_log.txt file."""
    if to_console:
        print(message)
    os.makedirs(os.path.dirname(Config.LOG_FILE), exist_ok=True)
    with open(Config.LOG_FILE, "a") as f:
        f.write(message + "\n")

def run_agentic_loop():
    # Clear previous logs
    if os.path.exists(Config.LOG_FILE):
        os.remove(Config.LOG_FILE)
        
    log_message("=== AI-Agentic SMT Code Validator ===")
    log_message(f"Starting self-healing loop for target: {Config.TARGET_MODULE}.{Config.TARGET_FUNC_NAME}")
    
    iteration = 1
    
    try:
        # Dynamically import the target module
        target_module = importlib.import_module(Config.TARGET_MODULE)
    except ModuleNotFoundError as e:
        log_message(f"Error: Could not import target module '{Config.TARGET_MODULE}'. Details: {e}")
        return

    while True:
        log_message(f"\n--- Iteration {iteration} ---")
        
        # Reload target module to pick up any patches
        importlib.reload(target_module)
        
        try:
            target_func = getattr(target_module, Config.TARGET_FUNC_NAME)
            source = inspect.getsource(target_func)
        except AttributeError:
            log_message(f"Error: Function '{Config.TARGET_FUNC_NAME}' not found in module '{Config.TARGET_MODULE}'.")
            break
            
        log_message("Current Source Code:")
        log_message(source.strip())
        
        log_message("\nAgent: Translating to Z3 and running solver...")
        is_safe, model = check_safety(source)
        
        if is_safe:
            log_message("\n✅ Verification SUCCESS! Z3 returned UNSAT.")
            log_message("The code is mathematically proven to satisfy the safety constraint.")
            break
        else:
            log_message("\n❌ Verification FAILED! Z3 returned SAT.")
            log_message(f"Bug found! Counterexample Model: {model}")
            log_message("Agent: Initiating self-healing protocol...")
            
            patched = apply_patch(Config.TARGET_FILE, Config.MAX_SIZE)
            if not patched:
                log_message("Error: Self-healing patch could not be applied. Aborting loop.")
                break
                
            iteration += 1
            time.sleep(1)
            
    log_message("\n=== Self-Healing Run Complete ===")
