# Legacy Refactor Agent

Modernize legacy Python and Node.js codebases with AI-driven, human-reviewed AST diffs.

## Stack

- **Tool**: Claude Code
- **Primary model**: Claude Sonnet 4

## How it works

1. The agent walks the repo, parses each source file with `ast` (Python) or
   `@babel/parser` (Node.js) and builds a structural index of patterns it
   considers candidates for modernization:

   * Callback-style `(err, data) => ...` chains
   * Untyped function signatures in modules without `from __future__ import annotations`
   * Synchronous I/O on hot paths (identified by static call frequency from
     simple call-graph analysis)
   * `var` declarations in JS, deprecated APIs (`util.promisify`, etc.)

2. Each candidate is sent to Claude Sonnet 4 with the surrounding context window
   and a strict system prompt: *return a unified diff and a one-paragraph
   rationale; do not invent imports; do not change behavior*.

3. A reviewer queue surfaces every diff in a CLI that lets you `accept`, `skip`,
   or `comment` (which sends the comment back to the model and re-asks).

4. Accepted diffs are batched into a single PR per logical group (e.g. all
   I/O changes in one PR, all signature changes in another) and opened against
   the configured remote.

## MiMo evaluation

We're benchmarking MiMo as a fallback model for the cost-sensitive batch lane
that runs nightly across our internal tooling repos. Latency target: under 4s
P50 per chunk; quality bar: at least parity on the public refactor-eval
suite we maintain in `evals/`.

## Status

Used internally on a 47k LOC tooling monorepo, cut a multi-sprint migration
to a single afternoon for the first batch. Production-grade rough edges still
exist (call-graph misses dynamic dispatch, JS arrow-fn rewrites need a final
prettier pass) but stable enough for daily use.

