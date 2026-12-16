# Architecture Notes

LinkScope is organised as a pipeline. Each stage has one responsibility, so a change in one area (such as a new alert rule) does not force changes in unrelated areas (such as CSV reading).

This is a design sketch. No modules exist yet beyond what the current code needs, and none should be created until a stage is actually being built.

## 1. Pipeline Overview

```text
  CSV / JSON file
         │
         ▼
┌────────────────────────────┐
│        Input reader        │
└─────────────┬──────────────┘
              │  raw records
              ▼
┌────────────────────────────┐
│ Validation / normalization │
└──────┬──────────────┬──────┘
       │              │  issues
       │              └────────────────────────────────────────────┐
       │  measurements                                             │
       ▼                                                           │
┌────────────────────────────┐                                     │
│          Grouping          │                                     │
└─────────────┬──────────────┘                                     │
              │  per-link sequences                                │
              ▼                                                    │
┌────────────────────────────┐                                     │
│          Metrics           │─────────────┐                       │
└─────────────┬──────────────┘             │                       │
              │  summaries                 │                       │
              ▼                            ▼                       ▼
┌────────────────────────────┐   ┌───────────────────────┐   ┌──────────────┐
│         Detection          │──►│   Incident analysis   │──►│  Reporting   │
└────────────────────────────┘   └───────────────────────┘   └──────────────┘
                                       incident records

```

Data flows one way, left to right across the pipeline, from earlier stages to later ones. A stage reads outputs from prior stages and never reaches back into them.

## 2. Stage Details

| Stage | Input | Output | Must Not Be Responsible For |
| --- | --- | --- | --- |
| **Input reader** | A file path to a CSV or JSON file. | Raw record mappings (one dictionary per row, values still as text). | Deciding whether values are valid, or converting values to numbers or timestamps. |
| **Validation / normalization** | Raw record mappings. | Valid measurements in a consistent form, plus a list of issues (file, row, column, reason). | Reading files from disk, or deciding what counts as an alert. |
| **Grouping** | Valid measurements. | Per-link sequences of observations, ordered by time. | Calculating statistics or applying thresholds. |
| **Metrics** | A per-link sequence (or a time-filtered slice of one). | Metric summaries: min, max, mean, median, 95th percentile, and observation count. | Deciding whether a value is "bad", or choosing how results are displayed. |
| **Detection** | Observations or sequences, plus configured rules (such as a latency threshold). | Alert records (timestamp, link, metric, value, rule). | Grouping alerts into incidents, or formatting alert messages for display. |
| **Incident analysis** | Alert records, plus the configured grouping gap. | Incident records (links involved, start, end, duration, alert count). | Creating alerts, or guessing the root cause of an incident. |
| **Reporting** | Metric summaries, alerts, incidents, and validation issues. | A user-facing report in the terminal, as JSON, or as HTML. | Calculating or changing any result. It only presents what it receives. |

## 3. Why These Boundaries

Each boundary separates things that change for different reasons.

| If This Changes... | Only This Stage Changes |
| --- | --- |
| A new file format is supported (such as JSON) | Input reader |
| A new rule for a valid timestamp | Validation / normalization |
| Percentile calculation method is replaced | Metrics |
| A new alert rule (such as packet loss above 2%) | Detection |
| Incidents should merge across links | Incident analysis |
| HTML report is restyled | Reporting |

Clean boundaries also make testing straightforward:

* **Metrics:** Test with a hand-written list of numbers and no files.
* **Detection:** Test with synthetic observations and rule configurations.
* **Reporting:** Test with fixed example results.

## 4. Rules for Keeping Boundaries Useful

1. **Pass plain data between stages.** Stages exchange simple records (lists, dictionaries, or small data classes), not open file handles or shared global state.
2. **Collect issues, don't hide them.** Validation returns issues alongside valid data, so bad rows are reported rather than silently dropped.
3. **Keep the original file untouched.** Only the input reader opens it, and only to read.
4. **Create a module when a stage is built.** A stage becomes its own file when there is real code for it, not before. Until then, it is only a row in the table above.
5. **Merge stages if the split stops helping.** If two stages always change together and are never tested apart, combining them is acceptable. Boundaries exist to isolate responsibilities, not to add files.

## 5. Traceability to Requirements

| Stage | Supports |
| --- | --- |
| Input reader | UFR-1, SFR-1, NFR-4, NFR-6 |
| Validation / normalization | UFR-2, SFR-2, SFR-3, NFR-2 |
| Grouping | SFR-7, UFR-3 |
| Metrics | UFR-5, SFR-4 |
| Detection | UFR-6, SFR-5 |
| Incident analysis | UFR-6, SFR-6 |
| Reporting | UFR-4, NFR-2 |
| Whole pipeline | NFR-1 (repeatability), NFR-3 (maintainability) |


