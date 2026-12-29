# Leafmark · Phase 9

[View the live popup gallery](https://leafmark-phase-9.vercel.app/)

Use **Preview state** to explore eight states with sample data. Choose
**Offline** and press **Retry now** to simulate recovery. Choose **Key rejected**
and press **Use demo key** to try key replacement. Reset clears the demo history.

For real captures, install the extension and start the local API. The popup
shows the source and character count. Use the copy icon to copy the preview.
If the server was offline, restart it and choose **Retry now** or wait for
the automatic retry. Check **Recent captures** for the delivery result.

Save a selection or the page title from Chrome into a local SQLite reading
list. FastAPI mirrors each capture to Supabase and retries temporary failures.

1. Follow the [setup, Load unpacked instructions and API examples](backend/README.md).
2. Read the [annotated failure test and proof of remote writes](docs/failure-test-log.md).
3. See the [verification log](docs/verification-log.md) for the separate stub and live results, DNS workaround and follow-up check.
4. See the [AI assistance declaration](docs/ai-use.md).

Chrome loads only `extension/`. The optional [React gallery](popup-prototype/)
uses the same popup stylesheet and sample data. It never asks for credentials.
Run `npm ci`, `npm test`, `npm run build` and `npm run dev` inside
`popup-prototype/` with Node 22.12+ or 24+. The gallery can be built locally
before deployment so its sibling CSS is available. The packaged Chrome
extension has no React dependency or build step.
