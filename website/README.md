# website

The study site: Vite and TypeScript, no framework. `build/project_data.py` writes public/data.json from claims.json and results/extension-1; `build/check_projection.py` compares the built data back to those sources. `tools/check_export.py` checks a JSON export from the compare view. UI-SPEC.md is the design, UNSLOP_REVIEW.md the design review.

```
npm ci
npm run build      # writes dist/
npm run check      # projection check
npm run preview    # serves dist/ on 127.0.0.1
```

Set SITE_BASE to the path the host serves the site under before building (default "./").
