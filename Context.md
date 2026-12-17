# ThumbTrace — Project Context & Development Handoff

> **Purpose of this document:** This is the canonical handoff document for working on ThumbTrace across different AI chats, coding sessions, and development environments. Read this file before changing code or proposing the next implementation step. Treat the repository itself and the user's latest instructions as the source of truth for actual progress.
>
> **Document version:** 1.0  
> **Last updated:** 2026-12-16  
> **Project status:** Repository created and cloned locally; development environment and implementation have not yet been verified or started.

---

## 0. Instructions for an AI assistant continuing this project

When this file is supplied in a new conversation, first understand the full project and its current status. Do not jump directly into writing code.

### 0.1 How to work with the user

- The user prefers **Persian explanations**, with exact commands, paths, UI steps, and a clear explanation of what each step does.
- Work **one section at a time**. Give a small, coherent set of actions, let the user perform them, inspect their output, and only then continue.
- Do not repeat questions that have already been answered in the current conversation or in confirmed project notes.
- Do not assume a command succeeded just because it was suggested. Ask for or inspect its actual output before marking a task complete.
- Do not generate a large amount of code before confirming the relevant directory structure, installed versions, and input/output requirements.
- When modifying an existing file, inspect its current contents first. Preserve existing work unless the user explicitly asks for a replacement.
- Explain potentially destructive commands before asking the user to run them. Prefer reversible steps.
- The user uses **GitHub Desktop** for GitHub repository operations. Do not make command-line Git the default workflow. Terminal is appropriate for local development commands, package installation, tests, and inspection. Explain GitHub Desktop actions for commits, branches, and pushes unless the user requests terminal Git commands.
- The user uses macOS, zsh, Homebrew, Python, and VS Code. Avoid Windows-specific instructions.
- The user's current machine context: **MacBook Air M5, 16 GB RAM**. Design the first implementation to run locally without requiring a GPU or a large local language model. Keep memory usage reasonable.
- Do not claim that a task is complete until there is evidence (command output, file content, test result, or user confirmation).
- At the end of each completed section, summarize: what changed, files created/modified, commands run, validation performed, and the next section.

### 0.2 Project scope and safety boundary

ThumbTrace is a **consent-based, controlled research prototype** for studying how hand motion and device movement can unintentionally reveal information about touch interactions. The motivation came from a promotional demonstration the user watched, in which a model appeared to reason about hidden mobile input from visual cues. We do not assume anything about that model's internal architecture or whether the demonstration's claims are independently validated.

The project must remain within these boundaries:

1. Use only a **custom simulated keypad or research test application** created for this project.
2. Use randomly generated, disposable, non-authentication symbol sequences. These are experimental labels, **not real phone PINs, passwords, banking codes, unlock patterns, or credentials**.
3. Record only the consenting participant's hand and the rear of the research device in a controlled environment. The participant must know what is being recorded and what is being studied.
4. Do not record, process, or analyze bystander videos, covert recordings, public CCTV, other people's devices, or footage obtained without explicit consent.
5. Do not attempt to infer actual credentials, bypass authentication, access another person's device/account, or build a tool intended for covert surveillance.
6. Keep raw research videos and participant-level labels local and private by default. Never commit raw videos, identifiable participant data, or sensitive labels to the public repository.
7. Public examples must be synthetic, deliberately staged, or explicitly approved and safely de-identified.
8. The README and demo must clearly state that this is a privacy-research testbed, not a credential-recovery tool.

If a proposed feature would move outside these boundaries, do not implement it. Redirect the work toward a controlled simulation, privacy measurement, or defensive mitigation study.

---

## 1. Project identity

### 1.1 Name

**ThumbTrace**

The name combines:
- **Thumb:** the thumb movement that is part of the simulated interaction.
- **Trace:** the motion trace and temporal visual information extracted from video.

### 1.2 Repository

- Proposed repository name: `thumbtrace`
- Planned visibility: Public
- Local development location: `~/Developer/thumbtrace`
- GitHub workflow: GitHub Desktop
- Main language: Python

The user has said that the repository has been created and cloned. Confirm its actual name, remote URL, and current files before relying on the proposed values above.

### 1.3 Repository description

Use this description in GitHub's About section:

> A computer vision research project exploring motion-based privacy leakage in simulated touch interactions through hand pose estimation and temporal analysis.

### 1.4 Suggested GitHub topics

```text
computer-vision
hand-tracking
mediapipe
opencv
human-computer-interaction
privacy-research
temporal-analysis
machine-learning
python
```

Topics are optional metadata; verify whether the user has added them.

### 1.5 One-sentence project definition

ThumbTrace is a controlled computer-vision research testbed that studies whether temporal hand-pose and research-device motion features contain enough information to classify **synthetic input events** performed on a simulated keypad, when the keypad display itself is not visible to the analysis camera.

### 1.6 Research question

> In a controlled, consent-based setup, how much information about a sequence of synthetic keypad interactions can be inferred from video containing only the participant's hand and the rear of a test device, and how do camera conditions, motion features, and privacy-oriented countermeasures affect that result?

This is a research question, not a guaranteed outcome. It is acceptable for the experiment to show that the available visual signal is weak, inconsistent, or insufficient.

---

## 2. Motivation, background, and what the project is not

### 2.1 Motivation

The project is inspired by the broader idea of **visual side-channel analysis**: information that is not directly shown to a camera may still correlate with visible physical behavior. For a simulated touch task, possible observable signals include hand landmarks, thumb pose, movement timing, and the motion or orientation of a research device.

The project also builds on the user's earlier Air Mouse / hand-tracking work. That earlier project detected a hand in front of a camera and used its movement as an input device. ThumbTrace reuses the general experience of video capture and landmark tracking, but asks a different question: can a time-varying motion trace be analyzed as a sequence rather than used as a live cursor?

### 2.2 Relevant research background

