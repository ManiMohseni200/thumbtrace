# ThumbTrace — Project Context & Development Handoff

> **Canonical handoff document.** Read this complete file before continuing ThumbTrace in another AI chat. It records the project's purpose, safety boundaries, design decisions, implemented components, verified test results, known limitations, and the next actions. The repository and the user's latest confirmed terminal output are the source of truth for actual progress.
>
> **Document version:** 2.0  
> **Last updated:** 2026-12-19  
> **Project status:** Local CPU-first development environment is working. Still-image hand detection, video reading, video hand tracking, CSV export, and first-pass per-frame hand geometry have been implemented and tested. The latest hand-geometry implementation and the updated feature specification have **not yet been confirmed committed**. Markerless phone detection/tracking has not yet been implemented.

---

## 0. Instructions for an AI assistant continuing this project

### 0.1 How to work with the user

- Respond in Persian unless the user switches language.
- Work **one small, verifiable step at a time**. Give the exact command or file operation, explain its purpose, wait for the user's output, and only then continue.
- The user uses **macOS Terminal** for all development commands. Do not direct the user to VS Code, its integrated terminal, or ask them to install VS Code. No editor-specific workflow is required; shell commands and a text editor of the user's choice are acceptable.
- The user uses **GitHub Desktop** for commits, branches, and pushes. Do not make command-line Git commits the default. `git status`, `git check-ignore`, `git diff --check`, and other read-only/diagnostic Git commands in Terminal are acceptable. Always provide a suitable commit message when a milestone is ready.
- The local repository path confirmed by the user is `~/github_projects/thumbtrace`, not `~/Developer/thumbtrace`.
- The virtual environment is `.venv/`. Before Python work in a new Terminal window, the user should run:

  ```zsh
  cd ~/github_projects/thumbtrace
  source .venv/bin/activate
  ```

- Use `python -m pip`, not a bare `pip`, so installations target the active interpreter.
- The user has Homebrew and multiple Python versions installed. Do not change global PATH, run `brew link`, uninstall Python 3.15, or install project packages into system Python unless a new decision explicitly requires it.
- Do not generate large blocks of code before confirming the existing file contents, input paths, and current repository state. When replacing an existing file, explain that the complete file will be overwritten and preserve unrelated user changes.
- Explain potentially destructive commands before asking the user to run them. Prefer reversible operations.
- Never claim an implementation, test, commit, or push is complete without the user's output or confirmation.
- At each milestone, summarize changed files, commands, validation, limitations, and the next milestone. Keep this Context.md updated without erasing project history.
- The user's Mac is an Apple Silicon MacBook Air M5 with 16 GB RAM. Prefer local CPU-first solutions; avoid requiring a cloud GPU, Docker, or a large model for the first working version.

### 0.2 Project scope and safety boundary

ThumbTrace is a **consent-based, controlled computer-vision research testbed** for studying whether hand motion and device movement contain visual side-channel information about interactions with a custom simulated input interface.

The project must remain within these boundaries:

1. Use only a custom simulated keypad or research test application designed for ThumbTrace.
2. Use randomly generated, disposable synthetic labels. They are experimental labels, not real phone PINs, passwords, banking codes, unlock patterns, or authentication credentials.
3. Record only the user's own test setup or consenting participants who understand the recording and research purpose.
4. Do not process covert recordings, bystander footage, CCTV, or footage of other people's devices without explicit consent.
5. Do not attempt to recover real credentials, bypass authentication, access another person's device/account, or build covert-surveillance functionality.
6. Keep raw research videos, participant-level labels, consent forms, and private metadata local and private by default. Never commit raw recordings or identifiable participant data to the public repository.
7. Public examples must be synthetic, staged, or explicitly approved and safely de-identified.
8. The README and demo must clearly describe ThumbTrace as a privacy-research testbed, not a credential-recovery tool.

The useful research question is whether visual measurements in this controlled setup contain information about **synthetic interaction events**, how robust those measurements are, and which recording or interface changes reduce information leakage. A negative or inconclusive result is acceptable.

---

## 1. Project identity

### 1.1 Name and repository

- Project name: **ThumbTrace**
- Repository name: `thumbtrace`
- Main language: Python
- Local repository path: `~/github_projects/thumbtrace`
- Repository hosting: GitHub
- Git workflow: GitHub Desktop
- Local development workflow: macOS Terminal + `.venv`

### 1.2 Repository description

> A computer vision research project exploring motion-based privacy leakage in simulated touch interactions through hand pose estimation and temporal analysis.

### 1.3 Suggested GitHub topics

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

The user has created and cloned the repository. Do not assume its current remote URL, visibility, topics, or README wording unless checked in GitHub Desktop or confirmed by the user.

### 1.4 Project definition

ThumbTrace is a local, consent-based computer-vision testbed that studies how hand-pose motion and markerless visual estimates of a research phone/device can be measured over time during interactions with a simulated interface whose display is not visible to the analysis camera. The project compares interpretable geometric baselines with classical machine learning and, only if justified by the data, temporal deep-learning models.

### 1.5 Research question

> In a controlled, consent-based setup, what information about synthetic input events is present in video-derived hand motion and markerless device geometry when the interface display itself is excluded from the camera view? How do camera conditions, device orientation, occlusion, and privacy-oriented changes affect the reliability of those measurements?

This is a question to evaluate, not a promised capability. Do not claim that ThumbTrace can infer arbitrary real-world phone inputs.

---

## 2. Motivation and research background

### 2.1 Motivation

The project was inspired by a promotional demonstration in which a model appeared to infer hidden mobile input from video showing a hand and the rear of a phone. ThumbTrace is an independent, small-scale research project. Do not assume the demonstration's internal model, data, accuracy, or methodology.

The user has previously built a hand-tracking Air Mouse / air-touchpad project. ThumbTrace reuses the general experience of camera input and hand landmarks but focuses on temporal measurements, hand-device geometry, and research evaluation rather than cursor control.

### 2.2 Relevant research references

