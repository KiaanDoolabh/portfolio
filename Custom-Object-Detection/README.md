# Custom Object Detection with CI/CD

A YOLO object detector trained to recognise everyday objects (person, cat, dog) and two custom classes, **Daleks** and **lightsabers**. It runs in real time on a webcam stream, with a Jenkins pipeline that tests the code, trains the model and validates it. Team Project 2 for **ECEN 4273 – Software Engineering** at Oklahoma State University (Fall 2026).

> This is my copy of the team repository [JeremiahYoungA/ECEN4273_P2](https://github.com/JeremiahYoungA/ECEN4273_P2), with its full commit history and branches. One leaked API key has been redacted from the history.

## Goals

1. Detect common objects: person, cat and dog.
2. Detect the custom objects: Dalek and lightsaber.
3. Run in real time on a video stream, including an embedded target (Arduino UNO Q, ONNX/NCNN).
4. Reach mAP@0.5 ≥ 0.85 on the instructor's test set.
5. Use Jenkins jobs for unit tests, dataset builds, training and validation, with a choice of job and build.

## My part: the lightsaber dataset

| File | What it does |
|---|---|
| `scrape_images.py` | Downloads candidate images, skips reposts by perceptual hash, and logs every source so the dataset can be reproduced. A `--negatives` mode collects look-alikes (glow sticks, flashlights, neon and fluorescent tubes, LED bars, light painting) as background images. |
| `custom_dataset.py` | Builds the dataset: groups near-duplicate images so they can't leak across splits, creates fixed train/val/test splits (`splits.json`) and exports YOLO-format labels |
| `JenkinsFile.lightsaber_dataset` | Jenkins job that rebuilds the dataset |
| `review_labels.py` (branch [`lightsaber-review`](https://github.com/KiaanDoolabh/custom-object-detection/tree/lightsaber-review) of the standalone repo) | Runs the trained model over the labelled images and ranks likely labelling mistakes in an HTML report: box mismatches (IoU < 0.5), missed sabers, unlabelled detections, tiny or whole-image boxes. The test split is left out on purpose so the test score isn't inflated. |
| `tests/test_custom_dataset.py`, `tests/test_scrape_images.py`, `tests/test_review_labels.py` | pytest unit tests for the pipeline |

## Other parts (teammates)

`train.py`, `validate.py`, `prepare_dataset.py`, `webcam.py`, `annotate_mp4.py`, the other Jenkinsfiles, and the embedded/NCNN benchmarking were built mainly by Jeremiah Young, with contributions from Klayton Madole. The Dalek dataset is on the `daleks` branch.

## Running

```bash
pip install ultralytics opencv-python pillow pyyaml pytest
pytest tests/                                     # unit tests
python train.py                                   # train (see Jenkinsfiles for the parameters used)
python webcam.py                                  # live detection
python review_labels.py --model best.pt           # on the lightsaber-review branch
```

## Team

Jeremiah Young · Klayton Madole · Kiaan Doolabh
