import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App";

function initOptionalAnalytics(): void {
  const goatCounterUrl = import.meta.env.VITE_GOATCOUNTER_URL?.trim();
  if (goatCounterUrl) {
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://gc.zgo.at/count.js";
    script.dataset.goatcounter = goatCounterUrl;
    document.head.appendChild(script);
  }

  const cfBeaconToken = import.meta.env.VITE_CF_BEACON_TOKEN?.trim();
  if (cfBeaconToken) {
    const script = document.createElement("script");
    script.defer = true;
    script.src = "https://static.cloudflareinsights.com/beacon.min.js";
    script.dataset.cfBeacon = JSON.stringify({ token: cfBeaconToken });
    document.head.appendChild(script);
  }
}

initOptionalAnalytics();

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>
);