These are background references for the privacy problem and research methodology. They are not instructions to reproduce attacks against real credentials.

1. Simon and Anderson, **“PIN Skimmer: Inferring PINs Through The Camera and Microphone”** (2013). Discusses visual/acoustic side channels in a controlled setting. ThumbTrace excludes microphone analysis and real authentication credentials.  
   <https://www.cst.cam.ac.uk/archive/rja14/Papers/pinskimmer_spsm13.pdf>

2. Shukla et al., **“Beware, Your Hands Reveal Your Secrets!”** (ACM CCS, 2014). Early research on relationships between hand motion and sensitive mobile input.  
   <https://doi.org/10.1145/2660267.2660360>

3. Yang et al., **“Towards a General Video-based Keystroke Inference Attack”** (USENIX Security, 2023). Relevant background on video-based motion measurements, tracking noise, temporal observations, and user-study methodology. Its setting and threat model differ from ThumbTrace's simulated testbed.  
   <https://www.usenix.org/conference/usenixsecurity23/presentation/yang-zhuolin>  
   <https://sandlab.cs.uchicago.edu/keystroke/>

4. Dai et al., **“ArmSpy++: Enhanced PIN Inference through Video-based Fine-grained Arm Posture Analysis”** (ACM Transactions on Privacy and Security, 2024). Background on posture/motion as a visual side channel. ThumbTrace must not target real PINs or covert footage.  
   <https://doi.org/10.1145/3696418>

### 2.3 Research claims and reporting

- Do not present a single pilot video's detection coverage as model accuracy.
- Do not report performance on one participant/video as generalization.
- Do not claim a 2D image-space estimate is a true 3D pose or physical touch location.
- Keep all claims tied to the exact device, camera, environment, participant group, and test protocol used.

---

## 3. Goals, non-goals, and deliverables

### 3.1 Primary goals

- Build a reproducible local Python video-processing pipeline.
- Track hand landmarks over time using MediaPipe Tasks.
- Extract and validate interpretable per-frame geometric features.
- Develop markerless phone/device detection and tracking without attaching printed markers or fiducials.
- Estimate device image geometry and, only if sufficient calibration and geometric information exist, evaluate a 3D pose estimate.
- Transform selected hand measurements into a device-relative image/plane coordinate representation, with explicit limitations.
- Extract temporal movement descriptors.
- Build a private dataset using synthetic, disposable interaction labels and clear trial synchronization.
- Establish geometric and classical-ML baselines before considering deep learning.
- Evaluate robustness across users and controlled recording conditions without participant leakage.
- Evaluate privacy-oriented mitigations in the same simulated testbed.
- Publish clear documentation, reproducible code, and safe demonstration outputs.

### 3.2 Non-goals

- Recovering real smartphone PINs, passwords, banking codes, or authentication secrets.
- Processing secretly recorded or third-party footage.
- Building covert surveillance or credential-theft software.
- Interacting with or bypassing actual authentication screens.
- Claiming general operation on arbitrary phones, camera viewpoints, participants, or environments.
- Training a large model before confirming data quality and the need for one.
- Requiring cloud GPUs, Docker, or paid services for the first prototype.
- Treating a bounding box or a 2D quadrilateral as a complete 3D phone pose.
- Treating a projected thumb position as a confirmed physical touch point without independent ground truth and a valid geometric model.

### 3.3 Expected final deliverables

1. Clean modular Python repository and reproducible environment.
2. Video reader and hand-landmark tracking pipeline.
3. Per-frame hand landmark CSV and annotated-video export.
4. Geometric feature extraction with a documented specification and tests.
5. Markerless device detection/tracking experiments with a comparison of methods.
6. Device geometry outputs with quality/confidence indicators and known failure cases.
7. Device-relative image/plane features only where geometry supports them.
8. Temporal features and data-quality reports.
9. A custom simulated interaction/trial generator and private ground-truth log.
10. Geometric and classical-ML baselines; a temporal model only if justified.
11. Reproducible evaluation scripts, plots, and ablation results.
12. A safe local demonstration and complete README/methodology/privacy documentation.
13. An honest portfolio/CV summary based only on measured results.

---

## 4. Experimental design and data protocol

### 4.1 Controlled test environment

The future experiment will use a custom test application or simulated keypad. Each trial generates a random, disposable synthetic sequence or symbolic interaction label. It is not accepted by any real authentication system.

The camera view is arranged so that the analysis camera sees the participant's hand and the rear/exterior of the research device, but not the display. The participant sees the custom interface. The app or test harness records the synthetic ground-truth event and timestamps in a separate local log. The visual pipeline must not receive target labels as model inputs.

### 4.2 Recording protocol

For initial computer-vision prototyping, use the user's own test phone/device and the user's own hand. Any later participant study requires explicit informed consent and any required institutional approval.

For every recording, document:
- pseudonymous participant/session/trial IDs (if more than one person is involved);
- camera model, resolution, frame rate, and recording format;
- camera position and view category;
- device model/form factor and visible rear-surface characteristics;
- lighting and background;
- duration and any frame-rate variability;
- occlusion, motion blur, and tracking failures;
- whether the device edges/corners are visible;
- whether the rear surface provides enough natural texture for feature matching.

Do not collect names, contact details, account identifiers, or real secrets in the model dataset. Prefer framing that excludes faces.

### 4.3 Pilot dataset plan

A small feasibility pilot may later begin with approximately 5–10 consenting volunteers and 30–50 short trials per participant, but these counts are only a planning starting point, not a validated sample-size calculation. Begin with a single-user engineering dataset to validate capture, timestamps, tracking, and labels. Do not claim robust generalization from this pilot.

### 4.4 Data splits and leakage prevention

- Keep every participant's trials wholly within one split.
- Never randomly split adjacent frames from the same video into train and test sets.
- Keep repeated versions of a trial in the same split.
- Fit normalization, imputation, scaling, feature selection, and learned preprocessing on training data only.
- Use grouped cross-validation if the pilot is too small for a meaningful held-out participant set; report the limitation.

