# Requirements

This section defines what LinkScope must do (functional requirements) and the qualities it must demonstrate (non-functional requirements). Every requirement is written to be verifiable as pass or fail.

## 1. Functional Requirements

### 1.1 User-Facing Functional Requirements

| ID | Requirement |
| :---: | :--- |
| UFR-1 | The user can import a telemetry CSV file from their local device. |
| UFR-2 | The user is shown a clear error message when a file is invalid, empty, or has missing columns. |
| UFR-3 | The user can filter data by time range, entity identifier (`entity_id` or `entity_type`), and metric. |
| UFR-4 | The user can view a selected metric over time as a chart. |
| UFR-5 | The user can view summary statistics (min, max, mean, median, 95th percentile) for a selected metric and time range. |
| UFR-6 | The user can configure a threshold rule for a metric and view resulting alerts grouped into incidents per entity with start time, end time, and duration. |

### 1.2 System Functional Requirements

| ID | Requirement |
| :---: | :--- |
| SFR-1 | The system shall read CSV files from local storage and parse them without requiring a network connection. |
| SFR-2 | The system shall validate each file before analysis and reject structurally invalid files (empty, unreadable, or missing required columns such as `timestamp`, `entity_id`, `metric`, and `value`) with a descriptive error. |
| SFR-3 | The system shall normalize timestamps to UTC ISO 8601 and convert numeric values to numbers, recording row-level validation issues for rows that cannot be converted while continuing to process valid rows. |
| SFR-4 | The system shall calculate min, max, mean, median, and 95th percentile for any selected metric and time range. |
| SFR-5 | The system shall evaluate observations against a configured threshold rule (including comparison direction and inclusive/exclusive boundary) and emit an alert recording timestamp, entity, metric, value, and rule/threshold. |
| SFR-6 | The system shall group alerts per entity in chronological order when consecutive alerts fall within a configured time gap, setting start time to the first alert, end time to the last alert, and duration to `end - start`. |
| SFR-7 | The system shall group validated measurements by entity identifier and sort observations chronologically within each group prior to metric calculation and detection. |

## 2. Non-Functional Requirements

| ID | Quality | Requirement | How It Is Tested |
| :---: | :--- | :--- | :--- |
| NFR-1 | Repeatability | Running the same analysis twice on the same file and settings shall produce identical statistics, alerts, and incidents. | Run the analysis twice on identical inputs and verify outputs match. |
| NFR-2 | Clear error reporting | Every error message and validation issue shall state what went wrong and, where applicable, the file name, row number, and column name. | Trigger each file-level error and row-level issue and verify required fields appear. |
| NFR-3 | Maintainability | Ingestion, validation, grouping, metrics, detection, incident analysis, and reporting shall be cleanly separated with automated unit tests for core logic. | Inspect the project structure and run the automated test suite. |
| NFR-4 | Offline operation | All features shall work without a network connection. | Disable network access and run all supported workflows. |
| NFR-5 | Performance | A CSV file of 100,000 rows shall load and produce statistics within a defined time budget on a standard laptop. | Benchmark ingestion and analysis on a 100,000-row CSV dataset. |
| NFR-6 | Data integrity | The system shall never modify the original input file. | Compare file checksums before and after analysis. |
| NFR-7 | Usability | A new user shall be able to import a CSV file and view a chart within 5 steps without reading documentation. | Observe a first-time user complete the workflow in the desktop UI and count steps. |

## 3. Acceptance Criteria

| ID | Criterion |
| :---: | :--- |
| AC-1 | **Given** a valid CSV file containing observations for two different link identifiers, **when** the dataset is loaded, **then** the application shall keep both links in separate groups without mixing their measurements. |
| AC-2 | **Given** an empty CSV file, **when** the user imports it, **then** the application shall reject the file and display a message stating that the file is empty. |
| AC-3 | **Given** a CSV file missing the `value` column, **when** the file is loaded, **then** the application shall reject the file and name the missing column in the error message. |
| AC-4 | **Given** a CSV file where row 7 contains an unparseable timestamp, **when** the dataset is loaded, **then** the application shall flag row 7 as an issue and continue loading the remaining valid rows. |
| AC-5 | **Given** a metric with values `10`, `20`, `30`, `40`, and `50`, **when** summary statistics are requested, **then** the application shall report min `10`, max `50`, mean `30`, and median `30`. |
| AC-6 | **Given** an upper threshold of `100` on latency and a dataset with exactly three observations exceeding `100`, **when** alert detection runs, **then** the application shall emit exactly three alerts, each recording timestamp, entity, metric, value, and rule. |
| AC-7 | **Given** alerts at `10:00`, `10:01`, and `10:02` and a fourth alert at `11:30` for the same entity with a grouping gap of `5 minutes`, **when** incident analysis runs, **then** the application shall produce two incidents: one from `10:00` to `10:02` with duration `2 minutes`, and one starting at `11:30`. |
| AC-8 | **Given** the same CSV file and analysis settings, **when** the analysis runs twice, **then** both runs shall produce identical statistics, alerts, and incidents. |
| AC-9 | **Given** a CSV file, **when** analysis completes and the application exits, **then** the original file's contents shall remain unchanged. |