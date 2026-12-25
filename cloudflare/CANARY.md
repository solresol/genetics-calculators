# Cloudflare hosting and rollback

The project is a static browser-side educational application. Production assets
are staged from the repository on a GitHub-hosted Ubuntu runner and deployed using
the scoped encrypted repository secrets `CLOUDFLARE_ACCOUNT_ID` and
`CLOUDFLARE_API_TOKEN`. They must not grant DNS or unrelated Worker permissions.
The named Workers use dashboard-managed exact hostname routes; Wrangler must not
own or modify these routes. Worker preview addresses are disabled in production.

| Worker | Exact route |
| --- | --- |
| `genetics-calculators-canary` | `genes.arithmetic.guru/*` |

## Deploy or verify

A push to main builds, tests, uploads, and verifies the public sites. The same
workflow can be dispatched manually. Before attaching an initial route, run
with `verify_public=false`; after attaching, run with `verify_only=true` on the
same commit. Do not upload again to a preview address after the production
route is live. The separate staging validation workflow performs dry runs only.

Roll back by removing only the exact new Worker route (preserve the original
proxied DNS record and Merah origin). Traffic then returns to that origin if it is
online. The former publishing workflow remains in Git history but is not invoked
by the new production workflow.

The verification script checks the root and every staged file, including
legacy filenames (following Cloudflare's redirects), exact revision, byte content,
MIME, no accidental noindex, and a missing-path 404. It permits solely the
Cloudflare Insights script injection on production HTML. No repository files or
secrets are included in the staging directory.

The calculator is educational, not a validated clinical genetic counseling tool.
It runs in the browser. Do not use real personal pedigrees in public or hosted
test cases.