### 4.5 Ground-truth synchronization

The simulated interface/test application should assign a `trial_id` and log synthetic target labels and timestamps locally. Use a documented synchronization event to align application events with video time. Only join labels to extracted visual features in a controlled offline dataset-building step. Do not allow the labels to leak into the visual input pipeline.

### 4.6 Privacy and storage

- Raw videos, participant-level labels, and consent records stay local/private by default.
- Never commit raw recordings, private logs, or identifiable participant data.
- Keep generated outputs under `/tmp` during early tests or under a clearly gitignored local data directory later.
- Public sample data must be synthetic, staged, or explicitly approved and de-identified.
- Consent and data-retention terms must be clear before collecting data from anyone else.

---

## 5. Technical architecture

### 5.1 High-level pipeline

```text
Controlled simulated interaction (future; synthetic labels only)
                         |
                         v
             Rear-view video capture
                         |
                         v
             OpenCV VideoReader
             frame + index + timestamp
                         |
              +----------+----------+
              |                     |
              v                     v
       Hand landmark stream   Markerless device stream
       MediaPipe Tasks        Classical CV / pretrained
              |               detector or segmentation
              |                     |
              |               contour / edge / feature
              |               matching / geometric tracking
              |                     |
              +----------+----------+
                         |
                         v
          Hand + device image-space geometry
          (3D pose only if calibration/model supports it)
                         |
                         v
          Per-frame geometric and quality features
                         |
                         v
          Temporal feature extraction
                         |
                         v
          Trial segmentation + private label join
                         |
                         v
          Participant-wise evaluation splits
                         |
                         v
          Geometry baseline -> Classical ML
                         |
                         v
          Temporal Deep Learning (conditional)
                         |
                         v
          Evaluation, ablation, privacy analysis, demo
```

### 5.2 Video input and preprocessing — implemented

Current component: `src/thumbtrace/video/reader.py`.

Responsibilities:
- Open supported local video files using OpenCV.
- expose width, height, reported FPS, reported frame count, duration estimate, and backend;
- decode frames sequentially;
- return frame index, reconstructed timestamp in milliseconds, and BGR frame;
- release VideoCapture through a context manager.

**Important limitation:** the current reader reconstructs timestamps as `frame_index / reported_fps`. This assumes constant frame rate (CFR). It is not the original presentation timestamp for a variable-frame-rate (VFR) video. Do not describe the current output as VFR-safe. A future reader should obtain presentation timestamps through a suitable backend/container parser or clearly reject/flag VFR sources.

### 5.3 Hand tracking — implemented

Current component: `src/thumbtrace/tracking/hand_tracker.py`.

- Uses MediaPipe Tasks Hand Landmarker in `RunningMode.VIDEO`.
- Calls `detect_for_video()` with strictly increasing timestamps.
- Converts OpenCV BGR frames to RGB/SRGB for MediaPipe.
- Supports a configurable maximum hand count and confidence thresholds.
- Validates input frames/timestamps and provides explicit cleanup.
- The current export stores normalized image landmarks and pixel coordinates; it does not yet export all possible MediaPipe metadata such as handedness, confidence, or a separately documented world-landmark stream.

MediaPipe emits 21 landmarks for each detected hand. Missing detections must remain explicit; do not fill missing landmarks with zeros.

### 5.4 Markerless device detection and tracking — planned, no markers

**Explicit project decision:** Do not use ArUco, QR codes, printed fiducials, stickers, or any artificial marker attached to the phone. The user's preferred direction is natural appearance-based detection and geometry.

The device pipeline will be evaluated in stages rather than assuming one technique solves the entire problem.

#### Stage A — Classical image geometry

Use existing OpenCV functionality to test:
- grayscale conversion and denoising;
- Canny edge detection;
- contour extraction and polygon approximation;
- quadrilateral candidate filtering by area, convexity, edge length, and plausible aspect ratio;
- Hough line detection as a supporting diagnostic;
- temporal consistency of candidate location and dimensions.

This can work when the phone silhouette/edges are visible and contrast is adequate. It can fail when hands occlude edges, the rear blends into the background, the case has rounded or irregular borders, or lighting creates false edges. A contour is not automatically a phone; candidates must be evaluated across frames.

#### Stage B — Natural-feature tracking

Evaluate ORB or AKAZE keypoints/descriptors on the visible rear surface. Match features between frames, reject poor matches, and estimate a homography with a robust estimator such as RANSAC when enough geometrically consistent matches exist.

This is a tracking/localization candidate, not a guaranteed detector. It needs distinctive natural texture and can fail on plain/glossy surfaces, strong blur, severe perspective changes, or extensive hand occlusion. It may require an initial region of interest to be selected in the first frame; that is manual initialization, not marker-based tracking.

#### Stage C — Template matching baseline

`cv2.matchTemplate()` may be evaluated only as a simple baseline under relatively stable scale/orientation. Standard template matching is sensitive to rotation, scale, perspective, and occlusion, so it is not the assumed main solution.

#### Stage D — Pretrained object detection or segmentation

Evaluate one or more pretrained models that can identify a cell phone/mobile phone. A detector normally provides a bounding box; this does not provide the phone's precise corners, orientation, or 3D pose. An instance-segmentation model provides a visible mask, from which a contour and candidate quadrilateral may be estimated, but occlusion can still hide parts of the device.

Before selecting a model, verify:
- whether its training categories include a phone class and whether its training views are relevant to a rear-view phone;
- actual performance on the user's sample video;
- Python 3.14 and Apple Silicon compatibility;
- CPU speed and memory use;
- code, pretrained-weight, and dataset licenses separately.

Do not install a framework or download weights before that review. In particular, Ultralytics states its current licensing options as AGPL-3.0 or Enterprise; this is a project-level licensing decision because the repository currently has an MIT license. Do not adopt Ultralytics by default without deciding whether its license is compatible with the project's distribution goals. Reference: <https://www.ultralytics.com/license>.

#### Stage E — Fusion and temporal tracking

