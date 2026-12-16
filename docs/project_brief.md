# LINKSCOPE: NETWORK PERFOMANCE & INCIDENT ANALYZER.

This project is intended for network engineers (maybe those in Network Operations Center) whose work revolves around reviewing exported telemetry of network equipment in some capacity.

## PROBLEM.

Most network telemetry analysis tools are locked behind third party tools belonging to given manufacturers. Moreover, most of this apps are tied to a stable internet connection with limits applicabilty when working remotely to quickly analyze extracted csv's.

## PROPOSED OUTCOMES.

A simple desktop app that offers a analysis engine to be used offline by users who need insights on networks related csv's that deal with telemetry.

With this said, the csv's are intended to be displayed into more understandable formats like charts for quick and easy analysis and information ingestion to simplify complexities of dense csv's. 

## LIMITATIONS.

This project does not aim to fetch live data from network equipment or offer gateways to them. Moreover, project is built around openly available datasets thus not tuned to one manufacturers format or another. Moreover, project does not aim to give users the root cause of issues in the network.

## MEASUREMENT VOCABULARY.

|**TERM**| Definition.|
|---------|------------|
|**OBSERVATION**|One recorded result at a particular time.|
|**SAMPLE**|A collection of observations selected for analysis.|
|**METRIC**|A precisely described quantity being measured or calculated.|
|**STATISTIC**| A summary calculated from a collection of values.|
|**ALERT**|A quick notice to indicate a given threshold was met,exceeded or not met.|
|**INCIDENT**|A group of related alerts that occured at a given period of time.|

## REQUIREMENTS.

This document lists what LinkScope must do (functional requirements) and the qualities it must have (non-functional requirements). Every requirement is written so it can be checked as pass or fail.

### 1. Functional Requirements

#### 1.1 User-Facing Functional Requirements

|ID | Requirement |
|:----:|-------------|
| UFR-1 | The user can import a telemetry CSV file from their local device. |
| UFR-2 | The user is shown a clear error message when a file is invalid, empty, or has missing columns. |
| UFR-3 | The user can filter data by time range and by device or metric. |
| UFR-4 | The user can view a selected metric over time as a chart. |
| UFR-5 | The user can view summary statistics (min, max, mean, median, 95th percentile) for a selected metric and time range. |
| UFR-6 | The user can set a threshold for a metric and see the resulting alerts grouped into incidents with start time, end time, and duration. |

#### 1.2 System Functional Requirements

| ID | Requirement |
|:----:|-------------|
| SFR-1 | The system shall read CSV files from local storage and parse them without requiring an internet connection. |
| SFR-2 | The system shall validate each file before analysis and reject files that are empty, unreadable, or missing required columns (timestamp, metric, value), returning a descriptive error. |
| SFR-3 | The system shall convert timestamps to a single standard format (for example, ISO 8601) and numeric values to numbers, flagging any rows that cannot be converted. |
| SFR-4 | The system shall calculate min, max, mean, median, and 95th percentile for any selected metric and time range. |
| SFR-5 | The system shall generate an alert for every observation that crosses a user-defined threshold, recording its timestamp, metric, value, and threshold. |
| SFR-6 | The system shall group alerts into incidents when they occur within a configurable time gap, and calculate each incident's start time, end time, and duration. |

### 2. Non-Functional Requirements

| ID | Quality | Requirement | How it is tested |
|:----:|---------|-------------|------------------|
| NFR-1 | Repeatability | Running the same analysis twice on the same file and settings shall produce identical statistics, alerts, and incidents. | Run twice, compare outputs, expect no difference. |
| NFR-2 | Clear error reporting | Every error message shall state what went wrong and, where applicable, the file name and row or column involved. | Trigger each error and check the message contains those details. |
| NFR-3 | Maintainability | Parsing, statistics, alerting, and display shall be in separate modules, and each module's core functions shall have automated unit tests. | Inspect the structure; run the test suite and confirm it passes. |
| NFR-4 | Offline operation | All features shall work with no network connection. | Disable the network and run every feature. |
| NFR-5 | Performance | A CSV file of 100,000 rows shall load and produce statistics in under 10 seconds on a standard laptop. | Time the operation on a generated 100,000-row file. |
| NFR-6 | Data integrity | The system shall never modify the original CSV file. | Compare the file checksum before and after analysis. |
| NFR-7 | Usability | A new user shall be able to import a file and view a chart within 5 steps, without reading documentation. | Observe a first-time user performing the task and count steps. |

### 3. Acceptance Criteria

