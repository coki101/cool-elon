# COOL — One Word. Global Attention.
Version 0.2.0. Independent Solana memecoin landing, not an application or AI service. 
## Run
Node 22+; npm start (default port 3000). npm run build checks syntax; npm test runs HTTP, mint and landing checks.
## Configure
Edit public/config.json with official contractAddress, buyUrl, twitter and telegram. Keep empty until launch; Buy and Copy are disabled until a valid Solana public key is provided. Verify the mint and official purchase link before launch. Market data comes from DexScreener; missing data is not fabricated.
## Artwork and motion
Original independent mascot render and original logo/favicon retained. The mascot is composited with an SVG silhouette mask, animated breathing, subtle body tilt, cursor parallax and suit lights. This is not a new native 4K render or rigged 3D avatar; no facial rig is included. The planet is projected from procedural 3D spherical coordinates; city, satellite, rocket, metallic wordmark and feature artwork are original scalable vector geometry. No mockup screenshots or crops are used. Decorative signal chart is explicitly illustrative, not market data. Reduced-motion support and offscreen canvas suspension included.
## Render
Existing free Node web service: npm run build && npm test; npm start; /health endpoint. Automatic deployments from main.
