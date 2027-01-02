# the-silver-jubilee-invite

A digital invitation for a 25th wedding anniversary.

- Fill in details: copy `.env.example` to `.env` (wording is in `content/event.config.ts`)
- Add photos, music and models: see `ASSET_GUIDE.md`
- Plan and phases: `ROYAL_SILVER_JUBILEE_MASTER_PLAN.md`

```
npm install
npm run dev        # http://localhost:3000
npm test
npm run typecheck
npm run build      # static site in out/
```

Personalised link: add `?to=Sharma+Family` to the address.

3D look test: `/look-test` (add `?q=high`, `balanced` or `lite` to force a quality level).

## Rendering the places (needs Blender)

```
python scripts/blender/fetch_assets.py
blender -b -P scripts/blender/place_path.py            # full quality, into renders/
blender -b -P scripts/blender/place_path.py -- 35 40   # quick draft: size %, samples
```
