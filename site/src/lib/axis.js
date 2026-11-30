import { select, transition } from "d3";

/**
 * Action that lets d3-axis draw into a <g> that Svelte owns:
 *   <g class="axis" use:axis={{ axis: axisBottom(x) }} />
 * Options: `duration` animates later updates (e.g. when a chart switches mode),
 * `domain: false` removes the axis line.
 * Gridlines use the same action with `.tickSize(-w).tickFormat(() => "")`.
 */
export function axis(node, opts) {
  const draw = ({ axis: gen, duration = 0, domain = true }, animate) => {
    const g = select(node);
    // Use the imported `transition()` rather than bare `g.transition()`: d3 is marked
    // side-effect free, so the build drops d3-transition's selection patch unless it is referenced.
    if (animate && duration) g.transition(transition().duration(duration)).call(gen);
    else g.call(gen);
    if (!domain) g.select(".domain").remove();
  };
  draw(opts, false);
  return { update: next => draw(next, true) };
}