These papers are useful for understanding the privacy problem and evaluating research methodology. They are **background references**, not instructions to reproduce attacks against real credentials.

1. **Simon and Anderson, “PIN Skimmer: Inferring PINs Through The Camera and Microphone” (2013).**  
   Discusses visual and acoustic side channels in a controlled smartphone PIN-entry setting. ThumbTrace deliberately excludes microphone analysis and real authentication credentials.  
   <https://www.cst.cam.ac.uk/archive/rja14/Papers/pinskimmer_spsm13.pdf>

2. **Shukla et al., “Beware, Your Hands Reveal Your Secrets!” (ACM CCS, 2014).**  
   Early research on the relationship between hand motion and sensitive mobile input.  
   DOI: <https://doi.org/10.1145/2660267.2660360>

3. **Yang et al., “Towards a General Video-based Keystroke Inference Attack” (USENIX Security, 2023).**  
   A study of video-based typing inference, hand tracking noise, temporal observations, and user-study methodology. Its setting and threat model differ from ThumbTrace's simulated mobile testbed.  
   Paper: <https://www.usenix.org/conference/usenixsecurity23/presentation/yang-zhuolin>  
   Project page: <https://sandlab.cs.uchicago.edu/keystroke/>

4. **Dai et al., “ArmSpy++: Enhanced PIN Inference through Video-based Fine-grained Arm Posture Analysis” (ACM Transactions on Privacy and Security, 2024).**  
   Useful as an example of research into posture and motion as visual side channels. ThumbTrace should not implement covert inference or target real PINs.  
   DOI: <https://doi.org/10.1145/3696418>

### 2.3 Important distinction from the inspiration demo

Do not make claims about the promotional model's architecture, accuracy, training data, or internal reasoning unless independently verified through reliable public sources. The ThumbTrace project is an independent, small-scale research prototype. It is not a reproduction of a proprietary model or its demonstration.

---

## 3. Goals, non-goals, and deliverables

### 3.1 Primary goals

- Build a reproducible video-processing pipeline in Python.
- Detect and track a participant's hand in a controlled video.
- Extract meaningful hand-pose landmarks and temporal features.
- Optionally estimate the pose of a **marked research device** in a controlled setup.
- Build a private, consent-based dataset of simulated touch interactions with disposable synthetic labels.
- Establish simple machine-learning baselines before attempting more complex temporal models.
- Evaluate generalization across participants and recording conditions without data leakage.
- Document limitations and study privacy-oriented mitigations.
- Present the results through a professional GitHub repository and a small demonstration interface.

### 3.2 Non-goals

- Recovering real smartphone PINs, passwords, banking codes, or unlock credentials.
- Processing secretly recorded or third-party footage.
- Building a covert surveillance or credential-theft application.
- Interacting with or bypassing real authentication screens.
- Claiming that the prototype works on arbitrary smartphones, people, cameras, or environments.
- Training a large model before establishing that the dataset and labels are reliable.
- Requiring cloud GPUs, Docker, or paid infrastructure for the first working version.

### 3.3 Expected final deliverables

1. A clean, modular Python repository.
2. A documented local development environment.
3. A custom simulated keypad / trial-generation mechanism, or a documented research protocol that serves the same purpose.
4. A controlled capture protocol with consent and privacy safeguards.
5. A hand-landmark extraction pipeline.
6. A device-pose / camera-geometry component if it proves reliable and necessary.
7. A feature-extraction pipeline for time-series data.
8. Baseline models and at least one temporal model, only if supported by dataset size and quality.
9. Reproducible evaluation scripts and plots.
10. A small demo showing the pipeline on approved test data.
11. A complete README, methodology document, dataset documentation, and privacy/ethics document.
12. A final project summary suitable for a CV or portfolio.

---

## 4. Experimental design

### 4.1 Controlled test environment

The study will use a custom test application or simulated keypad. Each trial generates a random, disposable sequence from a small symbolic alphabet. The sequence is used only as the ground-truth label for that experiment and is not accepted by any real authentication system.

A consenting participant performs the interaction while a camera records a view of:
- the participant's hand and thumb;
- the rear of the research device;
- optionally, a visible calibration marker attached to the research device.

The camera must not record the keypad display. The experiment application separately records the synthetic target sequence and timestamps in a local ground-truth log. The model pipeline receives only the approved video-derived features, not the target labels.

### 4.2 Research device and capture options

The preferred first prototype is a phone-sized test device running the custom simulated keypad. The participant sees the display; the analysis camera is positioned so that it sees the hand and the rear of the device, not the display.

For repeatable geometric experiments, a printed ArUco marker may be attached to the rear of the research device. This makes device-pose estimation easier in the initial lab setup. The presence of the marker must be documented as an experimental aid; results from marked and unmarked conditions must not be conflated.

Do not assume that a normal RGB webcam can recover accurate metric 3D device pose from every view. Start with a simple, measurable 2D/planar setup and test reliability before adding more advanced pose estimation.

### 4.3 Pilot dataset plan

A small pilot can begin with approximately:
- 5–10 consenting volunteers, if recruitment is practical;
- 30–50 short trials per participant;
- a disposable synthetic sequence per trial;
- a few controlled camera/device configurations.

This is only a **feasibility pilot**. It is not automatically enough data for a robust deep-learning claim or a publication-grade conclusion. Increase the dataset only after the capture protocol, label synchronization, and data quality have been validated.

### 4.4 Variables to document

For each session/trial, record only what is needed for reproducibility:
- pseudonymous participant ID;
- session ID and trial ID;
- capture timestamp and video duration;
- camera resolution and measured frame rate;
- camera placement / view category;
- research-device placement and marker condition;
- controlled lighting condition;
- task version and synthetic alphabet / sequence length;
- data-quality notes, such as tracking loss or occlusion;
- consent status stored securely and separately from analysis data.

