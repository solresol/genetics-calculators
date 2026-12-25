# Cloudflare static assets canary

The current push-to-main Merah workflow builds a standalone
dist/pedigree_analyzer.html and copies it as the public index.html for
genes.arithmetic.guru. This independent manual canary mirrors those exact
public bytes, plus a small build.json with the source Git revision, and nothing
else (no personal pedigrees, repo files, Node modules, or scenario dumps).
No runtime server is needed. This remains an educational application, not
validated clinical genetic counseling software.

Build from a clean checkout on a GitHub-hosted Ubuntu runner (or locally with
Node 22 and Python 3):

```sh
npm ci --no-audit --no-fund
npm run test:unit
npm run sanity
npm run build
python3 scripts/build-cloudflare-canary.py
npx --yes wrangler@4.135.0 deploy --dry-run --config cloudflare/canary.toml
```

The generated dist/cloudflare directory is ignored; remove only that generated
directory before another local staging run. Main still deploys to Merah unchanged.

## Later canary publication and cutover

1. Review/merge the workflow before first GitHub manual dispatch (which requires
   the workflow on the default branch). Do not merge in the preparation phase.
   Confirm that genetics-calculators-canary is unused or belongs to this migration.
2. Verify the intended Cloudflare account, workers.dev configuration, and scoped
   Workers deployment permission. Put the account ID and restricted account
   deployment credential in Actions secrets CLOUDFLARE_ACCOUNT_ID and
   CLOUDFLARE_API_TOKEN, not the repository or logs. No zone DNS-edit permission
   is needed by the canary workflow.
3. Dispatch with deploy=false first. After a green run and authorization for
   the canary publication, dispatch deploy=true. Using the printed workers.dev
   URL, compare /build.json with the intended commit, validate / and /index.html
   (the latter may redirect to /), HTML and JSON MIME, a missing path returning
   404, and the normal UI: load a fictitious predefined example, start/stop
   optimization, select an individual and use a hypothetical child. Verify
   no runtime data is transmitted and run the existing browser smoke tests.
4. Only after the canary passes and a separately verified cutover is approved,
   capture the current DNS record/route, proxy settings and TTL for
   genes.arithmetic.guru, bind that one domain, and verify public HTTPS and
   functionality from outside Merah. Do not touch any other site or remove the
   current origin until verified.

Rollback: if the canary fails, production remains unchanged. Roll back the
canary's version or delete just the canary. After promotion, remove only its new
custom-domain binding and restore the exact prior DNS/route and proxy settings.
Validate the original Merah origin when it is reachable. Retire the SSH
production workflow only in a subsequent reviewed change after the cutover is
stable.
