# Contributing

Thanks for helping. Changes reach `main` only through pull requests, and the owner merges them.

1. Fork the repo and make a branch.
2. Change the files. Never delete a KOA file copied from the package (`koa/spec/core-files.json`,
   `appPackage/skills/koa-reference/core/`) without the owner's approval and a reason in the pull request.
   If you change KOA content, change `koa/spec/koa.yaml` first (and `koa/agent/stage-roles.yaml` for what the agent
   does per stage), then run `python tools/build_reference.py`, which
   rebuilds the koa-reference and koa-stages skills. Never edit the files in `skills/koa-reference/core/`: they are
   copies of the KOA package and are checked against its hashes. Keep `instruction.txt` under 8,000 characters.
3. Run `python tools/check_package.py`.
4. Open a pull request with the template filled in. Say which prompts you tried in a Copilot tenant, or write NOT_RUN.

Never include company or customer data, tenant URLs, e-mail addresses or secrets.

By contributing you agree that your contribution is licensed under the Apache License 2.0.
