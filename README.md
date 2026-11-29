# pollard-modules

A consumer project that vendors a shared library rather than depending on a
published package, so the exact source is pinned in this repository's history.

## The rule

Every submodule must be pinned to a commit on `main`. A submodule tracking any
other branch is a supply-chain hazard: the build stops being reproducible from
this repository alone.

Nothing is vendored yet.
