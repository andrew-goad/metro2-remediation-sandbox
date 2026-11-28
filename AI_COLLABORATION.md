# Why Andrew challenged two proposed credit-record deletions

On April 1, 2026, Andrew showed ChatGPT two synthetic accounts the SQL had marked for deletion. Both showed a charge-off followed by months of improving payments. Deleting either tradeline would remove the borrower’s entire history for that account, including the months before the bank’s error. Andrew supplied the original payment histories, both impact windows and the proposed decisions. ChatGPT traced the error to a rule that treated the absence of a confirmed cure as evidence that the charge-off remained unresolved. [Inspect account 327 in the 1,000-account replay](https://andrew-goad.github.io/metro2-remediation-sandbox/index.html#account=327)

## Why the order of the months mattered

On March 30, Andrew had challenged a simulated jump from current to 180 or more days past due in one month. ChatGPT proposed advancing through the intervening delinquency levels. The released generator places a sequence of monthly payment codes on each account’s timeline. The resulting payment history profile (PHP) lets a reviewer follow the approach to a charge-off and see what happened afterward. [Generator patterns](src/module_01_metro2_synthetic_portfolio_generator.sql#L629)

That day Andrew also challenged a deletion proposal from Gemini. He wrote, “it should be a full php cleanup because it had a reversal.” He went further and proposed protecting any account that had ever reversed a charge-off. Gemini suggested detecting a return to a numeric payment code and permanently excluding the account from deletion. On April 1, ChatGPT proposed looking for a return after the **most recent** severe event. Andrew later made the boundary explicit. A second severe event during continuing credit impact reopens the deletion decision. The released SQL applies that rule, and a separate test follows a reversal, a second severe event and a second reversal. [Treatment requirement](BUSINESS_REQUIREMENTS.md#br-06) · [SQL decision](src/module_02_metro2_remediation_engine.sql#L936) · [Repeated-event test](tests/rolling_review_controls.py#L23)

## What the reviewer could decide on account 327

The 1,000-account replay preserves all 22 original months Andrew supplied on April 1. Its October 1 reporting snapshot contains payment history through September 2025.

| Period | Original evidence and proposed action |
| --- | --- |
| Dec 2024–Jan 2025 | The bank issue ran for two months. October and November’s earlier late marks stay on the record. |
| Mar–Apr 2025 | March recorded a charge-off (`L`). April’s `5` still meant 150–179 days late. In the sandbox, that return to a numeric code establishes reversal. |
| Oct 1, 2025 snapshot | Retain the tradeline. Credit impact runs from December through September. Suppress nine adverse marks from December through August. September is the only current month since the bank issue, so cure remains unconfirmed. |
| Nov 1, 2025 next review | Request October’s original payment record. Closing the review requires three consecutive original current months. |

## Who bears the uncertainty on account 17899?

December 2024’s late mark was accurate. A bank error affected January. As Andrew put it in the later ChatGPT review, “The bank issue broke the chain and introduced grey area.” The bank could no longer tell whether the borrower would have caught up in January. Andrew’s policy gives the borrower the benefit of that uncertainty.

At the observed February 1, 2025 cutoff, the sandbox retains December’s late mark, suppresses January’s mark and proposes current account status with an explicit clear of the active delinquency date. The file contains zero post-issue months. In a *hypothetical continuation*, February, March and April each record an original current payment code. May 1 is the first snapshot that can confirm that three-month cure. [Account 17899 in the 25,000-account study](https://andrew-goad.github.io/metro2-remediation-sandbox/scale/index.html#account=17899) · [Field 25 requirement](BUSINESS_REQUIREMENTS.md#br-08) · [Dated replay](tests/owner_case_controls.py#L139)

*Source note.* Andrew’s March 30 Gemini activity and his March 30 and April 1 ChatGPT conversation *Metro 2 Credit Reporting* document the early exchanges. His account 17899 explanation and his clarification about a second severe event come from the later portfolio build discussion.
