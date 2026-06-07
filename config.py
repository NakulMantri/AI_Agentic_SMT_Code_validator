import os

class Config:
    # Directory paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    TARGETS_DIR = os.path.join(BASE_DIR, "targets")
    RESULTS_DIR = os.path.join(BASE_DIR, "results")
    
    # Target file and function configuration
    TARGET_MODULE = "targets.buffer_target"
    TARGET_FILE = os.path.join(TARGETS_DIR, "buffer_target.py")
    TARGET_FUNC_NAME = "add_to_buffer"
    
    # Safety property configuration
    MAX_SIZE = 100
    
    # Expected variables in AST
    EXPECTED_VARS = ["current_size", "incoming_batch"]
    
    # Log configuration
    LOG_FILE = os.path.join(RESULTS_DIR, "run_log.txt")
