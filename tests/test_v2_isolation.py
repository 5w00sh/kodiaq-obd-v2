"""Run the PWA at the Pages mount beside sentinel V1 storage in a fresh browser."""
import sys
import threading
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from common import ROOT, check

sys.path.insert(0, str(ROOT))
from dev_server import AppHandler, SCOPE

with ThreadingHTTPServer(("127.0.0.1", 0), AppHandler) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.goto(origin + "/kodiaq-obd/")  # sibling on the same origin
    page.evaluate("""async () => {
      localStorage.kobd_trips = 'V1 trips';
      localStorage.kobd_sim_trips = 'V1 simulator';
      sessionStorage.kobd_simMode = '1';
      document.cookie = 'kobd_roadMap=1; path=/';
      await new Promise(resolve => {
        const req = indexedDB.open('kobd_sim_road');
        req.onsuccess = () => {req.result.close(); resolve()};
      });
      const cache = await caches.open('kodiaq-obd-v21');
      await cache.put('/kodiaq-obd/', new Response('V1 shell'));
      await caches.open('kodiaq-intelligence-v2-shell-old');
    }""")
    page.goto(origin + SCOPE)
    page.wait_for_function("navigator.serviceWorker.controller !== null")
    check(page.evaluate("!SIM && !RR.on && store.get('trips', null) === null"), "V2 starts with independent preferences, trips and simulator")
    check(page.evaluate("navigator.serviceWorker.ready.then(r => r.scope)") == origin + SCOPE, "worker scope matches the V2 repository")
    check(page.evaluate("navigator.serviceWorker.getRegistration('/kodiaq-obd/').then(r => !r)"), "V1 lies outside V2 worker scope")
    check(page.evaluate("caches.keys().then(keys => !keys.includes('kodiaq-intelligence-v2-shell-old'))"), "obsolete V2 cache removed")
    check(page.evaluate("""async () => localStorage.kobd_trips === 'V1 trips' &&
        localStorage.kobd_sim_trips === 'V1 simulator' && sessionStorage.kobd_simMode === '1' &&
        document.cookie.includes('kobd_roadMap=1') &&
        (await indexedDB.databases()).some(x => x.name === 'kobd_sim_road') &&
        await (await (await caches.open('kodiaq-obd-v21')).match('/kodiaq-obd/')).text() === 'V1 shell'"""), "V1 data and shell survive V2 startup and activation")
    manifest = page.evaluate("fetch('manifest.json').then(r => r.json())")
    check(manifest["id"] == SCOPE and manifest["scope"] == manifest["start_url"] == "./", "installed identity and launch path are scoped to V2")
    page.evaluate("caches.delete('kodiaq-intelligence-v2-shell-2.0.0-alpha.1')")
    page.reload()  # recover on the next online launch after legacy V1 cache cleanup
    page.context.set_offline(True)
    page.reload()
    check(page.title() == "Kodiaq Intelligence V2" and page.evaluate("APP_VERSION") == "2.0.0-alpha.1", "V2 launches offline")
    check(page.evaluate("fetch('vendor/leaflet.js').then(r => r.text()).then(t => t.includes('Leaflet'))"), "map library is available offline")
    browser.close()
    server.shutdown()