If multiple approaches work, combine their outputs with explicit confidence/validity fields. For example, a detector or segmentation model may provide periodic re-detection while natural-feature matching and geometric continuity track the device between detections. If device localization fails, record a missing/low-confidence state; never invent corners or pose values.

### 5.5 Device geometry: 2D versus 3D

Keep these output levels separate:

1. **Bounding box:** approximate image location and size only.
2. **Segmentation mask/contour:** visible silhouette only.
3. **Image-plane corners/quadrilateral:** estimated four corners of the visible device plane, if observable.
4. **Homography/planar mapping:** projective mapping between a known planar coordinate system and image coordinates, only if valid correspondences and assumptions hold.
5. **3D pose:** requires camera intrinsics/calibration, known geometric dimensions or 3D-to-2D correspondences, and sufficiently accurate observations. A bounding box alone is not enough. `solvePnP` may be evaluated only after valid correspondences and calibration are available.

A monocular RGB video does not automatically provide reliable metric 3D pose. The phone's back plane, front screen plane, device thickness, hand/thumb depth, camera perspective, and occlusion all matter.

### 5.6 Hand-device relative geometry

The first practical output may be a **2D image-space relationship** between the hand landmarks and the detected phone region/corners. Candidate values include normalized hand landmark positions relative to a device bounding box, distances to visible device edges/corners, and the device's image-plane orientation.

If a planar homography is used, it maps points onto the assumed device plane. A thumb tip is generally not physically on the rear plane; because of depth/parallax and device thickness, its projected position is not automatically the true touch coordinate on the front screen. Do not call these values touch locations unless an independently validated 3D geometric model and ground truth support that claim.

### 5.7 Feature engineering

The per-frame hand geometry implementation is a first pass. See `docs/feature_specification.md` for feature definitions and caveats.

Feature groups:
- hand-pose geometry: palm reference scale/center, fingertip distances, pairwise fingertip distances, projected joint angles;
- temporal motion: displacement, speed/velocity, acceleration, angular change rates, trajectories and pauses;
- device geometry (planned): detection box/mask/contour, quadrilateral/corners, image-plane orientation, tracking confidence and transform quality;
- hand-device relationships (planned): image-space relative positions/distances and, only when justified, device-plane projections;
- data quality: detection availability, tracking coverage, invalid geometry, blur/occlusion indicators, and timestamp consistency.

Keep raw landmark CSV immutable. Derived features go into separate outputs.

### 5.8 Machine-learning strategy

Use a staged, evidence-driven strategy:

**Level 1 — Geometry baseline (required)**
- Use documented geometry and deterministic rules/features.
- Establish what can be measured without a learned task-specific classifier.
- A geometry baseline may mean descriptive/threshold-based measurements or a simple hand-engineered reference, depending on the finalized synthetic task. Do not invent a classifier target before the test application and labels exist.

**Level 2 — Classical ML (planned; required if a supervised prediction task is finalized)**
- Start with a dummy baseline and simple models such as Logistic Regression, SVM, and Random Forest.
- Use trial-level summaries or carefully defined sequence features.
- Use participant-grouped validation/splits.

**Level 3 — Temporal Deep Learning (conditional)**
- Consider a small GRU/LSTM or TCN only if the dataset contains enough independent, well-labeled sequences and simple baselines justify further complexity.
- Compare against the same split and preprocessing.
- Defer deep learning if data volume/quality do not support it.

No model has been trained yet.

### 5.9 Ablation and privacy-oriented experiments

Potential comparisons, only after the controlled dataset exists:
- hand-only versus device-only versus combined feature groups;
- image-space versus device-relative features;
- contour/edge versus natural-feature tracking versus pretrained detector/segmentation;
- different camera views and occlusion levels;
- stable versus varied synthetic interface layouts;
- selected privacy-oriented visual or interaction changes.

Use consistent participant-wise splits. Do not claim a countermeasure guarantees privacy unless the experiment supports that specific claim.

---

## 6. Current development environment and dependencies

### 6.1 Confirmed local environment

- OS reported by user: macOS 27.
- Hardware: Apple Silicon MacBook Air M5, 16 GB RAM.
- Architecture: `arm64`.
- Repository: `~/github_projects/thumbtrace`.
- Shell: zsh / macOS Terminal.
- Homebrew installed.
- Python 3.15.2 remains installed as the Homebrew `python3` at `/opt/homebrew/bin/python3`; it is not used by the project environment.
- Python 3.14.11 installed at `/opt/homebrew/bin/python3.14` and used to create `.venv`.
- Active environment executable: `~/github_projects/thumbtrace/.venv/bin/python`.
- Git operations: GitHub Desktop.
- VS Code is not part of the development workflow and is not required.

### 6.2 Installed and tested packages

| Package | Confirmed version | Purpose | Status |
|---|---:|---|---|
| Python | 3.14.11 | Project interpreter | Installed and active in `.venv` |
| mediapipe | 1.4.0 | Hand Landmarker Tasks API | Installed; import and real inference tested |
| opencv-contrib-python | 5.1.0.95 | Video I/O, image processing, geometry | Installed; MOV decoding and scripts tested |
| numpy | 2.5.5 | Numerical operations | Installed |
| matplotlib | 3.11.2 | Analysis plots | Installed |
| pip | 26.3 | Package installer in `.venv` | Installed |

`python -m pip check` returned `No broken requirements found` after the initial dependency installation.

**MediaPipe release caveat:** the selected 1.4.0 release was identified during setup as an Alpha release on PyPI. The required API exists and the user's tests show working inference on this Mac, but keep the version pinned and do not silently upgrade. Revisit the release status/API and run regression tests before changing versions.

### 6.3 MediaPipe model asset

- Local file: `models/hand_landmarker.task`
- Official model-storage URL used:
  `https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task`
- Downloaded file size shown by the user: approximately 7.5 MB.
- SHA-256:
  `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`
- `unzip -t` verified the archive contents, including `hand_detector.tflite` and `hand_landmarks_detector.tflite`.
- `.gitignore` rule: `/models/*.task`; model is local and not committed.