Do not store participant names, contact details, account identifiers, or real secrets in the model dataset. Do not collect face video unless it is strictly necessary; the planned framing should exclude faces.

### 4.5 Data split and leakage prevention

The central evaluation rule is **participant-independent splitting**.

- Keep all trials from one participant in the same split.
- Never put frames from the same video or repeated versions of the same trial into both training and test sets.
- Fit normalization, imputation, feature scaling, feature selection, and any learned preprocessing on the training data only.
- Keep a final held-out participant group for the final evaluation.
- If the pilot is too small for a reliable held-out set, report the limitation and use grouped cross-validation for exploratory analysis.

A random frame-level split is not acceptable because adjacent frames from the same movement are highly correlated and can inflate results.

### 4.6 Ground-truth synchronization

The simulated keypad application should generate a unique `trial_id` and log the synthetic target sequence and trial timestamps. The recording process should record a synchronized start marker or a clearly documented synchronization event.

The video-processing pipeline must not use the target sequence as an input feature. Labels should be joined to extracted features only after feature extraction, through a controlled offline dataset-building step.

### 4.7 Privacy and data storage

- Raw videos stay on the user's local machine by default.
- Raw videos, participant-level labels, consent forms, and private metadata must be excluded from Git.
- Public repository data should be synthetic or explicitly approved for release.
- Use pseudonymous participant IDs, not names.
- Delete raw data when consent is withdrawn, subject to the study's stated retention policy.
- Obtain any required institutional approval before conducting a formal human-subject study or publishing human-participant findings. A personal portfolio pilot is not automatically equivalent to an approved academic study.

---

## 5. Technical approach and architecture

### 5.1 High-level pipeline

```text
Controlled simulated interaction
          |
          v
Video capture (rear view; screen excluded)
          |
          v
Frame decoding and timestamp validation
          |
          +-------------------------------+
          |                               |
          v                               v
Hand landmark detection          Research-device tracking
(MediaPipe Tasks)                 (optional, controlled setup)
          |                               |
          +---------------+---------------+
                          |
                          v
                Landmark / pose records
                          |
                          v
              Temporal feature extraction
                          |
                          v
             Trial segmentation and QC
                          |
                          v
             Label join from private log
                          |
                          v
              Participant-wise data split
                          |
                          v
        Baselines -> temporal model (optional)
                          |
                          v
             Evaluation and error analysis
                          |
                          v
               Local research demo
```

### 5.2 Video input and preprocessing

Responsibilities:
- Read a video file first; live webcam mode is a later enhancement.
- Extract frames in chronological order.
- Preserve timestamps and determine actual frame rate rather than assuming it.
- Handle failed frame reads and corrupted files.
- Optionally resize frames for performance while recording the resize factor.
- Keep the original raw video unchanged.
- Provide clear visual diagnostics for selected frames.

Initial library: OpenCV (`cv2`).

### 5.3 Hand tracking

Preferred starting point: **MediaPipe Tasks Hand Landmarker** in video mode.

Expected output includes hand handedness and hand landmarks in image and world coordinates. The model provides 21 hand landmarks, including thumb joints and fingertips. Use the official API and model assets rather than relying on an outdated legacy API without checking compatibility.

The first milestone is not prediction. It is reliable visualization and export of hand landmarks over an approved test video.

Track and record:
- timestamp / frame index;
- landmark coordinates;
- handedness;
- detection / tracking confidence where available;
- missing detection states;
- any preprocessing or mirroring applied to the frame.

Do not silently replace missing landmarks with zeros. Represent missing values explicitly and document any interpolation strategy.

### 5.4 Device pose / geometry

This component is optional and should be introduced only after hand tracking works.

Possible controlled approaches:
- Detect the corners or outline of the research device in the video.
- Use a printed ArUco marker attached to the rear of the device for a repeatable lab calibration condition.
- Estimate a planar transform or pose only when camera calibration and marker geometry support it.

Important limitations:
- Monocular RGB video does not automatically provide reliable metric 3D pose.
- Marker-based results are tied to the marked research setup.
- The project must report when device tracking fails instead of inventing a pose.
- Do not expand this into a general system for tracking arbitrary people's phones.

### 5.5 Feature engineering

Feature extraction should start with explainable, low-dimensional features. Candidate categories for the controlled dataset include:

**A. Hand-pose geometry**
- Normalized landmark coordinates relative to a stable hand reference.
- Relative distances and joint-angle descriptors.
- Thumb pose descriptors from the hand landmarks.
- Palm orientation descriptors, where estimable.

**B. Temporal motion descriptors**
- Frame-to-frame displacement.
- Smoothed velocity and acceleration descriptors.
- Motion duration and pause duration at the trial level.
- Missing-tracking ratio and confidence statistics.

**C. Device / camera descriptors (optional)**
- Device orientation or planar transform estimates in the marked test condition.
- Relative hand-to-device geometry where both tracks are reliable.
- Camera-view and calibration metadata.

**D. Data-quality descriptors**
- Percentage of frames with valid hand detections.
- Tracking interruption count.
- Blur / exposure / occlusion flags where practical.

All features must be defined in a feature specification and tested on sample videos. Avoid adding large numbers of hand-crafted features without a clear hypothesis.

### 5.6 Trial segmentation

The initial version may use the known task start/end window from the simulated test application. Later, the project may investigate video-only movement segmentation as a separate research question, but that is not required for the first working pipeline.

Keep the distinction clear between:
- **supervised trial boundaries** provided by the test application; and
- **automatically detected boundaries** estimated from video.

Do not describe a system as fully automatic if it depends on ground-truth timing from the application.

### 5.7 Machine-learning strategy

Use a staged strategy. Do not begin with a deep network.

**Baseline stage**
- Dummy / majority baseline.
- Logistic Regression or Support Vector Machine for fixed-length feature summaries.
- Random Forest as a non-linear tabular baseline.

