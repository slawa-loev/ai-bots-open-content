# DAB gateway PoC. Run `just --list` for all recipes.

# Install Python dependencies
setup:
    uv sync

# Unit, contract and integration tests (no Docker needed)
test *args:
    uv run pytest {{args}}

# Tests with branch coverage, format check, lint and type check
qa:
    uv run pytest --cov --cov-report=term-missing
    uv run ruff format --check src tests
    uv run ruff check src tests
    uv run mypy
    just docs-check

# Check footnote citations and front matter in docs/ (also part of qa)
docs-check:
    uv run python -m dabgw.docs.citations docs
    uv run python -m dabgw.docs.solutions docs
    uv run python -m dabgw.docs.outcomes docs
    uv run python -m dabgw.docs.evidence docs

# Check the writing-style rules of AGENTS.md in docs/ (not yet part of qa)
style:
    uv run python -m dabgw.docs.style docs

# Check that docs changed since base kept their footnotes, claim labels, numbers and links
facts base="main":
    uv run python -m dabgw.docs.facts {{base}}

# List the solutions per outcome, to review the outcomes field from the outcomes' side
outcomes:
    uv run python -m dabgw.docs.outcomes docs --list

# Build the interactive page from the docs front matter into var/site/index.html; base is the URL prefix of its links
site base="https://github.com/slawa-loev/ai-bots-open-content/blob/main/":
    uv run python -m dabgw.docs.site docs var/site --base-url {{base}}

# Build the MkDocs site into var/site/mkdocs: abbreviations from the glossary, then pages, then the overview with links to those pages
docs-build:
    uv run python -m dabgw.docs.site docs var/site --site-links --abbreviations var/site/abbreviations.md
    uv run mkdocs build
    # The overview is a page body (an Artifact gets its skeleton on publish); give it its own head here
    { printf '<!doctype html>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'; cat var/site/index.html; } > var/site/mkdocs/overview.html

# Serve the built MkDocs site at http://localhost:8000 (run `just docs-build` first)
docs-serve:
    uv run python -m http.server --directory var/site/mkdocs 8000

# Replace the files in a clean clone of the public repo with a ref minus the paths marked export-ignore in .gitattributes,
# then stage and list the changes; review them and commit there
public-sync dir="../ai-bots-open-content" ref="main":
    test -z "$(git -C {{dir}} status --porcelain)"
    git -C {{dir}} rm -rq --ignore-unmatch .
    git archive {{ref}} | tar -x -C {{dir}}
    git -C {{dir}} add -A
    git -C {{dir}} status --short

# Format and fix lint where safe
fmt:
    uv run ruff format src tests
    uv run ruff check --fix src tests

# Write the origin's robots.txt and tdmrep.json from the toy repository's terms
signals:
    uv run python -m dabgw.terms.signals fixtures/terms/toy-repo.yaml edge/origin --rsl-url http://gateway:8000/rsl/toy-repo.xml

# Write throwaway keys to var/keys (gateway issuer, crawler bot, channel report secret, admin token), unless they exist
keys:
    test -f var/keys/issuer.key.pem || uv run python -m dabgw.crypto.keys var/keys/issuer issuer-1
    test -f var/keys/crawler.key.pem || uv run python -m dabgw.crypto.keys var/keys/crawler crawler-1
    test -f var/keys/channel.env || (umask 077 && uv run python -c "import secrets; print('DABGW_CHANNEL_SECRET_SURF=' + secrets.token_urlsafe(32))" > var/keys/channel.env)
    test -f var/keys/admin.env || (umask 077 && uv run python -c "import secrets; print('DABGW_ADMIN_TOKEN=' + secrets.token_urlsafe(32))" > var/keys/admin.env)

# Start the Docker stack, wait until it is healthy, then run the bulk harvest and reload the edge's redirect maps
up: keys
    mkdir -p var/log/origin
    docker compose up --build --detach --wait
    docker compose run --rm --no-deps harvest
    docker compose exec -T origin nginx -s reload

# Stop the stack and remove its volumes
down:
    docker compose --profile "*" down --volumes

# End-to-end tests against the running stack (needs `just up`)
e2e *args:
    DABGW_E2E=1 uv run pytest -m e2e {{args}}

