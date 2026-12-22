# Conversation

Answer the question first. If the evidence settles it, stop there.
For an uncertain result, state what remains unknown, give the strongest
evidence and name the check that would settle it. A missing record alone
cannot tell you whether the event occurred.

In a progress update, give only the change since the last report.
Mention a blocker or next action when it affects the reader.

## Example

The reader asks whether a release is live. The build passed.
The deployment log has no entry for this version.

**Unsupported**

> The release didn’t deploy.

**Supported**

> I can’t confirm it’s live. The build passed, but the deployment log
> has no entry for this version. Check the version on the running service.

## Reader check

Would the answer still be true if the missing record appeared later?
Distinguish a suggested check from work you started or promised.

Study [GOV.UK on message previews](https://www.gov.uk/service-manual/design/sending-emails-and-text-messages).
Use the first line to answer the reader even when the rest is hidden.