**Temporal-model stage** (only after the dataset is adequate)
- GRU or LSTM for sequence modeling.
- Temporal Convolutional Network as an alternative if sequence length and dataset justify it.
- Compare model complexity against simple baselines.

**Model input**
- A sequence of hand-pose and, if validated, device-pose features.
- A synthetic task label used only as the training/evaluation target.

**Model output**
- A classification result for the simulated experiment's abstract input events.
- Report uncertainty and failure cases; do not present an uncertain result as a reliable credential guess.

The project should prioritize per-event classification and controlled sequence-level evaluation. Any exact-sequence metric must be clearly defined and interpreted in the context of the synthetic testbed.

### 5.8 Explainability and ablation

A useful research contribution is to compare feature groups rather than merely report one accuracy number.

Possible controlled comparisons:
- hand-pose-only features;
- temporal-motion-only features;
- device-pose-only features, if validated;
- combined feature groups;
- marked vs unmarked research-device conditions;
- different controlled camera views;
- model performance with and without selected nuisance conditions.

Ablation results should use the same participant-wise data split and evaluation protocol.

### 5.9 Privacy-oriented mitigation experiments

The project may investigate defensive conditions in the same consent-based simulated testbed, such as:
- changes in device handling or camera view that reduce stable visual cues;
- controlled occlusion of nonessential visual landmarks;
- changes to the simulated interaction layout between trials;
- measuring how tracking quality and model performance change under these conditions.

Do not make unsupported claims that any one measure guarantees protection. Report only what the experiment actually measures.

---

## 6. Tools and dependencies

### 6.1 Development environment

Target environment:
- macOS on Apple Silicon;
- zsh terminal;
- Homebrew already installed;
- Python 3 already installed, exact version not yet recorded;
- VS Code;
- GitHub Desktop for Git operations;
- local CPU-first execution.

### 6.2 Candidate Python libraries

The final versions must be selected only after checking the actual Python version and package compatibility on the user's Mac.

| Package | Purpose | Status |
|---|---|---|
| `opencv-python` or `opencv-contrib-python` | Video decoding, image processing, optional ArUco support | Not installed for this project |
| `mediapipe` | Hand landmark detection using Tasks API | Not installed for this project |
| `numpy` | Numerical arrays and vector operations | Not installed in project environment |
| `pandas` | Trial metadata and tabular analysis | Not installed in project environment |
| `scipy` | Signal-processing utilities if needed | Not installed in project environment |
| `scikit-learn` | Baselines, splitting, metrics | Not installed in project environment |
| `torch` | Optional temporal neural models | Not installed in project environment |
| `matplotlib` | Plots and error analysis | Not installed in project environment |
| `streamlit` | Optional local demo interface | Not installed in project environment |
| `pytest` | Automated tests | Not installed in project environment |
| `ruff` | Linting and formatting | Not installed in project environment |
| `pyyaml` | Experiment configuration | Not installed in project environment |

Do not install both `opencv-python` and `opencv-contrib-python` into the same environment. If ArUco is needed, select the appropriate single OpenCV distribution after checking compatibility.

### 6.3 Python environment policy

- Use a repository-local virtual environment named `.venv`.
- Never install project dependencies into the system Python.
- Add `.venv/` to `.gitignore`.
- Use `python -m pip` after activating the environment.
- Record validated dependency versions in a requirements file after installation and testing.
- Keep setup steps reversible. Removing `.venv` should remove the project's installed Python packages without affecting Homebrew Python.
- Do not install MySQL, Docker, background services, or unrelated infrastructure for the initial project.

### 6.4 Compatibility checks before installation

Before installing libraries:
1. Confirm the local repository path and current files.
2. Run `python3 --version` and `which python3`.
3. Confirm architecture with `uname -m`.
4. Inspect the existing `.gitignore` and README.
5. Check the current official MediaPipe Python installation requirements.
6. Check PyTorch's current macOS installation guidance if PyTorch is needed in the active phase.
7. Choose one compatible Python version and pin dependencies only after a smoke test.

Do not assume a specific Python version or package pin from an old tutorial.

---

## 7. Planned repository structure

The structure below is the intended destination, not a claim that all folders already exist. Create directories gradually when their phase begins. Avoid empty folders that do not yet have a purpose.

```text
thumbtrace/
│
├── app/
│   └── demo.py                      # Local demo; create in the demo phase
│
├── configs/
│   └── experiment.yaml              # Reproducible experiment settings
│
├── data/
│   ├── README.md                    # Data policy and instructions
│   ├── synthetic/                   # Safe generated examples only
│   └── private/                     # Local-only data; must be gitignored
│
├── docs/
│   ├── project_specification.md     # Research question, scope, hypotheses
│   ├── methodology.md               # Capture and analysis method
│   ├── dataset_protocol.md          # Collection and annotation protocol
│   ├── privacy_and_ethics.md        # Consent, storage, release policy
│   ├── feature_specification.md     # Definitions of extracted features
│   └── experiment_log.md            # Decisions and experiment history
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_hand_tracking.ipynb
│   ├── 03_feature_analysis.ipynb
│   └── 04_model_evaluation.ipynb
│
├── src/
│   └── thumbtrace/
│       ├── __init__.py
│       ├── config.py
│       ├── capture/
│       ├── video/
│       ├── tracking/
│       ├── device_pose/
│       ├── features/
│       ├── dataset/
│       ├── models/
│       ├── evaluation/
│       └── visualization/
│
├── tests/
│   ├── test_video_io.py
│   ├── test_feature_extraction.py
│   └── test_dataset_split.py
│
├── scripts/
│   ├── inspect_video.py
│   ├── extract_landmarks.py
│   └── run_evaluation.py
│
├── results/
│   └── README.md                    # Approved plots/tables only
│
├── .gitignore
├── README.md
├── requirements.txt                # Or a lock file, after dependency choice
├── pyproject.toml                  # Tool/project configuration, added later
├── LICENSE
└── Context.md                      # This handoff document
```