### 6.4 Git ignore policy confirmed

The repository `.gitignore` includes rules for:
- `.venv/`
- `/models/*.task`
- `.DS_Store`

The user previously discovered `.DS_Store` had already been tracked. They used `git rm --cached .DS_Store`, verified the ignore rule, and committed/pushed the removal. Do not repeat this operation unless `git status` shows it is needed again.

### 6.5 Not yet installed

Do not install these until a milestone needs them and compatibility/licensing is checked:
- `scikit-learn` — classical ML stage;
- `torch` — conditional deep-learning stage;
- `scipy` — signal processing if justified;
- `pandas` — optional tabular analysis; current scripts use Python's `csv` module;
- `pytest` — automated tests, planned;
- `ruff` — linting/formatting, planned;
- `streamlit` — optional local demo, later;
- any object detection/segmentation framework or model — pending device sample inspection and license/compatibility review.

Do not install both `opencv-python` and `opencv-contrib-python` into this environment. The current environment already has `opencv-contrib-python` and imports `cv2` successfully.

---

## 7. Repository structure

### 7.1 Current/planned structure

The following represents the expected structure based on the work confirmed in this conversation. Check the actual repository before creating duplicates.

```text
thumbtrace/
├── .venv/                              # ignored; local environment
├── models/
│   └── hand_landmarker.task             # ignored; downloaded model asset
├── docs/
│   └── feature_specification.md         # v2.0 replacement supplied with this context
├── scripts/
│   ├── test_hand_landmarker.py          # still-image smoke test
│   ├── inspect_video.py                 # VideoReader diagnostic script
│   ├── track_hand_in_video.py           # video tracking + MP4/CSV export
│   └── extract_geometric_features.py    # per-frame geometry extraction
├── src/
│   └── thumbtrace/
│       ├── __init__.py
│       ├── video/
│       │   ├── __init__.py
│       │   └── reader.py
│       ├── tracking/
│       │   ├── __init__.py
│       │   └── hand_tracker.py
│       └── features/
│           ├── __init__.py
│           └── geometry.py
├── Context.md
├── README.md
├── .gitignore
└── LICENSE
```

Future modules may include `src/thumbtrace/device/`, `src/thumbtrace/features/temporal.py`, `src/thumbtrace/visualization/`, `src/thumbtrace/dataset/`, and `src/thumbtrace/evaluation/`. Do not create empty folders until there is an implementation need.

### 7.2 Data and output policy

Current test outputs are written to `/tmp/thumbtrace_output/`:
- `thumbtrace_annotated.mp4`
- `frames.csv`
- `landmarks.csv`
- `features_per_frame.csv`

The original video is at `~/Movies/thumbtrace_test.mov` and remains outside the repository. `/tmp` is temporary and should not be used for long-term results. Do not commit raw/private videos or participant data.

### 7.3 Future packaging

A `pyproject.toml`, `requirements.txt` or lockfile, test suite, and configuration files are planned but have not yet been confirmed as created. Add them when the package layout and dependencies are stable. Do not write a requirements file from memory; capture the actual tested environment and choose direct/transitive pinning deliberately.

---

## 8. Implemented components and verified results

This section distinguishes confirmed implementations from plans.

### 8.1 Still-image hand detection

File: `scripts/test_hand_landmarker.py`.

- A still-image test script was created.
- The user confirmed that a real hand image was detected and the annotated output looked correct.
- Output path used in the test: `/tmp/thumbtrace_hand_landmarked.jpg`.
- A blank 640×480 image was also processed; model initialization and inference succeeded and zero hands were detected, as expected.

### 8.2 VideoReader

File: `src/thumbtrace/video/reader.py`.

The user tested it on `~/Movies/thumbtrace_test.mov`.

Verified metadata:
- backend: FFMPEG;
- resolution: 1620×1080;
- reported FPS: 29.996888289596516;
- reported frame count: 482;
- reported duration estimate: 16.06833333333333 seconds;
- first decoded frame shape: `(1080, 1620, 3)`;
- successfully decoded frames: 482;
- first reconstructed timestamp: 0 ms;
- last reconstructed timestamp: 16035 ms;
- frame-count validation: passed;
- timestamp monotonicity validation: passed.

Known limitation: timestamps are reconstructed from FPS, so VFR support is not established.

### 8.3 Video-based HandTracker

File: `src/thumbtrace/tracking/hand_tracker.py`.

- MediaPipe Tasks VIDEO mode was verified available (`HandLandmarkerOptions`, `RunningMode.VIDEO`, `create_from_options`, `detect_for_video`).
- `HandTracker` was connected to `VideoReader`.
- All 482 frames were processed.
- The test returned one hand in all 482 frames.
- Total hand detections: 482.
- Tracking coverage on this one test video: 100.00%.
- Runtime used CPU/XNNPACK.

This is a result for one video only, not a claim of 100% general model accuracy.

### 8.4 Annotated video and landmark export

File: `scripts/track_hand_in_video.py`.

User confirmed the annotated video looked visually correct and checked CSV samples/counts.

Output directory: `/tmp/thumbtrace_output/`.

- `thumbtrace_annotated.mp4` — visually inspected and accepted by the user;
- `frames.csv` — 483 lines including header, therefore 482 frame records;
- `landmarks.csv` — 10,123 lines including header, therefore 10,122 landmark records;
- expected count for this test: 482 frames × 21 landmarks × 1 hand = 10,122 records.

The landmark CSV includes frame index, timestamp, hand index, landmark index, normalized x/y, relative z, and rounded pixel x/y coordinates. The current script does not yet preserve the complete MediaPipe metadata or a separately documented world-landmark output.

### 8.5 First-pass geometric feature extraction

Files:
- `docs/feature_specification.md` (initial version created; replace with v2.0 supplied alongside this context);
- `src/thumbtrace/features/geometry.py`;
- `scripts/extract_geometric_features.py`.