# Scenarios S3 and S6: crawl a collection without checking in, inside the Docker network
# (8080 allow, 8081 throttle, 8082 block); --user-agent "Mozilla/5.0 ..." for F2
not-checked-in port="8081" collection="open-data" *args:
    docker compose run --rm --no-deps --entrypoint python crawler -m dabgw.bots.not_checked_in http://origin:{{port}}/files/{{collection}}/ {{args}}

# Scenario S1 (S4 with green-oa): crawl with a token, inside the Docker network
crawl port="8082" collection="open-data" *args:
    docker compose run --rm crawler http://origin:{{port}} {{collection}} {{args}}

# S1 with a trace: every step's request and response in var/trace/steps.jsonl
trace port="8082" collection="open-data" *args:
    mkdir -p var/trace
    docker compose run --rm crawler http://origin:{{port}} {{collection}} --trace /trace {{args}}

# Run one crawler step again, e.g. `just step token` (see `just step --help`)
step *args:
    mkdir -p var/trace
    docker compose run --rm --entrypoint python crawler -m dabgw.bots.step {{args}}

# Gateway viewer at http://localhost:8095: both bots replayed side by side, provider's view (needs `just up`)
viewer:
    docker compose --profile viewer up --detach --wait viewer

# Record both bots under every rule into the fixture of the docs replay page, about 5 minutes (needs `just up` and `just viewer`)
replay-record:
    uv run python -m dabgw.docs.replay http://localhost:8095 docs/gateway/replay/run.json

# Scenario S5: replace a provider's terms in the running gateway (admin token from var/keys/admin.env)
terms-change file provider="toy-repo":
    . var/keys/admin.env && curl -fsS -X PUT -H "X-Admin-Token: $DABGW_ADMIN_TOKEN" --data-binary @{{file}} http://localhost:8100/admin/providers/{{provider}}/terms
    @echo

# Bulk channel harvest, then reload the edge so it redirects declared bots to the new copies (S4: `just harvest --only toy-repo/green-oa` is refused)
harvest *args:
    docker compose run --rm --no-deps harvest {{args}}
    docker compose exec -T origin nginx -s reload

# Check the gateway ledger's hash chain (needs `just up`)
ledger-check url="http://localhost:8100/ledger":
    uv run python -m dabgw.spec.ledger {{url}}

# Revoke a bot (F4); edges and the channel refuse its tokens within 10 s
revoke client_id reason="revoked by the provider":
    . var/keys/admin.env && curl -fsS -X PUT -H "X-Admin-Token: $DABGW_ADMIN_TOKEN" -H "Content-Type: application/json" --data '{"reason": "{{reason}}"}' http://localhost:8100/admin/bots/{{client_id}}/revocation && echo

# Take one item down (F5), e.g. `just takedown /files/open-data/open-data-0001.csv`
takedown path reason="taken down by the provider" provider="toy-repo":
    . var/keys/admin.env && collection=$(echo "{{path}}" | cut -d/ -f3) && curl -fsS -X POST -H "X-Admin-Token: $DABGW_ADMIN_TOKEN" -H "Content-Type: application/json" --data "{\"collection\": \"$collection\", \"path\": \"{{path}}\", \"reason\": \"{{reason}}\"}" http://localhost:8100/admin/providers/{{provider}}/takedowns && echo

# Show the takedown feed, with each channel's confirmation and its delay
takedowns:
    curl -fsS http://localhost:8100/takedowns | python3 -m json.tool

# Show a provider's statement and check it against the ledger (needs `just up`)
statement provider="toy-repo" url="http://localhost:8100":
    curl -fsS {{url}}/statements/{{provider}} | python3 -m json.tool
    uv run python -m dabgw.spec.statements {{url}} {{provider}}

# The demo (M6): scenarios and failure demos in one run; numbers in var/demo/results.json (needs `just up`)
demo *args:
    uv run python -m dabgw.demo.run {{args}}

# Peil report as JSON: bot classes, signed requests, robots.txt compliance (--robots FILE); see edge/peil/README.md
peil *args:
    uv run python -m dabgw.peil.report {{args}}

# Download bots' published IP ranges for `just peil ... --ranges DIR`
peil-ranges dir="var/peil/ranges":
    uv run python -m dabgw.peil.ranges {{dir}}

# Follow the origin's access log
origin-log:
    tail -f var/log/origin/access.log
