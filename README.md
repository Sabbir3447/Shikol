# Research-to-implementation: Robust Digit Recognition

**AI4BD Research Lab — Student Research Intern, 24-hour assessment**

## Research question

How can a lightweight AI model remain reliable when its input becomes noisy?

### Research reference

Bishop, C. M. (1995). “Training with Noise is Equivalent to Tikhonov Regularization.” *Neural Computation*, 7(1), 108–116.  
https://doi.org/10.1162/neco.1995.7.1.108

Bishop analyzes the relationship between training with input noise and regularization. The relevant intuition is that training examples perturbed around their original values can encourage a model to be less sensitive to small input changes.

### Hypothesis

Training logistic regression on the original clean training set plus clipped Gaussian-noisy copies will improve accuracy on noisy handwritten digits compared with training on clean data alone, while retaining reasonable clean accuracy. This is a hypothesis, not a guaranteed outcome.

## Methodology

### Dataset and preprocessing

- Dataset: `sklearn.datasets.load_digits()` (1,797 8×8 grayscale digit images; no external download).
- Pixel values are divided by 16.0, then the 8×8 images are flattened to 64 features.
- The original dataset row number is retained as `case_id`.

### Split protocol

A stratified split is performed in two stages, both with `random_state=42`:

1. Reserve 20% as test (`test_size=0.20`).
2. Split 25% of the remaining 80% into validation (`test_size=0.25`).

This produces nominal 60/20/20 train/validation/test partitions. Case IDs are sorted within each partition.

### Controlled change

**Baseline:** `LogisticRegression(max_iter=1000, random_state=42)` trained only on clean training samples.

**Proposed:** the same logistic-regression configuration trained on the clean training samples concatenated with one noisy copy of each training sample. Noise is sampled from a zero-mean Gaussian distribution, clipped to `[0, 1]`, and uses the augmentation standard deviation selected on validation data. All other model settings remain unchanged.

The implementation tests augmentation standard deviations `0.10, 0.15, 0.20, 0.25, 0.30`. It selects the value with the highest noisy-validation accuracy; ties are resolved in favor of the smaller standard deviation. This grid and tie-break are declared in code.

### Evaluation noise

Validation and test noise are generated separately. Each split gets a fresh `np.random.default_rng(42)`, Gaussian noise with mean 0 and standard deviation 0.20, and clipping to `[0, 1]`. Both models receive the same clean and noisy arrays for each split.

### ACCEPT / REVIEW threshold

The proposed model's threshold is selected using noisy validation predictions only. The code considers confidence values observed on validation and chooses the threshold that **maximizes the number of ACCEPTed cases while keeping the error rate among ACCEPTed cases at or below 5%**. If no non-empty accepted set satisfies the constraint, it sets the threshold to `1.0`; the printed accepted count makes the resulting behavior visible. The threshold is frozen before test evaluation.

Confidence is the maximum predicted class probability from logistic regression. It is a model score, not a guarantee that a prediction is correct or a formally calibrated probability.

### Latency

After one warm-up call, the code times `predict_proba` for the first 20 clean validation images individually using `time.perf_counter()`. The reported mean is CPU inference latency in milliseconds per image; it excludes data loading and model training.

## Results

Run the experiment locally and replace every placeholder below with the exact printed measurement. Do not report unmeasured values.

| Method | Validation accuracy (clean) | Validation accuracy (noisy) | Test accuracy (clean) | Test accuracy (noisy) | Mean latency (ms/image) |
|---|---:|---:|---:|---:|---:|
| Baseline | 0.9722 | 0.9139 | 0.9556 | 0.9222 | 0.0910 |
| Proposed | 0.9750 | 0.9333 | 0.9556 | 0.9333 | 0.5528 |

### Proposed-model validation review statistics

