# COOL — single-page memecoin landing

Version 0.4.0: approved homepage only, including animated hero and four cards. No additional sections or mobile tab navigation. The Story and narrative cards link to the original post; the conversation card uses the configured X link when available. Buy buttons and contract copy depend on a valid Solana mint. Footer retains a brief independent-project disclaimer.

# COOL — independent Solana memecoin
Version 0.3.0. Responsive landing, not a trading application. Node 22+, `npm start`, `npm run build`, `npm test`.

## Launch settings
Edit `public/config.json` to provide the official `contractAddress`, `buyUrl`, `twitter` and `telegram`. A valid Solana address enables copy and purchase. Unavailable market values are never invented. Market quotes are supplied by DexScreener. Existing config is preserved on updates.

## Visuals and motion
The independent original mascot illustration is masked, not cut from either mockup. Motion uses a WebGL texture deformation shader with independent head, chest, cape, eyelid and light regions; a Canvas 2D fallback offers layered head, breathing, cape and eyelid animation. This is 2.5D animation, not a skinned character mesh or true facial rig. Reduced motion and offscreen suspension are supported. The original logo and favicon remain in assets. New metallic wordmark is SVG; four 512px card assets are procedural ray-marched 3D renders and the space scene is a native 3840x2160 procedural image. Python generators are included in scripts (NumPy and Pillow). The illustrative chart is labeled as such. No mockup pixels are embedded.

## Deployment
Existing Render free web service, auto-deploy from main. Build `npm run build && npm test`; start `npm start`; `/health` endpoint. The landing is independent and not endorsed by Elon Musk or X.