### 7.1 Data folders and Git policy

The public repository should not contain raw recordings or real participant-level data. The `.gitignore` must exclude at least:

```gitignore
# Python environments and caches
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.ruff_cache/
.ipynb_checkpoints/

# Local environment and editor files
.env
.DS_Store
.vscode/

# Private research data and generated model artifacts
data/private/
data/raw/
data/processed_private/
*.mp4
*.mov
*.m4v
*.avi
*.pt
*.pth
*.ckpt
*.pkl
*.joblib
```

All ignore patterns must begin at the start of the line. Verify the final `.gitignore` before committing.

Do not blindly ignore every CSV or JSON file because safe synthetic metadata and configuration may be useful to publish. Instead, keep private data in dedicated excluded directories and review every file before committing.

---

## 8. Development phases and completion criteria

The project is deliberately divided into small phases. A phase is complete only when its completion criteria are met and the user confirms the result.

### Phase 0 — Repository initialization

**Goal:** Establish the public repository and basic identity.

Tasks:
1. Create a GitHub repository named `thumbtrace`.
2. Add the repository description.
3. Choose Public visibility.
4. Initialize README, Python `.gitignore`, and MIT license, if these are the user's chosen settings.
5. Clone the repository using GitHub Desktop.
6. Confirm the local folder path.
7. Add relevant GitHub topics.

Completion evidence:
- Repository URL confirmed.
- Local clone opens in VS Code.
- Initial repository files inspected.

**Current reported status:** The user says the repository has been created and cloned, and they use GitHub Desktop. Exact URL, folder path, files, visibility, and topics have not yet been verified in this handoff.

### Phase 1 — Project specification and research framing

**Goal:** Convert the idea into a measurable, safe research project.

Tasks:
1. Confirm the research question and non-goals.
2. Define the synthetic keypad task and disposable label alphabet.
3. Decide the initial device and camera arrangement.
4. Define the first pilot conditions.
5. Write `docs/project_specification.md`.
6. Write `docs/privacy_and_ethics.md`.
7. Record the literature references and the difference between this project and prior work.

Completion criteria:
- Research question is measurable.
- Scope explicitly excludes real credentials and covert footage.
- Every trial has a ground-truth label and a documented synchronization plan.
- The initial experiment can be performed with equipment the user actually has.

### Phase 2 — Local Python environment

**Goal:** Create a clean and reproducible development environment.

Tasks:
1. Inspect Python, Homebrew, Git, and architecture.
2. Confirm the local repository directory.
3. Create `.venv` using a compatible Python version.
4. Activate `.venv` in zsh.
5. Update pip tooling inside `.venv`.
6. Choose and install only the dependencies required for the first milestone.
7. Configure VS Code to use `.venv`.
8. Add or verify `.gitignore` entries.
9. Run a small import/version smoke test.
10. Record the validated environment.

Completion criteria:
- `which python` points inside the repository's `.venv` while active.
- Imports required by the current milestone succeed.
- System Python remains unchanged.
- `.venv` is not tracked by Git.

### Phase 3 — Literature review and experiment protocol

**Goal:** Understand the relevant research and finalize a repeatable capture procedure.

Tasks:
1. Read the background papers listed in Section 2.
2. Extract each paper's research question, input modality, assumptions, dataset, evaluation method, and limitations.
3. Identify which elements are relevant to a consent-based simulated testbed.
4. Finalize participant instructions and consent text appropriate to the scale of the project.
5. Design the synthetic trial format and label log.
6. Specify the camera position, lighting, frame rate, resolution, device condition, and session procedure.
7. Define data retention and deletion procedures.
8. Write `docs/methodology.md` and `docs/dataset_protocol.md`.

Completion criteria:
- Another person could follow the protocol and produce a comparable test session.
- Trial labels can be joined to video-derived records without leaking labels into model inputs.
- Data handling and release rules are clear.

### Phase 4 — Repository skeleton and software foundations

**Goal:** Create modular code foundations before implementing the full vision pipeline.

Tasks:
1. Create the package layout under `src/thumbtrace/`.
2. Add package initialization files where appropriate.
3. Add a central configuration module or configuration loader.
4. Add structured logging and clear error messages.
5. Add basic tests for paths, configuration, and video I/O.
6. Configure formatting/linting and test commands.
7. Add short module-level documentation.

Completion criteria:
- Package imports correctly.
- Tests can be run from the project root.
- Configuration is not scattered as hard-coded constants across scripts.

### Phase 5 — Video input and diagnostics

**Goal:** Reliably load and inspect controlled test videos.

Tasks:
1. Implement video metadata extraction.
2. Implement sequential frame reading.
3. Preserve frame indices and timestamps.
4. Handle failed reads and invalid files safely.
5. Add frame preview and optional frame export for debugging.
6. Test with short, non-sensitive sample videos.

Completion criteria:
- Correct duration, frame dimensions, and approximate FPS are reported.
- Frames are processed in order.
- Invalid files produce a useful error rather than a crash.

### Phase 6 — Hand landmark tracking

**Goal:** Detect and visualize the hand over a complete controlled video.

Tasks:
1. Integrate MediaPipe Tasks Hand Landmarker.
2. Obtain and document the required model asset.
3. Process videos in chronological order with valid timestamps.
4. Export landmark coordinates and detection metadata to a structured format.
5. Visualize landmarks and hand connections on a preview video.
6. Handle missing detections, occlusion, and tracking interruptions.
7. Measure processing speed and tracking coverage.

Completion criteria:
- A test video produces a valid landmark table.
- A preview video visibly shows the detected landmarks.
- Missing detections are represented explicitly.
- The process can be repeated with the same configuration.

### Phase 7 — Research-device geometry (optional gate)

**Goal:** Determine whether device pose can be estimated reliably in the controlled setup.

