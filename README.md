# Kodiaq Intelligence V2

**2.0.0-alpha.1** is the independent baseline of the Kodiaq OBD dashboard, derived from commit `e7d2f3d`. It includes Web Serial diagnostics, trip and fuel logging, health scans, GPS, road recording, trip maps, Demo and the on-device vehicle simulator. Python 3 serves the static app with no frontend build.

## Run locally

Run `./start.sh` and open <http://127.0.0.1:8422/kodiaq-obd-v2/>. Stop the server with Ctrl+C. The launcher serves only the application assets. Use the same URL across sessions to retain your local trips.

For the simulator, open **Log**, tap the version five times within four seconds, select **Enter simulation mode**, choose a scenario and press **Connect**. **Leave simulation** clears simulated vehicle data. **Demo** on the Drive tab provides a quick dashboard preview.

## Pixel testing over HTTPS

Use the computer's private IPv4 address reachable from the phone on the same Wi-Fi. For example, if the address is `192.168.1.25`, run:

```bash
./make-dev-cert.sh 192.168.1.25
./start.sh --bind 192.168.1.25 --port 8443 \
  --cert .local/tls/192.168.1.25.crt --key .local/tls/192.168.1.25.key
```

The script uses OpenSSL to generate a project-local test CA and a 90-day certificate for that IP. To trust it on the Pixel, transfer only the public `.local/tls/ca.crt` to the phone, use Android Settings to install it as a CA certificate, then open `https://192.168.1.25:8443/kodiaq-obd-v2/` in Chrome. Remove the test CA on the phone after testing. The private key stays on the computer. No trust store is changed by the script. Physical adapter testing requires the ignition on, the iCar2 awake and paired, and a browser/device exposing the required serial transport.

## Regression suite

Use Python 3.12 with venv support and the Playwright Chromium build:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
PLAYWRIGHT_BROWSERS_PATH="$PWD/.local/browsers" .venv/bin/playwright install chromium
tests/run.sh
```

Baseline measured on 28 November 2026 with Playwright 1.65.2 and headless Chromium: the untouched parent passed 21 suites (1,731 checks). V2 passed 22 suites (1,739 checks), including the new isolation and offline-recovery regression. Physical Pixel and adapter verification is pending.

The full suite includes the real-time engine cycle, nine vehicle scenarios, CSV replay, emulator command parity, mobile layouts, service-worker updates and same-origin isolation. Screenshots go to `tests/out/`. Optional network services are stubbed in the regression suite.

## Storage and Pages

The deployment target is <https://5w00sh.github.io/kodiaq-obd-v2/>. Its manifest id and worker scope use `/kodiaq-obd-v2/`. V2 uses `ki_v2_` local/session keys, the `ki_v2_road` database, a path-scoped road-mapping cookie and `kodiaq-intelligence-v2-shell-` caches. The simulator uses `ki_v2_sim_` vehicle storage. The worker precaches the app and Leaflet. External map tiles require connectivity. Browser storage is specific to each origin, so the local, LAN and Pages URLs each have their own trip history.

GitHub Pages project sites under the same hostname share a browser origin. V2 cleans up only its own cache family. The inherited V1 worker deletes other cache names when it activates. A future V1 activation or clearing origin data in Chrome can remove V2 offline assets too. V2 rebuilds a missing shell on its next online launch.

After owner approval, create or select the separate `5w00sh/kodiaq-obd-v2` repository, push this baseline to its `main` branch, and set **Settings → Pages → Source** to **GitHub Actions** there. As the owner, run **Publish approved V2 baseline** on `main` and select the publish checkbox. The workflow runs the regression suite and deploys only the static app assets and Leaflet licence. Ordinary pushes do not publish. The original repository and its Pages settings are outside this workflow.
