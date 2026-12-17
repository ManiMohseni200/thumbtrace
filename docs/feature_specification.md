# ThumbTrace — Feature Specification

Version: 1.0
Date: 2026-12-18
Status: Initial Design

## 1. Purpose

This document defines the geometric and temporal features
to be extracted from MediaPipe hand landmarks.

The objective is to transform raw landmark coordinates
into interpretable per-frame and temporal motion features.

No classification or sequence prediction is performed
at this stage.

## 2. Input Data

The current pipeline generates:

- frames.csv
- landmarks.csv

Each landmark record contains:

- frame_index
- timestamp_ms
- hand_index
- landmark_index
- x_norm
- y_norm
- z_norm
- x_pixel
- y_pixel

The current pilot video contains 482 frames and
21 detected landmarks per frame.

## 3. Landmark Index Convention

MediaPipe provides 21 hand landmarks.

Wrist:
- 0: Wrist

Thumb:
- 1: CMC
- 2: MCP
- 3: IP
- 4: Tip

Index finger:
- 5: MCP
- 6: PIP
- 7: DIP
- 8: Tip

Middle finger:
- 9: MCP
- 10: PIP
- 11: DIP
- 12: Tip

Ring finger:
- 13: MCP
- 14: PIP
- 15: DIP
- 16: Tip

Pinky:
- 17: MCP
- 18: PIP
- 19: DIP
- 20: Tip

## 4. Coordinate Conventions

### 4.1 Image Coordinates

Use x_pixel and y_pixel for 2D Euclidean geometry.

This avoids the aspect-ratio distortion that can occur
when independently normalized x and y coordinates
are used directly for distances and angles.

### 4.2 Relative Depth

The current z_norm field represents MediaPipe's
relative image-landmark depth estimate.

It is not a metric distance measurement.

Metric 3D interpretation must not be assumed.

### 4.3 Palm Scale

Define palm width as the 2D Euclidean distance
between landmarks 5 and 17.

This value can be used as a scale reference for
relative distances.

If palm width is invalid or too small, mark the
corresponding normalized features as unavailable.

## 5. Geometric Features

### 5.1 Palm Geometry

Initial features:

- palm_width_px
- palm_center_x
- palm_center_y

The palm center is initially defined as the centroid
of landmarks 0, 5, 9, 13, and 17.

### 5.2 Fingertip Distances

Fingertip indices:

- Thumb: 4
- Index: 8
- Middle: 12
- Ring: 16
- Pinky: 20

Calculate:

- Distance from each fingertip to wrist (landmark 0).
- Distance from each fingertip to palm center.
- Distance between selected fingertip pairs.

Normalize distances by palm_width_px when valid.

### 5.3 Joint Angles

Calculate projected 2D internal angles using pixel coordinates.

For three points A, B, and C, calculate the angle at B
using vectors BA and BC.

The resulting angle is expressed in degrees.

Initial joint triplets:

Thumb:
- (1, 2, 3)
- (2, 3, 4)

Index:
- (5, 6, 7)
- (6, 7, 8)

Middle:
- (9, 10, 11)
- (10, 11, 12)

Ring:
- (13, 14, 15)
- (14, 15, 16)

Pinky:
- (17, 18, 19)
- (18, 19, 20)

These are image-plane projected angles, not guaranteed
anatomical 3D joint flexion angles.

## 6. Temporal Features

Temporal features will be calculated using timestamps.

Time differences must be positive.

Initial candidates:

- Landmark velocity
- Landmark speed magnitude
- Landmark acceleration
- Joint-angle change rate
- Fingertip trajectory
- Temporal variation of relative distances

Velocity must use elapsed time in seconds.

Acceleration must account for the actual time interval
between consecutive observations.

Do not assume that frame indices alone represent time.

## 7. Smoothing and Noise

Preserve raw landmark data.

Do not overwrite raw coordinates with smoothed values.

First visualize raw trajectories and quantify noise.

Evaluate smoothing methods separately before selecting
one for the main feature pipeline.

Missing observations must remain explicitly missing.

Do not silently replace missing landmarks with zeros.

## 8. Normalization Strategy

Initial implementation:

- Use pixel coordinates for image-plane geometry.
- Normalize suitable distances by palm width.
- Preserve original normalized coordinates.
- Keep raw and normalized features separate.

A palm-centric coordinate system that compensates
for translation, scale, and in-plane rotation may be
implemented and evaluated as a separate experiment.

## 9. Data Quality

Use frames.csv to identify frames without detected hands.

Join frame and landmark records using frame_index
and hand_index where appropriate.

Record:

- Detection availability
- Invalid geometry
- Missing observations
- Non-monotonic timestamps
- Unusually small palm scale

Do not interpolate missing landmarks at this stage.

## 10. Planned Outputs

The feature pipeline may generate:

- features_per_frame.csv
- temporal_features.csv
- trajectory plots
- joint-angle plots
- data-quality reports

Raw landmark CSV files must remain unchanged.

## 11. Validation Criteria

Validate:

- Distance values are non-negative.
- Valid joint angles lie between 0 and 180 degrees.
- Timestamp differences are positive.
- Repeated processing produces deterministic output.
- Missing observations are represented explicitly.
- Feature calculations do not use target labels.

## 12. Research Boundaries

All experiments must use controlled, consent-based
recordings and synthetic, disposable interaction labels.

Do not process real authentication credentials,
covert recordings, or third-party private footage.

This stage focuses on motion analysis and feature
validation, not credential inference.

## 13. Future Extensions

Possible future research:

- Palm-centric coordinate normalization
- 3D hand-world landmark analysis
- Comparison of raw and smoothed trajectories
- Feature ablation
- Classical machine-learning baselines
- Conditional temporal deep-learning experiments

All extensions must be justified by experimental
evidence and dataset quality.
