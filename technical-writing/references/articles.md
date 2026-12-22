# Articles

## Build the opening from evidence

Choose a real puzzle, observation or decision. Put enough evidence beside
it for the reader to see why it matters. A question works when the next
paragraph starts to answer it. Cut a question that could open any article.

Follow the investigation. Show the measurement, explain its boundary,
then draw the conclusion it supports. Distinguish a single trace from a
distribution. Give the reader a discovery or a concrete next question.
Cut promises about what the article will explain. If the brief asks for
an opening, leave the rest of the argument for the body.

## Example

**Weak**

> Performance is important. We learned a valuable lesson about measurement.

**Opening**

> Our dashboard showed a median query time of 38 ms. Engineers kept
> telling us search felt slow. How could both be right?
>
> We started the clock at the last keystroke. One search took 640 ms
> to show a result. The browser spent 500 ms waiting to send the request.
> Our dashboard clock started when the server received it.

The second paragraph answers the question by moving the start of the timer.
Subtracting the median from one trace would give a misleading estimate.

Without a baseline, report the measured time and leave the change unknown.
“We have no earlier timing” describes the evidence. “We never ran the test”
adds a claim about what the team did.

## Match a supplied sample

Identify two observable choices. For example, the author opens with a
failed prediction and switches to first person for the experiment.
Apply those choices to the new evidence. Preserve deliberate contractions
and sentence patterns when they fit. Never invent a personal experience,
quotation or result. Use first person only for a supported perspective.

## Reader check

Can the reader explain the discovery and point to the evidence for it?
Remove a paragraph that adds no event, evidence or explanation.

- [Julia Evans on DNS](https://jvns.ca/blog/2023/07/28/why-is-dns-still-hard-to-learn/).
  Trace how a question about learning leads to concrete examples of hidden state.
- [Profiling Go Programs](https://go.dev/blog/pprof). Follow one profile
  through a code change and a new measurement.
- [Gopen and Swan](https://www.cs.tufts.edu/comp/150FP/archive/george-gopen/sci.html).
  Open with a familiar idea. End with the new information the reader needs.
