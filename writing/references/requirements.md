# Verifiable requirements

## State one obligation

Use the project's requirement vocabulary. Preserve the force of each
obligation, permission and recommendation. Give each obligation a stable ID.
Keep rationale and verification outside the normative sentence.

Use a state for a condition that persists and an event for a trigger.
Include only clauses that affect the result.

```text
While <state>, when <event>, <system> shall <observable response>.
```

Split responses that can fail independently. Prefer externally observable
behavior. Specify an implementation only when the source requires it.

## Map boundaries before drafting

Match each condition to the precise result the source gives it.
Check below, at and above each limit. Leave unspecified outcomes open.
A limit alone supplies no response code, message or side effect.

For a performance target, identify the workload, statistic, time window
and measurement points. Keep unapproved targets outside the requirements.

## Example

**Policy**

A booking lasts at most 60 minutes. For a request of exactly 60 minutes,
the scheduler displays `FULL_SLOT`. A longer request returns `TOO_LONG` and sends no confirmation.

**Requirements**

- B1. The scheduler shall allow at most 60 minutes per booking.
- B2. For exactly 60 minutes, the scheduler shall display `FULL_SLOT`.
- B3. For more than 60 minutes, the scheduler shall return `TOO_LONG`.
- B4. For more than 60 minutes, the scheduler shall send no confirmation.

**Acceptance checks**

Submit each row as a separate, otherwise valid request. Monitor confirmation
events for that request throughout processing.

| Duration | Expected result | Covers |
|---|---|---|
| 59 minutes | Within the duration limit. The policy specifies no label. | B1 |
| 60 minutes | Within the limit. The display shows `FULL_SLOT`. | B1, B2 |
| 61 minutes | No booking over the limit. The response is `TOO_LONG`. No confirmation send event for this request. | B1, B3, B4 |

## Reader check

Can two reviewers reach the same verdict from the source, setup, stimulus
and observable result? Use a compact mapping when checks share a setup.
Say whether each row starts fresh or continues from the previous row.
For example, to check a fifth attempt, keep the count from the first four.

Call out a counterexample only when it helps distinguish pass from fail.
For B4, a confirmation that the system sends and then recalls still fails.
A final snapshot alone cannot prove that an event never occurred.

- [EARS](https://alistairmavin.com/ears/) shows how a state differs from a trigger.
- [NASA Appendix C](https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/)
  separates obligations from rationale. [Appendix D](https://www.nasa.gov/reference/appendix-d-requirements-verification-matrix/)
  connects each ID to verification.
- [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.6)
  ties a specific response to a required header. Use the
  [BCP 14 convention](https://www.rfc-editor.org/rfc/rfc8174.html)
  only where the specification adopts it.
