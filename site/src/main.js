import { mount } from "svelte";
import App from "./App.svelte";
import "./app.css";

// intro: true so the charts' `in:` transitions play on first load (the old D3 enter animations)
export default mount(App, { target: document.getElementById("app"), intro: true });