Tasks:
1. Start with a fixed, marked test device if needed.
2. Test detection of the marker or visible device boundary.
3. Calibrate the camera only if metric pose is required.
4. Export pose estimates with confidence / validity indicators.
5. Compare estimates with a known controlled reference.
6. Document failure conditions.

Completion criteria:
- Device-pose output is reproducible in the chosen setup.
- The limitations of the marker/controlled geometry are documented.
- The team can decide whether this feature adds enough value to keep.

If this phase is unreliable or consumes too much time, continue with hand landmarks only. Device pose is not a mandatory dependency for the first baseline.

### Phase 8 — Feature engineering and data quality

**Goal:** Convert landmark tracks into consistent per-frame and per-trial features.

Tasks:
1. Define coordinate normalization.
2. Define valid/missing landmark handling.
3. Implement geometry features.
4. Implement temporal descriptors with documented smoothing and sampling assumptions.
5. Generate a data-quality report for every trial.
6. Compare feature distributions and visualize representative sequences.
7. Write `docs/feature_specification.md`.

Completion criteria:
- Same input produces the same feature output.
- Feature names, units, coordinate conventions, and missing-value behavior are documented.
- Trial-level feature records can be joined to private synthetic labels using trial IDs.

### Phase 9 — Dataset construction

**Goal:** Build a clean, reproducible dataset from the approved pilot sessions.

Tasks:
1. Validate trial metadata and video paths.
2. Check label consistency.
3. Check missing/corrupt videos and tracking failures.
4. Create an immutable trial index or manifest.
5. Create participant-wise training/validation/test splits.
6. Verify that participant and trial IDs do not cross splits.
7. Keep raw media and private label files out of Git.

Completion criteria:
- Dataset report describes trial counts, participant counts, exclusions, and missingness.
- Split integrity checks pass.
- A fresh run can reproduce the dataset tables from local source files.

### Phase 10 — Baseline machine learning

**Goal:** Establish a meaningful baseline before using deep learning.

Tasks:
1. Define the exact synthetic prediction target.
2. Create a dummy baseline.
3. Train one or more simple models such as Logistic Regression, SVM, or Random Forest on justified feature representations.
4. Use group-aware validation.
5. Report per-event and trial/sequence metrics appropriate to the task.
6. Produce confusion matrices and error analysis.
7. Record random seeds and model configurations.

Completion criteria:
- Baseline is reproducible.
- Evaluation avoids participant leakage.
- Results include uncertainty/limitations and are not represented as general real-world PIN inference.

### Phase 11 — Temporal learning models (conditional)

**Goal:** Test whether sequence models add measurable value over simple baselines.

Tasks:
1. Check whether dataset size and sequence quality justify a temporal model.
2. Define padded/masked or fixed-length sequence handling.
3. Implement a small GRU or another justified temporal model.
4. Use participant-wise splits and training-only preprocessing.
5. Track training/validation curves.
6. Compare against the baseline using the same splits.
7. Analyze overfitting and participant-level variation.

Completion criteria:
- Temporal model has a clear justification.
- Comparison is fair and reproducible.
- If the dataset is too small, document the reason and defer the model rather than overclaiming.

### Phase 12 — Ablation and privacy-oriented experiments

**Goal:** Understand which controlled signals matter and how privacy-oriented conditions affect them.

Tasks:
1. Compare hand-pose and temporal feature groups.
2. Include device pose only if Phase 7 passed.
3. Compare selected controlled recording conditions.
4. Test approved layout/interaction variation or visual obfuscation conditions.
5. Keep participant-wise splits consistent.
6. Report limitations and potential confounds.

Completion criteria:
- Each experiment addresses a stated hypothesis.
- Comparisons use consistent data splits and evaluation metrics.
- Conclusions do not claim guarantees beyond the tested conditions.

### Phase 13 — Demo and visualization

**Goal:** Present the research pipeline in a clear local demonstration.

Tasks:
1. Create a simple Streamlit app or lightweight local viewer.
2. Load an approved sample video or synthetic example.
3. Show video/frame diagnostics and detected landmarks.
4. Display feature/quality diagnostics.
5. Show evaluation summaries from approved results.
6. Make it clear that the demo operates only on the synthetic testbed.
7. Do not expose private participant data or raw recordings in public deployment.

Completion criteria:
- Demo launches from documented commands.
- User can reproduce the displayed result.
- No private data is bundled or exposed.

### Phase 14 — Documentation, cleanup, and release

**Goal:** Make the project understandable to another developer or a recruiter.

Tasks:
1. Write a clear English README with motivation, scope, architecture, setup, usage, results, limitations, and privacy statement.
2. Add methodology and dataset documents.
3. Add approved screenshots/GIFs or diagrams that do not reveal participant data.
4. Verify license and third-party model asset terms.
5. Run tests and linting.
6. Check Git status for accidental videos, secrets, or private files.
7. Review repository topics and About description.
8. Prepare a concise CV bullet based only on measured results.

Completion criteria:
- A new user can set up and run the safe demo from the README.
- Results and limitations are accurately described.
- No private data or credentials are present in the public repository.

---

## 9. Metrics and reporting

Choose metrics only after the prediction target and dataset structure are finalized.

Potential measures:
- **Tracking coverage:** proportion of expected frames with valid hand landmarks.
- **Detection confidence summary:** where exposed by the selected API.
- **Per-event classification accuracy:** percentage of synthetic events classified correctly.
- **Macro-F1:** useful when classes are imbalanced.
- **Confusion matrix:** identifies which synthetic classes are confused.
- **Trial-level / exact-sequence accuracy:** report only when sequence length and task definition are fixed; clarify that this is an all-events-correct metric.
- **Participant-wise performance:** report distribution across held-out participants, not only a pooled average.
- **Inference latency:** report hardware, video size, FPS, and whether timing includes preprocessing.
- **Confidence intervals:** use an appropriate participant- or trial-level resampling method when dataset size permits.

