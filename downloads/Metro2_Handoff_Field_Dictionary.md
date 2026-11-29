# Reading the monthly review CSV

Each row represents one open synthetic account at its reporting cutoff. The analyst CSV adds standard 17B applicability beside each explicitly named internal rating. The archive keeps the 24 source columns from the measured run. Import identifiers, account statuses, ratings and history strings as text to preserve leading zeros.

| Analyst column | Archived v1.0.0 column | How to read it |
| --- | --- | --- |
| `original_internal_modeled_payment_rating` | `original_payment_rating_17b` | Internal model value in the original source record. |
| `original_standard_17b_applicability_2020` | Added in the analyst CSV | Whether standard 17B applies to the original status. |
| `proposed_internal_modeled_payment_rating` | `proposed_effective_rating_17b` | Internal model value after the proposed treatment. |
| `proposed_standard_17b_applicability_2020` | Added in the analyst CSV | Whether standard 17B applies to the proposed status. |

For account **24064**, original and proposed statuses are 84 and 11. The internal ratings are 6 and 0. For **17899**, the statuses are 71 and 11 and the internal ratings are 1 and 0. Standard 17B takes a blank on both sides of both examples. The applicability columns contain explanatory text for an analyst. A downstream furnishing file requires verified source values and the applicable reporting specification.

The historical 2020 CRRG character layout, printed page 4-10, makes 17B conditional on status. The workbook and analyst CSV use the same rule on each side independently.

| Applicability entry | Meaning |
| --- | --- |
| Blank for this status | The historical layout takes a blank for this account status. |
| Required: verify rating from source | Historical status 05, 13, 65, 88, 89, 94 or 95 requires a rating. Verify the applicable value in servicing records. 05 was subsequently retired. |
| Required: modeled rating missing | The status requires a rating and the modeled value is absent. Obtain the source value. |
| Unknown: verify source status | Status is absent. Research the source before interpreting 17B. |
| Whole-account deletion instruction | DA or DF describes deletion of the whole tradeline. |

## The rest of the handoff

| Columns | Decision context |
| --- | --- |
| `account`, `review_reason`, `review_action` | Synthetic account key, reason review remains open and next action. |
| `bank_impact_start`, `bank_impact_end` | First and last month of the bank issue. |
| `credit_impact_start`, `credit_impact_through` | Months subject to review through this snapshot. Later original evidence may extend the end. |
| `reporting_as_of`, `latest_history_month` | Account status as of the reporting date and the most recent prior history month. |
| `original_status_17a`, `proposed_effective_status_17a` | Original and proposed account status. Use the corresponding side when interpreting 17B. |
| `original_php_newest_first`, `proposed_php_newest_first` | History profiles, with the prior reporting month in the leftmost position. |
| `post_impact_months`, `current_streak_start`, `current_streak_months`, `cure_months_required` | Original follow-up observed after the issue, current streak start and length, and the required number of consecutive current months. |
| `next_history_month` | Earliest additional original performance needed to revisit the case. |
| `proposed_treatment`, `internal_fields_to_clear` | Engine treatment and explicit internal clear instructions. A proposed blank field alone does not establish a clear. |
| `original_dofd`, `proposed_effective_dofd` | Original and proposed effective date of first delinquency. |

[Field definitions and source context](https://andrew-goad.github.io/metro2-remediation-sandbox/index.html#reporting-clock) · [CDIA Metro 2 resources](https://www.cdiaonline.org/resources/furnishers-of-data-overview/metro2-information/)
