// One shared selection for the whole page (Lab 4 pattern: one source of truth, every view derives
// from it). Picking a genre in any chart, or in "Check your track", highlights it everywhere.
export const sel = $state({ genre: /** @type {string | null} */ (null) });

export function setGenre(g) {
  sel.genre = g || null;
}

export function clearGenre() {
  sel.genre = null;
}

/** Opacity for a mark that belongs to genre `g`: dim everything except the selected genre. */
export function genreOpacity(g, dim = 0.4) {
  return !sel.genre || sel.genre === g ? 1 : dim;
}