The user ran the extractor and supplied the first rows of `/tmp/thumbtrace_output/features_per_frame.csv`.

Current features implemented:
- palm reference span: distance between landmarks 5 and 17 (`palm_width_px`);
- palm reference center: centroid of landmarks 0, 5, 9, 13, and 17;
- each of five fingertips to wrist distance in pixels and divided by palm reference span;
- each fingertip to palm-center distance in pixels and divided by palm reference span;
- all 10 pairwise fingertip distances in pixels and divided by palm reference span;
- 10 projected 2D internal joint angles in degrees.

For the supplied test:
- `features_per_frame.csv`: 483 lines including header, therefore 482 data rows;
- valid feature rows: 482;
- invalid angles outside [0, 180] or non-finite angles: 0;
- invalid numeric values in tested `_px` and `_ratio` fields: 0.

The user has not yet confirmed a full visual analysis of feature distributions/plots. Some sample projected angles are close to 170–180 degrees, consistent with nearly straight projected finger configurations in those frames, but this should not be treated as anatomical 3D joint-angle validation.

**Commit status:** the user explicitly said this feature extraction work had not been committed at the time the outputs were shared. Treat these code/document changes as pending until current `git status` and GitHub Desktop confirm otherwise.

### 8.6 Warnings observed

MediaPipe inference printed a warning resembling:

```text
Using NORM_RECT without IMAGE_DIMENSIONS is only supported for the square ROI.
```

It did not prevent successful inference in the recorded tests. It has not been conclusively fixed or investigated; preserve this as a known warning rather than suppressing it.

---

## 9. Development roadmap and completion criteria

The roadmap has been updated to reflect the actual project and the user's decision to avoid artificial markers. A phase is complete only with evidence from code/output and user confirmation.

### Phase 0 — Repository initialization (reported complete)

- Repository created and cloned.
- User uses GitHub Desktop.
- `.gitignore`, README, and MIT license were present in the initial local listing.
- `.DS_Store` was previously tracked, then removed from Git's index with `git rm --cached` and ignored; user committed/pushed that cleanup.

Do not re-create the repository or repeat setup unless requested.

### Phase 1 — Project specification and research framing (partially documented)

- Main project goal and simulated/consent-based boundary documented.
- Research references added.
- Detailed synthetic test-app and trial synchronization still need implementation and final protocol.

### Phase 2 — Local Python environment (complete and tested)

- Python 3.14.11 installed alongside system/Homebrew Python 3.15.2.
- `.venv` created and activated.
- `.venv` ignored by Git.
- MediaPipe/OpenCV/NumPy/Matplotlib installed and imported.
- `pip check` clean.
- No VS Code installation or integrated terminal is required or desired.

### Phase 3 — Video input and hand tracking (complete for the current pilot video)

- Still-image hand detection tested.
- VideoReader implemented and tested on a MOV file.
- MediaPipe VIDEO tracking implemented and tested.
- Annotated MP4, frame CSV, and landmark CSV generated and visually/structurally checked.
- VFR timestamp handling remains a limitation.

### Phase 4 — Hand geometric and temporal feature engineering (in progress)

#### 4.1 Feature specification

Initial specification was created. Replace it with the v2.0 document supplied here, which adds markerless device vision, hand-device geometry, coordinate limitations, and current implementation status.

#### 4.2 Per-frame geometric features

Implemented locally and tested on the current video. Not confirmed committed. The initial result had 482 valid feature rows and zero invalid angles/numeric values in the checks performed.

Next tasks:
1. Review the current `git status` and ensure the expected code/doc files are present.
2. Replace/update the feature specification and Context with these v2.0 files.
3. Inspect feature distributions and produce plots for representative angles/distances.
4. Review the use of rounded pixel coordinates; where needed, preserve sub-pixel precision using normalized coordinates and actual frame width/height.
5. Add unit tests for `distance_2d`, `joint_angle_degrees`, degenerate vectors, missing indices, scale normalization, and output ranges.

#### 4.3 Temporal features — not implemented

After geometry validation, implement per-landmark trajectories, displacement, speed/velocity, acceleration, angle-change rates, and smoothing/noise analysis. Use timestamps in seconds and do not assume frame index alone is time. Preserve raw signals and store smoothed signals separately.

### Phase 5 — Markerless device detection and tracking (next major direction; not implemented)

No ArUco, printed fiducial, sticker, or artificial marker will be used. The user explicitly rejected that direction.

Before code:
1. Obtain/identify a short controlled video of the user's own test phone, with the rear and some device edges visible and the screen excluded.
2. Inspect representative frames for edge contrast, corner visibility, hand occlusion, rear-surface texture, glare, and motion blur.
3. Begin with OpenCV-only diagnostics: grayscale, blur, Canny, contours, quadrilateral candidates, and Hough-line diagnostics.
4. Evaluate ORB/AKAZE feature matching plus robust homography tracking if the rear surface has sufficient natural texture. Manual ROI selection for first-frame initialization is acceptable as a clearly documented baseline; no physical marker is needed.
5. Treat template matching as an optional baseline for nearly fixed scale/orientation, not a robust general solution.
6. Only after inspecting results, compare a pretrained cell-phone detector or instance-segmentation model. Check rear-view performance, Python/Mac compatibility, CPU speed, memory, code license, weight license, and redistribution terms before installing or downloading.
7. Fuse the successful outputs only if this improves tracking. Log missing/uncertain detection rather than fabricating a pose.
8. Distinguish bounding box, segmentation mask, 2D corners/homography, and true 3D pose.

Completion criteria:
- device detection outputs have measurable quality/validity and can be visualized;
- failure cases are documented;
- tracking remains stable across the actual controlled test conditions;
- no artificial marker was attached;
- claims do not overstate 2D geometry as physical touch coordinates or 3D pose.

### Phase 6 — Hand-device relative geometry (not implemented)

