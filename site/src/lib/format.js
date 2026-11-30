import { format } from "d3";

// 3.2 (minutes) -> "3:12"
export function fmtMinSec(min) {
  const s = Math.round(min * 60);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

export const fmtInt = format(",");
export const fmtPct0 = format(".0%");
export const fmtPct1 = format(".1%");
export const fmtSigned3 = format("+.3f");
