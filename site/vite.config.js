import { defineConfig } from "vite";
import { svelte } from "@sveltejs/vite-plugin-svelte";

export default defineConfig({
  plugins: [svelte()],
  // relative asset paths, so dist/ works from any sub-folder (e.g. GitHub Pages)
  base: "./"
});
