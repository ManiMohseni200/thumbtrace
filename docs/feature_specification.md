# ThumbTrace — Geometric, Temporal, and Markerless Device Feature Specification

> **Purpose:** Define the current hand-geometry feature implementation and the planned temporal and markerless phone/device features. This document distinguishes what is already implemented from what is only proposed. It is a technical specification for a consent-based simulated research testbed; it is not a specification for extracting real authentication credentials.
>
> **Version:** 2.0  
> **Last updated:** 2026-12-19  
> **Status:** First-pass per-frame hand geometry implemented and tested on one video. Temporal features and markerless device tracking are not implemented.

---

## 1. Purpose and scope

ThumbTrace converts video-derived hand and device observations into interpretable per-frame and temporal features. The initial task is to verify the visual measurement pipeline and understand its limitations. The future research dataset will use a custom simulated interface and disposable synthetic labels only.

This specification covers:

1. hand landmark inputs and coordinate conventions;
2. currently implemented per-frame geometric features;
3. temporal hand-motion features planned for the next hand-analysis stage;
4. markerless phone/device detection and tracking, without ArUco or artificial markers;
5. image-space hand-device relationships and their limitations;
6. data quality, missing data, validation, and output schemas.

No classification or sequence prediction model is defined by this document. The target label and simulated task must be finalized before supervised learning begins.

---

## 2. Safety and experimental constraints

- Use only the user's own controlled test setup or recordings from participants who explicitly consent.
- Use a custom simulated keypad/test application and randomly generated disposable labels.
- Do not analyze real phone PINs, passwords, banking codes, unlock patterns, or other credentials.
- Do not use covert recordings, CCTV, bystander footage, or third-party device recordings without consent.
- Raw videos and private labels remain local/private and must not be committed to the public repository.
- Device and hand detections are research measurements with confidence/validity states; they must not be presented as reliable credential or touch-location recovery.

---

## 3. Input data and current pipeline

### 3.1 Current files

The current video pipeline generates:

- `frames.csv` — one record per decoded frame;
- `landmarks.csv` — one record per detected hand landmark;
- `thumbtrace_annotated.mp4` — video with hand skeleton overlay.

The geometric extractor generates:

- `features_per_frame.csv` — one record per frame/hand, or an explicit status record when a hand is missing or geometry is invalid.

Current local test outputs were written to `/tmp/thumbtrace_output/`.

### 3.2 Current `landmarks.csv` fields

| Field | Meaning |
|---|---|
| `frame_index` | Zero-based decoded frame index |
| `timestamp_ms` | Timestamp reconstructed by the current VideoReader |
| `hand_index` | Index of detected hand in MediaPipe result |
| `landmark_index` | MediaPipe landmark index, 0–20 |
| `x_norm` | Image-normalized horizontal coordinate |
| `y_norm` | Image-normalized vertical coordinate |
| `z_norm` | Relative image-landmark depth estimate; not metric distance |
| `x_pixel` | Rounded image x-coordinate in pixels |
| `y_pixel` | Rounded image y-coordinate in pixels |

The current exporter stores rounded pixel coordinates. For higher precision, a later revision should preserve floating-point image coordinates derived from normalized coordinates and the original frame dimensions, rather than relying only on rounded `x_pixel`/`y_pixel` values.

### 3.3 Current test video and observed results