- Establish a consistent image-space relationship between detected device geometry and hand landmarks.
- Evaluate a device-aligned 2D representation only when device corners/plane estimates are reliable.
- Explicitly account for parallax, phone thickness, and the thumb being at a different depth from the rear device plane.
- Do not call a projected thumb position a real touch coordinate without a validated 3D model and ground truth.

### Phase 7 — Combined geometric/temporal features and data-quality analysis

- Combine hand features, device features, and relative image-space features only when both inputs are reliable.
- Create per-frame and per-trial feature tables.
- Add quality flags and missingness indicators.
- Compare hand-only and hand-plus-device feature groups as an ablation.

### Phase 8 — Synthetic task application and data protocol

- Build a custom simulated keypad/test UI that generates disposable synthetic labels.
- Log `trial_id`, target label, and timestamps locally.
- Define synchronization between app events and video timestamps.
- Keep labels separate from visual input features.
- Finalize recording, consent, retention, and deletion documentation.

### Phase 9 — Dataset construction and leakage checks

- Validate trial metadata and feature records.
- Build a reproducible manifest.
- Use participant-wise splits; never split adjacent frames randomly across train/test.
- Fit learned preprocessing on training data only.
- Keep raw data and private labels out of Git.

### Phase 10 — Geometry baseline and classical ML

- Define a precise synthetic target before selecting a classifier.
- Establish a dummy/majority baseline.
- Try justified classical models (e.g. Logistic Regression, SVM, Random Forest).
- Compare hand-only, device-only, and combined features when data supports it.
- Use participant-wise evaluation and report per-event, macro-F1, confusion matrices, and uncertainty/limitations as appropriate.

### Phase 11 — Temporal deep learning (conditional)

- Only if there are enough independent labeled sequences and a clear reason to use temporal learning.
- Candidate small GRU/LSTM or TCN.
- Fairly compare with classical baselines on identical participant-wise splits.
- Defer if the dataset is too small or quality is poor.

### Phase 12 — Ablation and privacy-oriented experiments

- Evaluate the effect of image viewpoint, occlusion, device orientation, layout variation, and other controlled privacy-oriented conditions.
- Keep the same evaluation protocol across comparisons.
- Report only the tested conditions.

### Phase 13 — Demo and visualization

- Build a lightweight local viewer (Streamlit is optional, not preselected).
- Show approved sample video, landmarks, device geometry, feature plots, and evaluation summaries.
- Do not expose private participant data.

### Phase 14 — Documentation and release

- Update README with method, setup, results, limitations, and privacy boundary.
- Add methodology, dataset, and privacy docs.
- Verify all model/code/weight licenses and third-party notices.
- Run tests and linting.
- Review Git status for videos, model weights, secrets, and private data.
- Write CV bullet points based only on measured work.

---

## 10. Coding and experiment practices

- Keep modules small and focused: video I/O, hand tracking, device detection, geometry, temporal features, dataset, models, evaluation, and visualization should be separate responsibilities.
- Use `pathlib.Path`, type hints, docstrings, and clear exceptions.
- Preserve raw data. Never overwrite raw landmarks with normalized, smoothed, or transformed values.
- Store metadata such as frame dimensions, coordinate convention, FPS, and time source with derived data.
- Preserve missing detections as missing values/explicit statuses, not zeros.
- Record confidence and validity wherever available.
- Do not hard-code the user's machine-specific paths in reusable library modules; use CLI arguments/defaults or configuration.
- Add deterministic unit tests for geometry and dataset splitting.
- Keep logs and experiment configuration reproducible; record versions and random seeds.
- Do not commit raw videos, private labels, or downloaded model binaries.
- Do not silence MediaPipe warnings until their cause and effect are understood.

### 10.1 Useful shell commands

Activate project environment:

```zsh
cd ~/github_projects/thumbtrace
source .venv/bin/activate
```

Verify interpreter:

```zsh
which python
python --version
```

Check package consistency:

```zsh
python -m pip check
```

Run a script:

```zsh
python scripts/inspect_video.py ~/Movies/thumbtrace_test.mov
```

Inspect Git state (read-only):

```zsh
git status --short --untracked-files=all
```

The user performs Commit and Push via GitHub Desktop.

---

## 11. Current progress snapshot — source of truth as of 2026-12-19

### 11.1 Confirmed completed and tested

- Repository created and cloned at `~/github_projects/thumbtrace`.
- User handles Git operations through GitHub Desktop.
- `Context.md` exists in repository root.
- `.venv` created with Python 3.14.11 and ignored by Git.
- User explicitly does not want VS Code or its terminal in this workflow.
- MediaPipe 1.4.0, OpenCV Contrib 5.1.0.95, NumPy 2.5.5, and Matplotlib 3.11.2 installed.
- `python -m pip check` passed.
- MediaPipe Tasks API classes/methods imported successfully.
- Official Hand Landmarker task model downloaded, archive checked, hash recorded, and ignored by Git.
- Still-image hand detection was tested and visually confirmed.
- VideoReader processed all 482 frames of the MOV test video.
- VIDEO-mode HandTracker detected one hand on all 482 frames in the test clip.
- Annotated video visually inspected and accepted.
- `frames.csv` and `landmarks.csv` counts and sample rows checked.
- Geometric feature script generated 482 valid per-frame feature rows; angle and numeric sanity checks reported zero invalid values.

### 11.2 Current local implementation files (reported/created in this conversation)

- `scripts/test_hand_landmarker.py`
- `scripts/inspect_video.py`
- `scripts/track_hand_in_video.py`
- `scripts/extract_geometric_features.py`
- `src/thumbtrace/__init__.py`
- `src/thumbtrace/video/__init__.py`
- `src/thumbtrace/video/reader.py`
- `src/thumbtrace/tracking/__init__.py`
- `src/thumbtrace/tracking/hand_tracker.py`
- `src/thumbtrace/features/__init__.py`
- `src/thumbtrace/features/geometry.py`
- `docs/feature_specification.md`
- `Context.md`

Check the actual filesystem and `git status` before assuming all files exist or are saved.

### 11.3 Commit status

