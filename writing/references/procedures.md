# Procedures and recovery

Use [controlled technical English](rules.md) and strict mode for runbooks,
safety instructions and controlled errors. Put permissions, prerequisites
and warnings before the first affected action.

## Write the decision points

1. Check the starting condition before you change anything.
2. Name the source of each status. For example, use “If the tool reports
   `blocked`” when `blocked` is a status label.
3. Put one action in each numbered step. Keep commands exact.
4. After a change, check the new state. Specify which results end the
   procedure and which require help. Preserve any retry limit.

Keep short branches beside the check. A reader who follows a stop branch
must never reach the next command by accident.

## Example

**Weak**

> Check the destination and publish if it looks right.

**Procedure**

Publishing replaces the destination copy. Get the approved destination
and revision from the release owner. If a command fails, stop and
contact the release owner.

1. Run `atlas target show`.
   - If the output matches the approved destination, continue to step 2.
   - Otherwise, stop and contact the release owner.
2. Run `atlas publish` once.
3. Check the receipt.
   - If the destination and revision both match, stop. Publication succeeded.
   - Otherwise, stop and contact the release owner.

## Reader check

Trace each branch from the first check through the last possible action.
Can the operator repeat a costly action by mistake? Does a later check
handle an unexpected result? Include only actions and escalation paths
that the source authorizes. Never add a recovery policy from an example.
Raise a missing decision separately only if it blocks safe use.

- [GitHub's SSH check](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection)
  shows why the expected message matters even when the command exits with code 1.
- [Google's procedure guide](https://developers.google.com/style/procedures)
  shows where to put context, actions and results.
