# AI-Agentic SMT Code Validator

An agentic, closed-loop program verification and self-healing system built with Python, AST translation, and the **Microsoft Z3 Theorem Prover**.

---

## 📖 Overview
This system mathematically proves that a given piece of Python code satisfies specific safety constraints (e.g., buffer limit bounds). It uses a formal methods backend to check for bugs and an agentic self-healing protocol to automatically patch code when vulnerabilities are discovered.

### Key Components
1. **AST to SMT Translator (`core/translator.py`)**: Parses Python Abstract Syntax Tree (AST) nodes, extracts variables, and compiles equations into SMT-LIB constraints.
2. **Safety Verifier (`core/verifier.py`)**: Asserts pre-conditions, path constraints, and the negated safety properties. Feeds them to Z3 to search for counterexamples.
3. **Self-Healing Agent (`agent/self_healing.py`)**: Analyzes the model returned by the solver, synthesizes a corrective code check, and patches the target source file.
4. **Orchestrator (`agent/orchestrator.py`)**: Coordinates the iterative verification-and-patch loop.

---

## 📐 Architecture

Below is the workflow showing the closed-loop verification process:

```mermaid
graph TD
    A[Start Verification Loop] --> B[Load/Reload target.py Source Code]
    B --> C[Translate Python AST to Z3 Expressions]
    C --> D[Assert Preconditions & Safety Properties]
    D --> E{Z3 Solver.check}
    E -- SAT (Bug Found) --> F[Generate Counterexample Model]
    F --> G[Self-Healing Agent Synthesizes Patch]
    G --> H[Inject Patch into target.py]
    H --> B
    E -- UNSAT (Verified Safe) --> I[Verification SUCCESS]
    I --> J[Terminate Loop]
```

---

## ⚙️ Setup and Installation

### Prerequisites
- Python 3.8+ installed on your system.

### Installation Steps
1. **Clone the repository** (if not already done) and enter the directory:
   ```bash
   cd AI-Agentic-SMT-main
   ```

2. **Initialize a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 Usage

To run the agentic self-healing verification:
```bash
python main.py
```

To modify target configurations (like changing the buffer limit or variable targets), edit the `config.py` file:
```python
class Config:
    # Target configurations
    TARGET_MODULE = "targets.buffer_target"
    TARGET_FILE = os.path.join(TARGETS_DIR, "buffer_target.py")
    TARGET_FUNC_NAME = "add_to_buffer"
    
    # Safety constraint limits
    MAX_SIZE = 100
```

---

## 📊 Results

When running `main.py` against a buggy implementation of `targets/buffer_target.py`:

### Buggy Input Code (`targets/buffer_target.py`)
```python
def add_to_buffer(current_size, incoming_batch):
    return current_size + incoming_batch
```

### Self-Healing Run Output Trace
```
=== AI-Agentic SMT Code Validator ===
Starting self-healing loop for target: targets.buffer_target.add_to_buffer

--- Iteration 1 ---
Current Source Code:
def add_to_buffer(current_size, incoming_batch):
    return current_size + incoming_batch

Agent: Translating to Z3 and running solver...

❌ Verification FAILED! Z3 returned SAT.
Bug found! Counterexample Model: [current_size = 0, incoming_batch = 101]
Agent: Initiating self-healing protocol...
Agent: Analyzing counterexample...
Agent: Synthesizing patch to reject when current_size + incoming_batch > 100
Agent: Patch successfully applied to targets/buffer_target.py

--- Iteration 2 ---
Current Source Code:
def add_to_buffer(current_size, incoming_batch):
    if current_size + incoming_batch > 100:
        return 'reject'
    return current_size + incoming_batch

Agent: Translating to Z3 and running solver...

✅ Verification SUCCESS! Z3 returned UNSAT.
The code is mathematically proven to satisfy the safety constraint.

=== Self-Healing Run Complete ===
```

All run traces and counterexample models are logged in `results/run_log.txt`.