- The user confirmed a commit/push after the VideoReader milestone.
- The user confirmed a commit/push after the video hand-tracking and landmark-export milestone.
- The `.DS_Store` tracking cleanup was committed/pushed.
- The geometry feature implementation and the initial feature specification were created after the last confirmed feature-extraction test. The user stated at that point that these had **not** been committed. No later explicit confirmation of a geometry-feature commit is present in the conversation. Check current Git status rather than assuming.

### 11.4 Not implemented yet

- Markerless phone/device detection or tracking.
- ArUco/printed marker detection — explicitly rejected and not to be added.
- Camera calibration and reliable metric 3D device pose.
- Hand-device relative geometry.
- Temporal feature extraction (velocity, acceleration, smoothing, trajectory descriptors).
- Simulated keypad/test application and synthetic trial generator.
- Ground-truth synchronization/label join.
- Multi-participant dataset.
- Classical ML model training.
- Temporal deep-learning model training.
- Automated test suite, packaging configuration, pinned requirements/lockfile, and demo.

### 11.5 Immediate next actions

1. Replace local `Context.md` with the supplied v2.0 file and local `docs/feature_specification.md` with the supplied v2.0 feature spec.
2. Run `git status --short --untracked-files=all` and inspect the pending geometry code/docs. Do not delete or overwrite the user's code files.
3. Commit the geometry implementation and documentation together once the user confirms the files and status. Suggested message:

   `feat: add geometric hand features and revise markerless device vision plan`

4. Before implementing phone detection, create or identify a short controlled sample video of the user's own phone. The rear surface and several device edges/corners should be visible; screen must remain outside the analysis-camera view. Vary orientation modestly and include realistic but not total hand occlusion. Do not enter real credentials.
5. Inspect representative frames first. Then start with OpenCV-only Canny/contour/quadrilateral diagnostics. Compare ORB/AKAZE natural-feature tracking only if the rear surface has useful texture. Evaluate a pretrained detector/segmenter only after classical diagnostics and license/compatibility review.
6. Do not proceed to device-relative feature engineering until device localization quality is measured.

---

## 12. Decision log

| Date | Decision | Reason / notes |
|---|---|---|
| 2026-12-16 | Project working title and repository name are ThumbTrace / `thumbtrace`. | Short, memorable name related to thumb motion traces. |
| 2026-12-16 | Use a consent-based simulated interaction testbed with disposable synthetic labels only. | Keeps the work within controlled privacy research and excludes real credentials/covert footage. |
| 2026-12-16 | Initial implementation is local and CPU-first on Apple Silicon. | Fits the MacBook Air M5 and avoids unnecessary infrastructure. |
| 2026-12-17 | Use Python 3.14.11 in a project-local `.venv`; leave Python 3.15 installed. | Compatibility choice confirmed by successful imports/inference. |
| 2026-12-17 | Use macOS Terminal for development and GitHub Desktop for commit/push; do not use VS Code. | User's explicit workflow preference. |
| 2026-12-17 | Use MediaPipe Tasks VIDEO mode for temporal hand tracking. | API and actual video inference passed. |
| 2026-12-18 | Keep raw test outputs under `/tmp` during early experiments and exclude model/video/private data from Git. | Prevents accidental large/private commits. |
| 2026-12-18 | First hand geometric features use pixel-coordinate distances and projected 2D angles; retain the raw landmark CSV. | Explainable first-pass baseline; 3D interpretation is not assumed. |
| 2026-12-19 | Do not use ArUco, printed fiducials, stickers, or artificial markers for device tracking. | User explicitly rejected marker-based tracking and prefers natural image appearance. |
| 2026-12-19 | Evaluate markerless device localization in stages: classical edges/contours, ORB/AKAZE tracking, optional pretrained detector/segmentation, then fusion if justified. | Avoid committing to a method before inspecting actual phone footage. |
| 2026-12-19 | Geometry baseline and classical ML are planned before conditional temporal deep learning. | Model complexity should be supported by data and measured baselines. |

---

## 13. Technical references

Prefer official/current documentation for API details and verify compatibility before changing dependencies.

- MediaPipe Hand Landmarker (Python, IMAGE and VIDEO modes):  
  <https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker>
- MediaPipe Python Tasks API:  
  <https://developers.google.com/edge/api/mediapipe/python/mp/tasks/vision/HandLandmarker>
- OpenCV documentation:  
  <https://docs.opencv.org/>
- OpenCV feature matching / homography tutorials:  
  <https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html>
- OpenCV contour features:  
  <https://docs.opencv.org/4.x/dd/d49/tutorial_py_contour_features.html>
- OpenCV camera calibration and 3D reconstruction:  
  <https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html>
- Ultralytics licensing information (review before using any Ultralytics code or weights):  
  <https://www.ultralytics.com/license>
- scikit-learn documentation:  
  <https://scikit-learn.org/stable/>
- PyTorch GRU documentation:  
  <https://docs.pytorch.org/docs/stable/generated/torch.nn.GRU.html>
- Streamlit documentation (optional future demo):  
  <https://docs.streamlit.io/>

Research references are listed in Section 2.2.

---

## 14. How to resume in a new AI chat

Attach both `Context.md` and `docs/feature_specification.md` to the new chat. Use a prompt such as:

> Read both ThumbTrace documents completely before proposing changes. Context.md is the canonical project handoff; feature_specification.md defines current and planned hand/device features. We are working on a consent-based simulated privacy-research testbed only; do not target real credentials or covert footage. I use macOS Terminal and GitHub Desktop, not VS Code. First summarize the verified current status and known limitations. Then guide me through exactly one small step at a time in Persian. Do not assume an unverified change was committed or tested. Always tell me when a milestone is ready to commit and provide a GitHub Desktop commit message.

At the end of each work session:
- update the progress snapshot and decision log;
- distinguish implemented/tested from planned;
- record exact commands and test evidence;
- document limitations and warnings;
- keep raw data/model assets out of Git;
- do not overwrite existing user work without inspection.

---

**End of Context.md — Version 2.0**
