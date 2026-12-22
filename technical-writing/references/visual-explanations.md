# Visual explanations

Write the reader's question first. Choose the display that lets the reader
answer it. Use a table for exact values, a line for change over time,
a timeline for elapsed time and a diagram for dependencies.

Place the comparison on a shared scale. Label units, population, period and
source near the values. Put exceptions and uncertainty beside the affected
mark. Give the main result in text for readers who cannot see the figure.

## Example

**Weak caption**

> The new process is faster.

**Question**

Where did the time go in one 12 minute build?

**Timeline specification**

Use one horizontal axis in minutes. Mark setup from minute 0 to 2,
compilation from 2 to 11 and packaging from 11 to 12.
Label each interval directly. Cite the build trace.

**Caption**

> Compilation took 9 of the 12 minutes in this build. We have no
> earlier trace for comparison.

## Reader check

Can the reader reconstruct the comparison from the labels and source?
Would a different denominator, missing baseline or omitted observation
change the conclusion? Distinguish measured results from projections.

- [Edward Tufte, Visual Explanations, chapter 2](https://www.edwardtufte.com/book/visual-and-statistical-thinking-displays-of-evidence-for-making-decisions/).
  Study the observations included in the Challenger comparison. Ask which
  omitted cases could change a decision.
- [Datawrapper on text in charts](https://www.datawrapper.de/blog/text-in-data-visualizations).
  Place units and explanations where readers inspect the data.
- [W3C target size examples](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).
  Draw the boundary and show which cases qualify for an exception.