- Selected augmentation standard deviation: 0.20
- Selected confidence threshold: 0.499397
- Noisy validation cases sent to REVIEW: 23 / 360
- Incorrect predictions among ACCEPTed noisy validation cases: 16 / 337 ACCEPTed (4.75%)

### Three validation examples

Actual local run (case 77 is a baseline error):

```text
case_id true | baseline clean pred/conf | proposed clean pred/conf | baseline noisy pred/conf | proposed noisy pred/conf | decision
    77    2 |  1/0.781 |  1/0.867 |  7/0.450 |  7/0.529 | ACCEPT
     1    1 |  1/0.992 |  1/0.997 |  1/0.979 |  1/0.993 | ACCEPT
     7    7 |  7/0.991 |  7/0.998 |  7/0.958 |  7/0.984 | ACCEPT
```

### Product demo outputs

Actual local run:

```text
Product demo A — clean:
{'predicted_digit': 7, 'confidence': 0.9999456678515362, 'decision': 'ACCEPT'}

Product demo B — noisy/uncertain:
case_id=17, true=7, result={'predicted_digit': 7, 'confidence': 0.4670963723401323, 'decision': 'REVIEW'}

Product demo C — invalid input:
ValueError: image values must be in [0, 1].
```

### Interpretation

On this run, the proposed model improved noisy validation accuracy from 0.9139 to 0.9333 and noisy test accuracy from 0.9222 to 0.9333. Clean validation accuracy also increased slightly (0.9722 to 0.9750), while clean test accuracy was unchanged at 0.9556. The measured results support the hypothesis on this split and this synthetic noise setting. The threshold sent 23/360 noisy validation cases to REVIEW; 16 of the 337 accepted cases were incorrect (4.75%), meeting the validation selection constraint. This is a validation-set observation, not a guarantee about test or deployment error. Proposed-model latency was higher in this local timing run, so robustness came with a measurable inference-time trade-off in this environment.

## Practical trade-offs and limitations

- Noise augmentation adds training data and training time, but inference still uses one fitted logistic-regression model.
- Gaussian noise may improve robustness to this particular synthetic corruption, but it may also reduce clean-image performance or fail to help.
- The confidence threshold trades coverage for caution: a stricter threshold sends more cases to REVIEW and can reduce errors among accepted validation cases.
- The 8×8 `load_digits` dataset is a small, low-resolution benchmark of isolated handwritten digits. It does not represent document layouts, text lines, varied fonts, real scanner/camera artifacts, skew, blur, compression, handwriting diversity, segmentation errors, or multi-character OCR.
- The validation error constraint is estimated from a finite sample and is not a statistical guarantee on future data.
- Only one random split and one synthetic noise family/severity are evaluated. The result does not establish performance under distribution shift.

### What remains untested

Real document images; other noise distributions and severities; blur, rotation, skew and occlusion; calibration of confidence; repeated split or cross-validation uncertainty; alternative augmentation counts; multiclass document segmentation; and deployment on target hardware.

## Reproducibility

### Requirements

- Python 3.9 or newer
- NumPy
- scikit-learn
- CPU only; no GPU or external dataset download

Install:

```bash
python -m pip install numpy scikit-learn
```

Run from this directory:

```bash
python experiment.py
```

The script prints split sizes, selected augmentation standard deviation, selected threshold, the four accuracy measurements and latency for each model, review statistics, three validation cases, and three product-demo checks.

`inference.py` exposes `DigitRecognizer`. Construct it with an already fitted classifier and the frozen threshold; call `predict()` with a normalized `numpy.ndarray` of shape `(8, 8)`. It validates type, shape, finite values and the `[0, 1]` range. It does not retrain.

## AI-use disclosure

AI assistance was used to help structure and draft the code and documentation and to reason about the experimental protocol. The experiment must be executed locally by the submitter; all reported metrics, case IDs, predictions, latency measurements and demo outputs must come from that local run and be checked before submission. No fabricated measurements should be inserted. The submitter should be able to explain and modify the code independently during the technical discussion.