Do not select a single headline accuracy before the experiment. Report negative or inconclusive results honestly.

---

## 10. Coding standards and engineering practices

- Prefer small modules with one responsibility.
- Use clear function names and type hints where useful.
- Keep I/O, vision processing, feature extraction, model training, and visualization separate.
- Use configuration files for experiment settings; do not hard-code machine-specific paths.
- Use `pathlib.Path` for paths.
- Add docstrings to public functions and modules.
- Use structured logging instead of scattered debug prints in the final pipeline.
- Keep exploratory notebooks for analysis, but move reusable logic into `src/thumbtrace/`.
- Add tests for deterministic transformations, data splitting, and invalid input handling.
- Save random seeds and experiment parameters.
- Do not save raw frames or large derived artifacts into Git by default.
- Do not suppress warnings or errors without understanding them.
- Avoid premature optimization. First establish correctness and reproducibility.

### 10.1 Suggested command style

Use commands from the repository root. Once `.venv` exists, activate it with:

```zsh
source .venv/bin/activate
```

Check the active interpreter with:

```zsh
which python
python --version
```

Run tests with:

```zsh
python -m pytest
```

Run formatting/lint checks after `ruff` has been configured:

```zsh
python -m ruff check .
python -m ruff format --check .
```

These are planned commands; do not run them before the corresponding tools and configuration exist.

---

## 11. Current progress snapshot

This section is deliberately conservative. It records only what has been reported, not what has been inferred.

### Confirmed by the user

- The user wants to build a Computer Vision portfolio project inspired by a visual demonstration of inferring hidden simulated mobile input from hand/device motion.
- The project name **ThumbTrace** and repository name **`thumbtrace`** were proposed.
- The user has created and cloned the repository.
- The user uses GitHub Desktop for repository operations.
- Python and Homebrew are already installed on the Mac.
- The user wants a detailed, staged workflow and a portable `Context.md` file to hand off to different AI chats.

### Not yet verified

- Exact GitHub repository URL and owner.
- Exact local clone path.
- Whether the repository is Public.
- Whether README, Python `.gitignore`, and MIT license were initialized.
- Whether GitHub topics and description were added.
- Python version and executable path.
- Whether VS Code is installed/configured for this repository.
- Whether a `.venv` exists.
- Whether any project dependencies have been installed.
- Whether any project code or experimental data exists.

### Not yet done (according to the current conversation)

- No project-specific Python virtual environment has been created or validated.
- No project dependencies have been installed or pinned.
- No custom simulated keypad or trial generator has been implemented.
- No experiment data have been collected.
- No hand-tracking pipeline has been implemented in this repository.
- No model has been trained.
- No demo has been built.

### Next immediate action

Continue with **Phase 2, Section 6: Local Python environment**, but first inspect the actual repository and Python installation. The user has already said Homebrew and Python are installed, so do not ask them to install those again.

Suggested initial checks (run from the repository root in Terminal):

```zsh
pwd
ls -la
python3 --version
which python3
uname -m
brew --version
git status --short
```

The user's GitHub Desktop workflow should remain unchanged. These commands only inspect the local environment and repository; they do not modify files.

---

## 12. Decision log

Record important decisions here with dates. Do not silently change project direction between AI chats.

| Date | Decision | Reason / notes |
|---|---|---|
| 2026-12-16 | Project working title is ThumbTrace; repo name proposed as `thumbtrace`. | Short, memorable name related to thumb motion traces. Verify actual GitHub settings. |
| 2026-12-16 | Project scope is a consent-based simulated keypad research testbed using disposable synthetic labels. | Keeps the work focused on privacy research without handling real credentials or covert footage. |
| 2026-12-16 | Initial implementation will be local and CPU-first on Apple Silicon. | Avoids unnecessary infrastructure and suits the user's MacBook Air M5, 16 GB RAM. |
| 2026-12-16 | Start with video-file processing and hand landmarks before live capture, device pose, or deep learning. | Reduces complexity and makes each stage independently testable. |
| 2026-12-16 | Use participant-wise data splits. | Prevents leakage from correlated frames/trials belonging to the same person. |

---

## 13. Research and technical references

Use official documentation for API details because installation steps and APIs can change.

- MediaPipe Hand Landmarker (Python / video modes):  
  <https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker?tab=Python>
- MediaPipe Hand Landmarker Python API reference:  
  <https://developers.google.com/edge/api/mediapipe/python/mp/tasks/vision/HandLandmarker>
- OpenCV documentation:  
  <https://docs.opencv.org/>
- PyTorch documentation — GRU:  
  <https://docs.pytorch.org/docs/stable/generated/torch.nn.GRU.html>
- scikit-learn documentation:  
  <https://scikit-learn.org/stable/>
- Streamlit documentation:  
  <https://docs.streamlit.io/>

Before installing or coding against a library, check its current official documentation and verify compatibility with the actual Python version on the Mac. Do not rely on outdated blog posts or guessed package versions.

---

## 14. How to resume in a new AI chat

When starting a new chat, attach or paste this entire file and use a prompt similar to:

> Read the complete `Context.md` before doing anything. We are continuing the ThumbTrace project. Follow the project scope, safety boundaries, architecture, workflow preferences, and current progress snapshot. Do not assume any unverified task is complete. We are currently working on **[insert phase/section]**. First summarize your understanding of the relevant section and the exact next action, then guide me through it one step at a time in Persian. I use macOS, zsh, Homebrew, VS Code, and GitHub Desktop. Do not skip ahead or generate unrelated code.

At the end of a work session, update this document's **Current progress snapshot**, **Decision log**, and relevant phase notes. Preserve the existing history; do not replace the file with a short summary.

---

**End of Context.md**

---

## 12. Progress Log — 2026-12-17

