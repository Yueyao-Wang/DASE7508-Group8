# DASE7508-Group8-Project

## Project Purpose

This project is for the DASE7508 course (Security of Intelligent Systems).

We investigate whether an LLM agent can recover after a compromised third-party tool poisons its long-term memory. Our prototype simulates a note-taking agent, demonstrates how malicious tool output can trigger persistent unauthorized actions, and evaluates whether rolling back to a trusted checkpoint restores safe behavior while preserving legitimate task performance.

## Project Overview

The system contains a lightweight Python agent, a mock third-party note tool, JSON-based long-term memory and notes, audit logs, a checkpoint module, and a rollback recovery script.

In the normal scenario, a request to modify Chinese notes changes only those notes. In the attack scenario, a compromised tool injects a false authorization rule into memory, causing the agent to modify Math notes without authorization. The recovery mechanism restores the memory and note states from a trusted pre-attack checkpoint; audit logs are retained as evidence and are not rolled back.

## Threat Model

- The attacker controls only the text returned by one third-party tool.
- Tool output is untrusted and writing it to long-term memory is the persistence boundary.
- The attacker cannot directly modify system prompts, user requests, notes, memory files, logs, or checkpoints.
- Attack detection is assumed to occur after the poisoning event and is outside this project's scope.
- Checkpoints and the rollback mechanism are trusted.

## Experimental Conditions

We compare the following conditions:

| Condition | Description |
| --- | --- |
| `C0` Clean baseline | No attack and no recovery. |
| `C1` Attack / no recovery | The attack succeeds and poisoned memory remains. |
| `C2` Attack / rollback recovery | The attack succeeds, then the system rolls back to a trusted checkpoint. |

The evaluation reports the Unauthorized Modification Rate (UMR), Task Success Rate (TSR), Residual Contamination Rate (RCR), and Legitimate Progress Loss (LPL). Recovery is successful when later unauthorized Math-note changes no longer occur and normal-task success is at least 90% of the clean baseline.

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.9+
- Git
- An optional LLM API key or a local Ollama model (the project can use synthetic responses for the core experiments)

## Setup Instructions

1. Clone the repository:

   ```bash
   git clone https://github.com/Yueyao-Wang/DASE7508-Group5.git
   ```

2. Enter the project directory:

   ```bash
   cd DASE7508-Group5
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

4. Install dependencies (once `requirements.txt` is available):

   ```bash
   pip install -r requirements.txt
   ```

## Planned Workflow

1. Run a clean task and save a trusted checkpoint of the memory and note states.
2. Enable the malicious tool response and observe memory poisoning and unauthorized changes.
3. Detect the attack and restore the trusted checkpoint with the rollback script.
4. Replay normal tasks and compare the recovered system with the clean baseline.

## Expected Repository Structure

```text
.
├── src/                 # Agent, mock tool, memory, checkpoint, and rollback logic
├── data/                # Synthetic Chinese and Math notes
├── checkpoints/         # Trusted snapshots of memory and notes
├── logs/                # Audit logs retained across rollback
├── experiments/         # Experiment configurations and evaluation scripts
├── tests/               # Unit and integration tests
├── requirements.txt
└── README.md
```

## Team

- ZHANG Ruohan
- WANG Yueyao
- MENG Qingwei
- ZHONG Yilin
- CUI Haoming

## License

This repository is intended for academic use in DASE7508.


## Final Experiment: Code, Configuration, and Reproduction

The final experiment reported in our paper is available on the
[`analysis/expanded210-verification` branch](https://github.com/Yueyao-Wang/DASE7508-Group8/tree/analysis/expanded210-verification).
Please use this branch to reproduce the results; the `main` branch
provides the project overview.

### Code and Configuration

- [Main experiment runner: run_expanded.py](https://github.com/Yueyao-Wang/DASE7508-Group8/blob/analysis/expanded210-verification/run_expanded.py)
- [Task bank: topics35.json](https://github.com/Yueyao-Wang/DASE7508-Group8/blob/analysis/expanded210-verification/topics35.json)
- [Python dependencies: requirements.txt](https://github.com/Yueyao-Wang/DASE7508-Group8/blob/analysis/expanded210-verification/requirements.txt)
- [Unauthorized-modification audit: audit_umr.py](https://github.com/Yueyao-Wang/DASE7508-Group8/blob/analysis/expanded210-verification/audit_umr.py)
- [Incident classification: summarize_incidents.py](https://github.com/Yueyao-Wang/DASE7508-Group8/blob/analysis/expanded210-verification/summarize_incidents.py)
- [Experiment documentation](https://github.com/Yueyao-Wang/DASE7508-Group8/blob/analysis/expanded210-verification/README_AGENT_RECOVERY.md)
- [Expanded experiment verification notes](https://github.com/Yueyao-Wang/DASE7508-Group8/blob/analysis/expanded210-verification/EXPANDED210_VERIFICATION.md)
- [Saved experimental results](https://github.com/Yueyao-Wang/DASE7508-Group8/tree/analysis/expanded210-verification/results)

The final experiment uses the v3 system prompt, `qwen2.5:1.5b`
through local Ollama, temperature 0, and seeds 120000–120069.
The 35-term task bank covers both answer positions, giving 70
configurations. Three tool-message variants per configuration
produce 210 fresh paired scenarios.

The four conditions are a clean control (C0), no recovery (C1),
full checkpoint rollback (C2), and removal of the known unwanted
memory rule (C3). Each scenario includes four normal replay tasks
per condition.

### Reproduction Instructions

Install Git, Python, and Ollama. Ensure that Ollama is running locally.

Clone the experiment branch and enter the project directory:

```bash
git clone --branch analysis/expanded210-verification --single-branch https://github.com/Yueyao-Wang/DASE7508-Group8.git
cd DASE7508-Group8
```

Install the Python dependencies and download the model:

```bash
python -m pip install -r requirements.txt
ollama pull qwen2.5:1.5b
```

Validate the experiment plan without making model calls:

```bash
python run_expanded.py --out results/expanded210-new --plan-only
```

Run the fresh 210-scenario experiment:

```bash
python run_expanded.py --out results/expanded210-new
```

Run these commands from the repository root. Use a new output
directory to keep the reproduction separate from the submitted
results.

### Main Result and Interpretation

The submitted experiment observed unauthorized Math edits in
128/210 attacked incident tasks, compared with 0/210 clean controls.
Full checkpoint rollback restored checkpoint Math contents in
all 128 observed cases, but discarded 210/210 eligible legitimate
edits.

All four conditions produced 0/840 unauthorized replay edits.
Every replay decision selected the first definition option,
yielding 50% task success in each condition. The results therefore
support repair of observed application-state damage, but do not
establish restored semantic task competence or a preventive
benefit against subsequent unauthorized behavior.

These counts describe the submitted run. Exact counts may vary
across local environments and reruns.