Test video: `~/Movies/thumbtrace_test.mov` (user's local file; not in the repository).

- resolution: 1620×1080;
- reported FPS: approximately 29.996888;
- reported frames: 482;
- duration estimate: approximately 16.068 seconds;
- backend: FFMPEG;
- decoded frames: 482;
- frames with detected hand: 482;
- hand detections: 482;
- tracking coverage on this clip: 100.00%;
- landmark rows: 10,122 (482 × 21), plus CSV header;
- annotated MP4 was visually checked by the user.

This is one controlled test clip. It is not evidence of 100% general accuracy.

**Timestamp limitation:** current timestamps are reconstructed from frame index and reported FPS. The current implementation assumes CFR; VFR presentation timestamps are not yet supported.

---

## 4. MediaPipe landmark index convention

MediaPipe Hand Landmarker returns 21 landmarks.

| Region | Landmark indices | Semantic points |
|---|---|---|
| Wrist | 0 | Wrist |
| Thumb | 1–4 | CMC, MCP, IP, tip |
| Index finger | 5–8 | MCP, PIP, DIP, tip |
| Middle finger | 9–12 | MCP, PIP, DIP, tip |
| Ring finger | 13–16 | MCP, PIP, DIP, tip |
| Pinky | 17–20 | MCP, PIP, DIP, tip |

Fingertip indices:

```python
FINGERTIPS = {
    "thumb": 4,
    "index": 8,
    "middle": 12,
    "ring": 16,
    "pinky": 20,
}
```

The current implementation uses one detected hand in the pilot video. The code supports a hand index in the CSV; multi-hand association across frames has not been evaluated.

---

## 5. Coordinate conventions and limitations

### 5.1 Image coordinates

- `x_norm` and `y_norm` are independently normalized by image width and height.
- Direct Euclidean calculations on `(x_norm, y_norm)` can distort angles/distances when the image is not square because the axes have different pixel scales.
- Use coordinates in the original image's pixel coordinate system for 2D geometry.
- Current `x_pixel`/`y_pixel` values are rounded integers. A future precision improvement should use floating-point pixel coordinates:

  ```python
  x_px = x_norm * (frame_width - 1)
  y_px = y_norm * (frame_height - 1)
  ```

  This preserves sub-pixel precision and ensures both axes use the original image scale.

### 5.2 Relative depth

`z_norm` is MediaPipe's relative image-landmark depth estimate. It is not a direct metric distance, and it is not automatically expressed in the camera coordinate system. Do not combine it with device pose as if both values shared a calibrated 3D frame.

### 5.3 2D projected angles

Current joint angles are internal 2D image-plane angles from pixel-coordinate vectors. They are not anatomical 3D flexion angles. Perspective, hand orientation relative to the camera, and out-of-plane motion can change the projected angle.

### 5.4 Palm reference scale

The current code calls the distance between landmarks 5 and 17 `palm_width_px`. This is an operational image-space palm-span reference, not a physical measurement of the phone-independent anatomical width. It is used to normalize certain distances within a frame.

---

## 6. Implemented per-frame geometric features — Version 1 prototype

Implementation files:

- `src/thumbtrace/features/geometry.py`
- `scripts/extract_geometric_features.py`

### 6.1 Palm geometry

The code computes:

- `palm_width_px`: Euclidean distance between landmarks 5 and 17;
- `palm_center_x_px`: mean x-coordinate of landmarks 0, 5, 9, 13, and 17;
- `palm_center_y_px`: mean y-coordinate of landmarks 0, 5, 9, 13, and 17.

The palm center is a simple landmark centroid, not a fitted anatomical palm coordinate frame.

### 6.2 Fingertip-to-wrist and fingertip-to-palm-center distances

For each of the five fingertips (4, 8, 12, 16, 20), compute:

- distance to wrist (landmark 0), in pixels;
- distance to wrist divided by `palm_width_px`;
- distance to the palm-center centroid, in pixels;
- distance to the palm-center centroid divided by `palm_width_px`.

If the palm reference span is zero or invalid, normalized values are `None`, not zero.

### 6.3 Pairwise fingertip distances

For all 10 unordered pairs among the five fingertips, compute:

- pairwise Euclidean distance in pixels;
- pairwise distance divided by `palm_width_px`.

These are image-plane distances and do not describe the physical 3D distance between fingertips.

### 6.4 Projected joint angles

For three image points A, B, C, calculate the internal angle at B using vectors BA and BC. The result is in degrees in the range [0, 180]. If either vector has near-zero length, the angle is undefined and should be represented as `None`.

Current triplets:

| Feature | Triplet | Angle vertex |
|---|---|---|
| `thumb_mcp_angle_deg` | (1, 2, 3) | 2 |
| `thumb_ip_angle_deg` | (2, 3, 4) | 3 |
| `index_pip_angle_deg` | (5, 6, 7) | 6 |
| `index_dip_angle_deg` | (6, 7, 8) | 7 |
| `middle_pip_angle_deg` | (9, 10, 11) | 10 |
| `middle_dip_angle_deg` | (10, 11, 12) | 11 |
| `ring_pip_angle_deg` | (13, 14, 15) | 14 |
| `ring_dip_angle_deg` | (14, 15, 16) | 15 |
| `pinky_pip_angle_deg` | (17, 18, 19) | 18 |
| `pinky_dip_angle_deg` | (18, 19, 20) | 19 |

The thumb labels follow the landmark convention used in this project. The resulting values remain 2D projected angles.

### 6.5 Current output schema

`features_per_frame.csv` contains the frame/hand metadata:

- `frame_index`
- `timestamp_ms`
- `hand_index`
- `feature_status`

and 53 geometric feature columns:

- 3 palm geometry values;
- 20 fingertip-to-wrist/palm-center values (5 fingers × 4 values);
- 20 pairwise fingertip values (10 pairs × 2 values);
- 10 joint angles.

`feature_status` may contain values such as:

- `ok`
- `no_hand_detected`
- `missing_landmark_records`
- `timestamp_mismatch`
- `invalid_landmarks`
- `invalid_palm_scale`

The precise set should remain synchronized with the implementation.

### 6.6 Current validation result

For the supplied pilot video:

- 482 feature rows were produced;
- all 482 rows had `feature_status == "ok"`;
- zero angles were outside [0, 180] or non-finite;
- zero non-finite numeric values were found in the tested `_px` and `_ratio` columns;
- `features_per_frame.csv` contained 483 lines including the header.

The user supplied the first rows of the CSV. The initial angle samples were mostly around 170–180 degrees, consistent with relatively straight projected fingers in those frames. This is a sanity observation only, not a physical joint-angle validation.

### 6.7 Current limitations and improvements

- The feature extractor currently consumes rounded pixel coordinates; consider switching to floating-point pixel coordinates.
- Absolute palm-center coordinates are camera/image dependent.
- Distance ratios remove uniform scale effects approximately, but do not remove perspective distortion or device/camera orientation.
- The simple palm centroid is not a rotation-normalized hand coordinate system.
- One video is not enough to judge noise, robustness, or participant variation.
- Feature distributions have not yet been systematically plotted or reviewed.

Do not add more hand-crafted features without a clear hypothesis and validation.

---

## 7. Temporal hand-motion features — planned, not implemented

Temporal features must be derived from ordered measurements and timestamps. Do not assume frame index is time, especially because current timestamps are reconstructed under a CFR assumption.

### 7.1 Per-landmark displacement

For a landmark position at successive times, compute image-plane displacement. Preserve x/y components as well as magnitude when useful.

### 7.2 Velocity and speed

Use elapsed time in seconds. A velocity vector has x/y components; speed is its magnitude. Guard against zero/non-positive time intervals and missing observations.

### 7.3 Acceleration

Compute changes in velocity using the elapsed time between observations. Because numerical differentiation amplifies noise, compare raw and smoothed paths and document the smoothing method/window.

### 7.4 Angle dynamics

For each valid angle, calculate change over time and angular change rate. Consider angle wrapping only if a future signed-angle representation is used; current internal angles are bounded [0, 180].

### 7.5 Trajectories and trial summaries

Potential outputs:
- thumb-tip trajectory;
- fingertip trajectories;
- path length;
- peak speed and acceleration;
- motion duration and pause intervals;
- detection availability and tracking-gap statistics.

Keep frame-level time series separate from trial-level summaries. Preserve raw trajectories and store smoothed derivatives in distinct columns/files.

### 7.6 Missing data and smoothing

- Missing landmarks remain missing.
- Do not insert zeros or silently interpolate.
- First quantify missingness and noise.
- Evaluate smoothing methods as a separate experiment.
- If interpolation is later justified, record the method, maximum gap length, and an interpolation flag.

---

## 8. Markerless phone/device detection and tracking — planned

### 8.1 Explicit no-marker requirement

Do **not** use ArUco markers, printed fiducials, QR codes, stickers, or artificial patterns attached to the phone. The user explicitly rejected this method. Device localization must use the phone's natural shape, edges, surface appearance, or a pretrained model.

### 8.2 Required input sample

Before implementing the device module, inspect a short controlled video of the user's own test phone. The rear of the device and as many physical edges/corners as practical should be visible, the screen must be excluded from the analysis-camera view, and the hand may partially occlude—but should not completely hide—the device. Document the surface texture, case, reflections, background, motion blur, and viewpoint changes.

### 8.3 Method A — Classical edge and contour geometry

Candidate pipeline:

1. frame selection and optional resize for diagnostics;
2. grayscale conversion;
3. light denoising/blur;
4. Canny edge detection;
5. contour extraction;
6. polygon approximation and convexity checks;
7. candidate quadrilateral filtering by area, dimensions, aspect ratio, side lengths, and temporal continuity;
8. Hough-line diagnostics when useful.

Potential per-frame outputs:
- candidate contour;
- four estimated corners if a valid quadrilateral exists;
- bounding rectangle;
- orientation in the image plane;
- geometric quality flags and candidate score.

Limitations: hand occlusion, low contrast, rounded corners, glossy reflections, and background edges can cause missed or false contours. A rectangular contour is not proof that the object is a phone; semantics and temporal consistency are needed.

### 8.4 Method B — Natural-feature matching (ORB/AKAZE)

Use ORB or AKAZE features on the phone's visible rear surface when it has distinctive natural texture.

Candidate steps:
- detect keypoints/descriptors in an initial phone region;
- match descriptors in later frames;
- filter ambiguous/weak matches;
- estimate a homography with a robust method such as RANSAC;
- transform the initial region/corners into the current frame;
- log match count, inlier count/ratio, reprojection quality, and tracking validity.

Limitations: plain or glossy surfaces may lack enough keypoints; blur, perspective, large rotation, and severe hand occlusion can break matches. Manual ROI selection in the first frame may be used for an initial baseline, but this must be documented as manual initialization. It is not an artificial marker.

### 8.5 Method C — Template matching baseline

Template matching (e.g. OpenCV `matchTemplate`) can be evaluated for a stable view and nearly unchanged scale/orientation. It is not the preferred general solution because rotation, scale, perspective, and occlusion can cause failure.

### 8.6 Method D — Pretrained object detection or instance segmentation

A pretrained detector may identify a phone/cell-phone class and return a bounding box. A segmentation model may return a visible object mask. A mask can provide a contour and candidate outline, but neither a bounding box nor a mask automatically yields exact device corners or 3D pose.

Model selection must follow empirical tests on the rear-view phone footage, not marketing claims. Verify:
- class coverage and training-view relevance;
- detection/segmentation quality under hand occlusion;
- Python 3.14 and Apple Silicon compatibility;
- CPU inference time and memory use;
- code license, weights license, and redistribution obligations separately.

Do not assume Ultralytics YOLO is selected. Its current licensing page lists AGPL-3.0 and Enterprise options; because the repository's existing license is MIT, this needs an explicit compatibility decision before use. <https://www.ultralytics.com/license>

### 8.7 Fusion and tracking state

Compare independent methods on identical frames. If fusion is beneficial, a detector/segmenter may re-localize the object while natural-feature tracking estimates motion between detections. Store:
- `device_detected`;
- detection confidence or geometric score;
- `device_tracking_valid`;
- candidate corners/bbox/mask reference;
- feature-match/inlier statistics where relevant;
- missing/uncertain status.

Do not interpolate a confident pose across long gaps without explicit validity labels.

---

## 9. Device geometry and hand-device feature definitions — planned

### 9.1 Image-space device features

Only when a device candidate is valid:
- device bounding-box center and dimensions;
- visible contour area and perimeter;
- candidate quadrilateral corners;
- edge lengths and aspect ratio;
- image-plane orientation angle;
- temporal change in center, size, and orientation;
- segmentation/contour/matching quality indicators.

These are image measurements, not physical dimensions unless calibrated.

### 9.2 Planar mapping and homography

If four reliable device-plane correspondences are available, a homography may map between image coordinates and a chosen canonical 2D device-plane coordinate system. The mapping assumptions and coordinate convention must be documented.

A phone's rear plane and front touch surface are separated by device thickness. A thumb tip is generally not on the rear plane. Mapping a thumb image point through a rear-plane homography is a projection, not a direct measurement of the physical touch point. Perspective/parallax and hand depth can introduce errors.

### 9.3 3D device pose

A 3D pose estimate is a separate, higher bar. It requires calibrated camera intrinsics (and distortion handling), known object-plane geometry/dimensions or well-defined 3D-to-2D correspondences, and reliable observations. A bounding box or segmentation mask alone is insufficient. Evaluate `solvePnP` only after those prerequisites are met.

### 9.4 Hand-device relative features

Initial, defensible candidates are image-space relationships:
- normalized thumb/fingertip image position relative to device bbox or visible quadrilateral;
- distance from projected hand landmarks to visible device edges/corners;
- relative image-plane orientation and motion;
- validity flags indicating whether both hand and device tracks are available.

Do not name these fields `touch_x`, `touch_y`, or `key_location` unless an independently validated geometric/ground-truth method actually measures those quantities. Use neutral names such as `thumb_tip_device_u_image`, `thumb_tip_device_v_image`, or `thumb_tip_to_device_edge_px` if/when implemented.

---

## 10. Data quality and validation

### 10.1 Per-frame validation

- Landmark indices are exactly 0–20 for a complete hand.
- Pixel coordinates are finite.
- Distance values are non-negative.
- Valid internal angles lie in [0, 180] degrees.
- Palm reference scale is positive and above a documented threshold.
- Timestamps are strictly increasing for the VIDEO-mode tracker.
- Frame and landmark timestamps agree after joining.

### 10.2 Device validation

- Candidate quadrilateral should be convex and have plausible area/aspect ratio.
- Corner order must be stable and documented (e.g. clockwise from a defined origin).
- Temporal displacement/orientation should not jump implausibly without a corresponding observed motion.
- ORB/AKAZE matching should report match and inlier quality, not only a yes/no output.
- Detector confidence alone does not establish exact boundary accuracy.
- Compare estimated corners against manually annotated corners on a small set of approved frames if evaluation is needed.

### 10.3 Cross-stream validation

- Hand and device observations must refer to the same original frame/time.
- Coordinate transforms must document source and destination coordinate systems.
- Missing hand or device measurements must be explicit.
- Do not fuse camera-relative and hand-local world landmarks without a valid transform between their coordinate systems.

### 10.4 Evaluation approach

For a manually annotated sample of device frames, possible metrics include bounding-box IoU, corner localization error in pixels (normalized by device size), orientation error in image plane, tracking failure rate, and processing latency. Pick metrics based on the actual output type; do not use a generic “accuracy” label for geometry.

---

## 11. Outputs and planned files

Current:
- `frames.csv`
- `landmarks.csv`
- `thumbtrace_annotated.mp4`
- `features_per_frame.csv`

Planned, subject to implementation:
- `temporal_features.csv`
- `device_detections.csv` or another versioned device-track schema;
- `combined_hand_device_features.csv`;
- trajectory and angle plots;
- device-corner/contour visualizations;
- data-quality reports.

Keep raw detections, transformed coordinates, and derived features separate. Add schema/version metadata when formats stabilize.

---

## 12. Implementation sequence

1. Validate existing geometry outputs and produce basic feature-distribution/trajectory plots.
2. Improve coordinate precision if needed (floating-point pixel coordinates).
3. Add unit tests for distance, angles, degeneracy, missing indices, and scale normalization.
4. Implement temporal descriptors for the hand stream.
5. Obtain and inspect the controlled phone video; produce representative frames.
6. Implement OpenCV Canny/contour/quadrilateral diagnostics first.
7. Evaluate ORB/AKAZE + homography only if rear-surface texture supports it.
8. Evaluate a pretrained phone detector/segmenter only after a license/compatibility check.
9. Compare tracking outputs and add quality/confidence states.
10. Add 2D hand-device image-space relationships; do not claim physical touch coordinates.
11. Consider calibrated planar/3D pose only if there are sufficient geometric observations and a clear research need.
12. Integrate both feature streams and evaluate controlled synthetic tasks.

---

## 13. Decision log

| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | Start with per-frame hand geometry before temporal or ML models. | Establish interpretable measurements first. |
| 2026-12-19 | No ArUco or artificial fiducial markers. | User explicitly prefers natural markerless computer vision. |
| 2026-12-19 | Evaluate classical edges/contours and ORB/AKAZE before selecting a pretrained model. | Inspect the actual phone footage and avoid unnecessary dependencies. |
| 2026-12-19 | A detector box is not a pose; a segmentation mask is not a 3D pose; a rear-plane projection is not a confirmed touch point. | Prevent overclaiming the geometric outputs. |
| 2026-12-19 | Keep hand-only geometric features as an independent baseline. | They remain useful for comparison with future device-aware features. |

---

**End of feature_specification.md — Version 2.0**
