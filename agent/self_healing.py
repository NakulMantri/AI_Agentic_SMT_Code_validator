import os
from config import Config

def apply_patch(filepath: str, max_size: int) -> bool:
    """
    Synthesizes and inserts a safety guard condition into the target function.
    
    Returns:
        True if the patch was successfully applied, False otherwise.
    """
    print("Agent: Analyzing counterexample...")
    print(f"Agent: Synthesizing patch to reject when current_size + incoming_batch > {max_size}")
    
    if not os.path.exists(filepath):
        print(f"Agent Error: Target file {filepath} does not exist.")
        return False
        
    try:
        with open(filepath, 'r') as f:
            lines = f.readlines()
            
        patched = False
        for i, line in enumerate(lines):
            if line.strip().startswith('def add_to_buffer'):
                # Determine original indentation or use standard 4 spaces
                indent = "    "
                fix = f"{indent}if current_size + incoming_batch > {max_size}:\n{indent}    return 'reject'\n"
                lines.insert(i + 1, fix)
                patched = True
                break
                
        if patched:
            with open(filepath, 'w') as f:
                f.writelines(lines)
            print(f"Agent: Patch successfully applied to {filepath}")
            return True
        else:
            print("Agent Error: Could not find target function definition to patch.")
            return False
            
    except Exception as e:
        print(f"Agent Error: Exception occurred during patching: {e}")
        return False