| ID | Criterion |
|:----:|-----------|
| AC-1 | **Given** a valid CSV file containing observations for two different link identifiers, **when** the dataset is loaded, **then** the application must preserve both links as distinct groups and must not mix their measurements. |
| AC-2 | **Given** an empty CSV file, **when** the user imports it, **then** the application must reject the file and display a message stating that the file is empty. |
| AC-3 | **Given** a CSV file with no `value` column, **when** the file is loaded, **then** the application must reject it and the message must name the missing column. |
| AC-4 | **Given** a CSV file in which row 7 contains a timestamp that cannot be parsed, **when** the dataset is loaded, **then** the application must flag row 7 as invalid and must continue to load the remaining valid rows. |
| AC-5 | **Given** a metric with the values 10, 20, 30, 40, and 50, **when** summary statistics are requested, **then** the application must report min 10, max 50, mean 30, and median 30. |
| AC-6 | **Given** a latency threshold of 100 ms and a dataset in which exactly three observations exceed 100 ms, **when** the alert analysis is run, **then** exactly three alerts must be produced, each recording its timestamp and value. |
| AC-7 | **Given** three alerts at 10:00, 10:01, and 10:02 and a fourth alert at 11:30, with a grouping gap of 5 minutes, **when** incidents are generated, **then** two incidents must be produced: one from 10:00 to 10:02 (duration 2 minutes) and one starting at 11:30. |
| AC-8 | **Given** the same CSV file and the same threshold settings, **when** the analysis is run twice, **then** both runs must produce identical statistics, alerts, and incidents. |
| AC-9 | **Given** a CSV file, **when** the file is analyzed and the application is closed, **then** the file's contents must be unchanged from before the analysis. |

## Architecture Notes

LinkScope is organised as a pipeline. Each stage has one responsibility, so a change in one area (for example, a new alert rule) does not force changes in unrelated areas (for example, CSV reading).

This is a design sketch. No modules exist yet beyond what the current code needs, and none should be created until a stage is actually being built.

### 1. Pipeline Overview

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

### 2. Stage Details

| Stage | Input | Output | Must not be responsible for |
| --- | --- | --- | --- |
| **Input reader** | A file path to a CSV or JSON file. | Raw record mappings (one dictionary per row, values still as text). | Deciding whether values are valid or converting them to numbers or timestamps. |
| **Validation / normalization** | Raw record mappings. | Valid measurements in a consistent form, plus a list of issues (file, row, column, reason). | Reading files from disk, or deciding what counts as an alert. |
| **Grouping** | Valid measurements. | Per-link sequences of observations, ordered by time. | Calculating statistics or applying thresholds. |
| **Metrics** | A per-link sequence (or a time-filtered slice of one). | Metric summaries: min, max, mean, median, 95th percentile, observation count. | Deciding whether a value is "bad", or choosing how results are displayed. |
| **Detection** | Observations or sequences, plus configured rules (for example, a latency threshold). | Alert records (timestamp, link, metric, value, rule). | Grouping alerts into incidents, or formatting alert messages for display. |
| **Incident analysis** | Alert records, plus the configured grouping gap. | Incident records (links involved, start, end, duration, alert count). | Creating alerts, or guessing the root cause of an incident. |
| **Reporting** | Metric summaries, alerts, incidents, and validation issues. | A user-facing report in the terminal, as JSON, or as HTML. | Calculating or changing any result. It only presents what it is given. |

### 3. Why These Boundaries

Each boundary separates things that change for different reasons.

| If this changes... | Only this stage changes |
| --- | --- |
| A new file format is supported (for example, JSON) | Input reader |
| A new rule for a valid timestamp | Validation / normalization |
| Percentile calculation method is replaced | Metrics |
| A new alert rule (for example, packet loss above 2%) | Detection |
| Incidents should merge across links | Incident analysis |
| HTML report is restyled | Reporting |

It also makes testing simple. The metrics stage can be tested with a hand-written list of numbers, with no files involved. Detection can be tested with a few made-up observations. Reporting can be tested with fixed example results.

### 4. Rules for Keeping Boundaries Useful

1. **Pass plain data between stages.** Stages exchange simple records (lists, dictionaries, or small data classes), not open files or shared global state.
2. **Collect issues, don't hide them.** Validation returns issues alongside valid data, so bad rows are reported rather than silently dropped.
3. **Keep the original file untouched.** Only the input reader opens it, and only to read.
4. **Create a module when a stage is built.** A stage becomes its own file when there is real code for it, not before. Until then, it is only a row in the table above.
5. **Merge stages if the split stops helping.** If two stages always change together and are never tested apart, combining them is acceptable. The boundary exists to isolate a responsibility, not to add files.

### 5. Traceability to Requirements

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

