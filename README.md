# Next-Generation Operating System

### Probabilistic Policy over Deterministic Mechanism

An academic research project exploring the design of a next-generation operating system through probabilistic decision-making, adaptive CPU scheduling, and performance evaluation.

---

## Overview

Traditional operating systems rely on deterministic mechanisms to manage system resources and execute processes. This research explores how probabilistic and adaptive policies could improve operating system performance while retaining predictable and controlled system mechanisms.

The project presents a conceptual operating system architecture and investigates adaptive CPU scheduling through simulation-based experiments.

## Research Objectives

- Explore a next-generation operating system architecture.
- Investigate probabilistic and adaptive scheduling policies.
- Evaluate CPU scheduling performance under different workloads.
- Compare responsiveness, waiting time, and scheduling fairness.
- Examine the balance between intelligent decision-making and deterministic control.

## Key Components

- **Operating System Architecture:** A conceptual framework for next-generation OS design.
- **Probabilistic Scheduling:** Adaptive decision-making for CPU scheduling.
- **Deterministic Mechanisms:** Controlled system operations and safeguards.
- **Performance Evaluation:** Simulation-based comparison of scheduling policies.

## CPU Scheduling Policies

The simulation investigates three scheduling approaches:

1. **Round Robin (RR):** A conventional time-sharing scheduling algorithm.
2. **Learned-Style Scheduler:** A scheduler using predicted remaining processing time.
3. **Guarded Adaptive Scheduler:** An adaptive scheduling approach with a protective waiting-time envelope.

## Repository Structure

```text
Next-Generation-Operating-System/
│
├── README.md
│
├── paper/
│   ├── README.md
│   ├── main.tex
│   ├── Z25050005_Bushra_Jannath_OS_Final_Paper.pdf
│   └── figures/
│
└── simulation/
    ├── sim.py
    ├── make_figures.py
    ├── run_output.txt
    └── README_sim.txt
```

## Running the Simulation

### Requirements

- Python 3.8 or later
- Matplotlib (required for figure generation)

### Run the CPU Scheduling Simulation

Open a terminal in the repository directory and execute:

```bash
cd simulation
python3 sim.py
```

### Generate Figures

```bash
python3 make_figures.py ../paper/figures
```

For additional instructions, refer to `simulation/README_sim.txt`.

## Research Paper

The complete research paper, LaTeX source, and supporting figures are available in the [`paper/`](paper/) directory.

- [Read the Research Paper (PDF)]([Download Final Paper (PDF)](./paper/Z25050005_%E5%B8%83%E4%BB%80%E5%A1%94%20Bushra%20Jannath_.OS_Final_paper.pdf))
- [View LaTeX Source](paper/main.tex)
- [Paper Documentation](paper/README.md)

## Technologies Used

- Python
- LaTeX
- Matplotlib
- Git and GitHub

## AI-Assisted Development Disclosure

AI tools, including Claude, ChatGPT, and DeepSeek, were used during selected stages of research support, reference review, summarization, and content development.

The CPU scheduling simulation implementation (`sim.py`) was generated with Claude based on the research requirements and design description provided by the author. Selected analytical paragraphs in Section VIII were also drafted with AI assistance.

The research direction, project requirements, and final review were author-directed. AI-assisted contributions are disclosed to maintain transparency regarding the development process.

## Scope and Limitations

This project presents a research-oriented conceptual operating system design and a simulation-based evaluation of CPU scheduling policies. The simulation is an experimental model and does not represent a complete production operating system.

## Author

**Bushra Jannath**  
Student ID: Z25050005  
Changchun University of Science and Technology

---

*Academic Research Project — Operating Systems*
