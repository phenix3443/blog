# Continuous integration

Pull-request updates cancel obsolete validation runs. Runs on integration branches
and release operations finish normally. Existing test commands and required check
names are preserved. Public repository jobs use standard GitHub-hosted runners;
private jobs keep their organization runner configuration.

Upstream version checks run weekly and remain available by manual dispatch.