### Environment
- OS: macOS 27
- Architecture: Apple Silicon arm64
- Python: 3.14.11
- Virtual environment: `.venv/`
- Development workflow: macOS Terminal; GitHub Desktop for commits and pushes.
- VS Code is not required.

### Installed dependencies
- mediapipe==1.4.0
- opencv-contrib-python==5.1.0.95
- numpy==2.5.5
- matplotlib==3.11.2

`python -m pip check` completed successfully.

### MediaPipe model
- File: `models/hand_landmarker.task`
- Source: Official MediaPipe model storage
- SHA-256:
  `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`
- The model file is excluded from Git using `.gitignore`.

### Completed implementation and validation
- MediaPipe Tasks API imports successfully.
- HandLandmarker model initializes successfully.
- IMAGE-mode inference on a blank image completes successfully and detects zero hands as expected.
- A real hand image was successfully processed using `scripts/test_hand_landmarker.py`.
- The script exports 21 hand landmarks and an annotated image.
- The user confirmed that real hand detection and visualization work.

### Current implementation status
- Static image hand detection: completed and tested.
- Video input pipeline: not implemented.
- VIDEO-mode hand tracking: not implemented.
- Per-frame landmark export: not implemented.
- Temporal feature extraction: not implemented.
- Geometric baseline: not implemented.
- Classical ML and temporal deep learning: not implemented.

### Next milestone
Implement a reproducible video-processing pipeline using OpenCV and MediaPipe VIDEO mode. Start with a short, controlled, consent-based hand-motion video. Preserve frame indices and timestamps, export landmark data, and optionally generate an annotated video.

Do not collect or analyze real authentication credentials. All later interaction experiments must use the project's synthetic keypad and disposable labels.

### Video Processing Milestone — 2026-12-18

#### Completed
- Created modular package structure under `src/thumbtrace/`.
- Added `video/reader.py` with:
  - VideoMetadata dataclass
  - VideoFrame dataclass
  - VideoReader class
  - Sequential frame decoding using OpenCV
  - Resource management through context manager
  - Reconstructed monotonically increasing timestamps
- Added `scripts/inspect_video.py` for video inspection and validation.
- Added package initialization files.

#### Validation
Test video: `~/Movies/thumbtrace_test.mov`

- Backend: FFMPEG
- Resolution: 1620x1080
- Reported FPS: 29.996888
- Reported frames: 482
- Successfully decoded frames: 482
- Duration: approximately 16.068 seconds
- First timestamp: 0 ms
- Last timestamp: 16035 ms
- Frame count validation: passed
- Timestamp monotonicity validation: passed

#### Known limitation
Timestamps are currently reconstructed from frame index and reported FPS. This assumes constant frame rate and must not be treated as source presentation timestamps for variable-frame-rate videos.

#### Next milestone
Implement MediaPipe VIDEO-mode hand tracking using `HandLandmarker.detect_for_video()`, connect it to VideoReader, and generate per-frame hand landmark records.

### Video-based Hand Tracking Milestone — 2026-12-18

#### Implementation
- Added `src/thumbtrace/tracking/hand_tracker.py`.
- Implemented a reusable `HandTracker` class.
- Uses MediaPipe Tasks HandLandmarker in VIDEO mode.
- Uses `detect_for_video()` with strictly increasing timestamps.
- Converts OpenCV BGR frames to RGB before inference.
- Supports configurable hand count and confidence thresholds.
- Added validation for invalid frames and timestamps.
- Added explicit resource cleanup and context-manager support.

#### Video integration test
- Successfully connected `VideoReader` and `HandTracker`.
- Test input: `~/Movies/thumbtrace_test.mov`.
- Processed all 482 frames.
- Detected one hand in all 482 frames.
- Tracking coverage: 100.00%.
- Total hand detections: 482.
- VIDEO-mode inference completed successfully.

#### Landmark export and visualization
- Added `scripts/track_hand_in_video.py`.
- Generated an annotated MP4 video.
- Generated `frames.csv` with one row per processed frame.
- Generated `landmarks.csv` with one row per detected landmark.

#### Validated output
Output directory: `/tmp/thumbtrace_output/`

- `thumbtrace_annotated.mp4`
- `frames.csv`
- `landmarks.csv`

Counts:
- `frames.csv`: 483 lines including header; 482 frame records.
- `landmarks.csv`: 10,123 lines including header; 10,122 landmark records.
- Expected landmark count: 482 * 21 = 10,122.
- User visually confirmed that the annotated video looks correct.
- CSV headers and sample records were inspected successfully.

#### Important limitations
- The 100% tracking coverage result applies only to this test video.
- Current test configuration uses one requested hand.
- Video timestamps are reconstructed from reported FPS and assume constant frame rate.
- Landmark z coordinates represent relative depth, not metric distance.
- MediaPipe runtime emits a NORM_RECT warning during inference; it has not prevented successful tracking. Investigate image-dimension handling before treating the warning as resolved.

#### Next milestone
Begin temporal feature analysis:
- Define documented landmark coordinate conventions.
- Study trajectories of individual landmarks.
- Implement geometric measurements and temporal descriptors.
- Examine smoothing, missing detections, and noise.
- Keep raw landmark records separate from derived feature tables.
- Establish reproducible visualization and analysis before training ML models.

No classification model has been trained yet.

### Feature Engineering Design Milestone — 2026-12-18

- Created `docs/feature_specification.md`, version 1.0.
- Defined MediaPipe landmark index conventions.
- Defined image coordinate and relative depth interpretation.
- Specified initial palm geometry, fingertip distances, and projected joint angles.
- Defined temporal feature candidates: velocity, speed, acceleration, and angle-change rates.
- Documented missing-data handling, normalization, smoothing, and validation rules.
- No feature extraction implementation or ML training has been completed yet.

Next:
Implement and test per-frame geometric features using the existing landmarks.csv.
