# CLAUDE.md — agent-governance-mechanisms

This repo is a **pattern catalogue**: <!--census:controls-->85<!--/census--> governance mechanisms that keep a fleet of autonomous coding
agents productive while bounding their failures, each written as a Gang-of-Four-style design pattern.
It is published as a static GitHub Pages site and embedded in a parent repo as a git submodule.

`catalog.py` is the one tool — **stdlib-only, no dependencies** (so `python3 catalog.py …` runs on a
fresh checkout with nothing installed). Do not add pip dependencies; keep it clone-and-run.

## Site is a preview; the book claims and expands

The published **site** — the landing, the catalogue views, the entry pages — is a *preview*: concise
framings and entry points. The **book** (under `book/`) is where each idea is *claimed and expanded*.
Two jobs, one for each surface.

The standing implication: **book coverage ⊇ site framings.** Any conceptual framing that appears on the
site should have a fuller treatment in the book. When you add a framing to the site's landing prose (the
`LANDING_INTRO`, the schools, the ways, the spectrum axis) or an entry page, either the book already
expands it or you owe it a home there. Site-only material is limited to *adoption and navigation* —
DIY-vs-install, the nav cards, the quick-start; those need no book counterpart. Everything conceptual does.

## What is a mechanism?

A **mechanism** is a recurring, failure-killing pattern of governance — written like a Gang-of-Four design
pattern: the failure class it prevents, the shape that prevents it, and why it is *not just* the cheaper
thing everyone already does. A mechanism earns its own entry only when it clears three bars:

1. **It kills a failure class, not a one-off bug.** If you can't name the recurring failure, it isn't a
   mechanism yet.
2. **It's distinct.** It does something the naive or adjacent alternative can't — every entry must survive
   its own "Why it's not just [X]" section. Two entries built on the same pattern are distinct only when
   they vary a *named axis* (lock cardinality, object model, enforcement scope, domain); if nothing varies,
   merge them.
3. **Its examples instantiate it.** Every example — in Motivation, in "Why it's not just…", in Known uses —
   must be a real case of *this* mechanism, not a sibling's. (A relational config-field ⊆ sample check is a
   *coherence* lint, not a per-source *semantic* lint — so cite it under coherence only.) An example
   borrowed from a neighbour blurs the exact boundary the catalogue exists to draw.

## Core principle: this repo must be interpretable by an independent Claude

**Every mechanism description must stand on its own to an agent that has no access to the parent
repo** — not its source, its docs, its tools, or its `CLAUDE.md` rule numbers. This is the
governing rule for all content here:

- **Describe artifacts by role and shape, not by unshipped filename.** "A host-level flock wrapper that
  serializes the test runner," not `` `test-serializer.py` ``. "A stable lint that reads the model at
  build time," not `` `lint-service-flow-model.py` ``.
- **Explain a governing rule's *content*; never cite a bare rule number.** "A project rule that a new
  event-bus topic must ship an observability entry," not "rule #46". A number like `#46` is meaningless
  outside the parent repo.
- **No dangling paths** into trees this repo does not ship (`services/…`, `deploy/…`, `docs/…`,
  `talks-and-notes/…`). Intra-catalogue links (`../<role>/<family>/<mechanism>.md`) are fine — they ship.
- **Prefer the conceptual statement over the concrete DocAble artifact** that happens to implement
  it. `Known uses` may name a real artifact *once* for grounding, but the mechanism must be understandable
  without it. The `product/` role is the catalogue's flagged project-specific exception; keep it
  self-contained too.

The test: *could a Claude that has only this repo read an entry and understand the mechanism well enough
to adapt it?* If it depends on a file, path, or rule number it can't see, the entry fails this rule.

## Working on this repo with a fleet (single-live-writer + parallel drafting)

Large changes are made by dispatched agents. Two facts shape how to parallelize them safely — **I keep
re-deriving these, so they live here:**

- **Give every parallel agent a WORKTREE; keep `main` for one writer.** Worktrees work inside this
  submodule — verified 261002: `git worktree add` registers under the superproject's
  `.git/modules/talks-and-notes/governance-catalog`, checks out completely, and `npm test` runs inside
  one with `node_modules` symlinked from the main checkout. That is the structural fix and it should be
  the default for any multi-agent wave: disjoint directories, one branch each, orchestrator merges.
  Earlier guidance here said gc agents work `main` directly with no worktrees; that was the best answer
  available before anyone tried, and it is now wrong.
- **One writer at a time on `main`** — still true for whoever IS on `main`. The `pre-commit` hook
  rebuilds the site and **force-stages** the regenerated `.html` + `book-models/*` on every commit, so
  two agents committing concurrently collide on those generated files. Run the full suite
  (`catalog_tests.py`) between writers. To isolate a second agent's change from a concurrent one (e.g. a
  live hand-edit), commit in TWO steps (the isolated change first) or `git stash` the second agent's own
  files across the first commit — never `git commit --no-verify` (banned; it skips the hook).
- **The INDEX is shared state, and `git commit` without a pathspec commits all of it.** This is the
  concurrent-writer hazard on `main`, and staging carefully does not defend against it. On 261002 an
  agent staged exactly one named path of its own, then ran `git commit -F -`; three files the
  orchestrator had just staged were already in the index, so they landed inside the agent's commit under
  the agent's unrelated message. The agent had used no `-A`, no `-a`, no `.`.
  - **The defense that holds is a pathspec commit:** `git commit -- <my paths>`, which builds a
    temporary index from exactly those paths and leaves everything else staged for its owner.
  - Before committing in a shared checkout, check `git diff --cached --name-only` for foreign paths. A
    foreign path means stop and ask, not commit.
  - **Caveat — and it is bigger than it reads: A PATHSPEC COMMIT DOES NOT STOP THE HOOK'S OWN
    FORCE-STAGE.** The earlier wording here ("a pathspec commit excludes them unless named") was
    wrong, and wrong in the dangerous direction: it told every agent the defense was broader than
    it is. Corrected 261104 after a deck agent used the pathspec defense exactly as documented and
    still swept three sibling files.
    - **Mechanism — PINNED 261106, and the earlier "sometimes it sweeps, sometimes it does not" is
      retired.** `git commit -- <paths>` does NOT consult your index. It builds a temporary index
      from the **HEAD tree**, overlays the **working-tree** content of each named path, writes it to
      `.git/next-index-<PID>.lock`, exports that as `GIT_INDEX_FILE`, and re-reads it after the
      hook returns. So the hook's `git add` always reaches the commit, and an already-staged foreign
      path always stays out. Measured in synthetic repos driven through `tools/git_env.py`; probe at
      `.scratch/forcestage-mechanism-261106.py`, scenarios in `tests/precommit_scope.py`.
      - **The `MM` hypothesis this entry used to carry is REFUTED.** Merely dirty (` M`), staged
        then modified (`MM`), and staged with the worktree matching (`M `) ALL sweep. Staging has no
        bearing: the temp index comes from HEAD and the `git add` reads the working tree, so the
        real index's opinion never enters.
      - **The 261104 control did not sweep because there was nothing to sweep.** A sweep commits the
        sibling's CURRENT content, which makes that path clean; the next commit sweeps it only if
        the owner has written again since. The control (`ae5402c80`, 14:54) came four minutes after
        `b5705b628` had committed the last of the three `interactive/*.html`. The within-session
        positive control is `e81e0fcce` at 14:41 — same hook, same glob, nothing to do with staging,
        two minutes after a sweep, and it carried none either. Then 26 consecutive commits under the
        still-unnarrowed glob carried no interactive page at all, because those agents had moved on
        to their `tests/*.mjs`.
      So the rule is deterministic: **a pathspec commit ALWAYS sweeps a dirty path the hook stages;
      the sweep resets that path to clean, so the next commit sweeps only what has been written
      since.** `git show --stat HEAD` after a commit is still worth running, but the hook now prints
      the same information BEFORE the commit lands (see the receipt below), which is where it is
      actually useful.
    - **A pathspec commit also discards your own `git add -p` of a NAMED path.** The named path's
      content comes from the working tree, so a half-staged file lands whole — including a
      sibling's in-flight hunk in the same file. This is plain git, with no hook involved, and it is
      what took half a conversion of `book/build_book.py` into `643ebe445` and left `main` calling
      an undefined `_file_digest` (repaired by `3745e4562`, whose message misattributes it to the
      force-stage). It is also how eight of another session's `cutting-room-floor.md` entries
      reached `de2ba6b5d`. If you want exactly what you staged, commit from the index, not a pathspec.
    - **The hook prints a receipt** (`hooks/_stage_scope.py`): what the commit will contain with
      insertion counts, which paths the HOOK added beyond anything you named, and any path carrying
      content you did not stage. Read it; it is the last thing before the commit lands. The hook
      also narrows its force-stage to the paths its own run WROTE — a candidate dirty on entry that
      the regeneration skipped is not the hook's to commit — landed AUDIT-ONLY behind
      `ENFORCE_STAGE_SCOPE`, so today it NAMES those paths rather than withholding them.
    - **Still open: a projection can land ahead of its source.** The derived views are regenerated
      from the WORKING TREE, so a view whose source is edited but not committed here lands first —
      `9be6b2eec` carried an `outline.json` encoding prose that did not land until `d9ca503ac`. The
      force-stage boundary cannot see this (the artifact is clean on entry and the hook genuinely
      wrote it); the receipt names it. Blame and bisect mislead across such a window.
    - **What the pathspec DOES defend:** foreign paths that were ALREADY STAGED when you commit —
      they stay staged for their owner. That is real and worth keeping. It does **not** defend
      against a file that is merely DIRTY in the working tree and matches one of the hook's
      `git add` pathspecs.
    - **The widest of those pathspecs is a bare `*.html` glob**, which git matches at ANY depth. So
      it is not confined to generated output at all: hand-authored pages that were never rendered
      from anything — `course/interactive/<sim>/index.html`, for one — match it and ride in. That
      glob, not `git add -A` and not a careless stage, is why the same handful of files keep being
      swept into unrelated commits.
    - **Consequence for a wave:** while any sibling's hand-authored HTML is dirty, EVERY commit in
      the checkout will carry an intermediate snapshot of it under the committer's message. That is
      messy attribution, not data loss — the owner's further work stays in the working tree and
      their next commit carries the remainder.
    - **So the live hazard is narrow and specific: a `D ` (staged deletion) entry.** A swept
      modification is recoverable; a swept deletion removes a sibling's finished file from the tree
      under someone else's message. Check `git status --porcelain | grep '^D'` before every commit
      and do not commit while one is present. Defuse index-only with `git restore --staged <path>`
      *after* verifying the file is present on disk AND in HEAD. Five instances on 261103–261104.
    - **Do not "fix" a sweep by reverting the sibling's file.** That is the destructive direction
      and it discards live work. Let their next commit carry the remainder.
    If your change legitimately re-renders output, diff it and name the changed tracked files
    explicitly.
  - `git add -A` stays banned for the same family of reasons, but note it was NOT the mechanism here —
    blaming it would have left the real hole open. (Diagnosed by the agent whose commit swept the files,
    correcting the orchestrator, who had asserted the mechanism without reading the command.)
- **The orchestrator's own dispatch ritual, written down because I ran it ~15 times by hand on
  261004.** Per wave: `git worktree add ../gc-wt/<name> -b <name> main`, then **three** `node_modules`
  symlinks — repo root, `workbench/`, `book/` — each pointing at the main checkout's copy. All three
  are needed: the workbench suite resolves from `workbench/node_modules`, and the browser/a11y tiers
  resolve Puppeteer and axe-core from `book/node_modules` and the root. A wave that can run `npm test`
  but not `test:browser` is usually a missing `book/` symlink. **Never `npm install` in a worktree** —
  the symlink means it mutates every live agent's tree at once.
- **Verify a merge on the MERGED tree, not on the branch — and land nothing on a number measured
  elsewhere.** **Use `python3 tools/land.py <branch>...`**, which merges and then runs
  the gate set on the merged tree as one command — the rule below is correct and was still skipped
  on 261006 (main left red at 1502/1503) because merging is one command and verifying is six. The
  tool prints its plan first, stops at the first red gate, reports each gate's counts and seconds,
  and prints the restore sha rather than resetting anything itself. Branches cut hours apart are each green against a different `main`. On 261004 two waves
  were individually green and their merge was red: a conformance fixture authored a property in the
  schema's object form (`{ value: … }`) while every shipped example used the scalar, and the other
  wave's newly per-key census refused it. Neither branch could have seen it. So after `git merge`, re-run
  `check`, `check:parity`, `test`, `build` — plus `test:browser` and `test:a11y` if anything reaches the
  page — **before** pushing. Likewise: tell each agent to **measure its own baseline**; a count quoted
  from an orchestrator brief is stale the moment a sibling lands.
- **Push under `run_in_background`, and verify by `origin`'s SHA — never by the gate's output.** The
  `pre-push` gate rebuilds the site and runs the native LaTeX renders; it regularly exceeds a 120 s
  foreground call and gets killed mid-gate.
  - **The gate runs BEFORE the transfer, so its verdict says nothing about whether anything shipped.**
    On 261004 three consecutive pushes printed a clean `82 passed, 0 failed` and exited **141**
    (SIGPIPE) with `origin/main` unmoved — five merges sat local while every surface said success.
    The only honest check is `git rev-parse origin/main`.
  - **SERIALIZE pushes: exactly one backgrounded push on `main` at a time, and the only proof it landed
    is `git log --oneline origin/main..HEAD` returning EMPTY.** `origin`'s sha alone is not enough,
    because a backgrounded push photographs the tip at LAUNCH and the gate then runs for minutes. Two
    failure modes followed on 261005, both with a misleading exit code: (1) a merge onto `main` WHILE a
    push transferred left the new commit unpushed with `push=0` in hand; (2) a SECOND push launched
    while the first transferred was remote-rejected — `cannot lock ref 'refs/heads/main': is at <new>
    but expected <older>` — printing `push=1` that reads like a gate failure when the gate had in fact
    passed 82/86. Read the log's TAIL to tell them apart, and `merge-base --is-ancestor` before
    retrying: if local descends from `origin`, the retry is a plain fast-forward and nothing was lost.
  - **Your own WAIT can kill the push. Wait with `run_in_background`, never with a foreground poll
    loop.** Measured 261007: a push backgrounded with `nohup ... &` was launched, then polled from a
    foreground `Bash` call that hit the 10-minute tool timeout; the timeout took the process group
    with it and the push died **mid-gate**, its log ending at `catalog_tests.py --tier1 …` with no
    error. That reads exactly like a gate hang and invites the wrong fix. It happened TWICE in one
    hour before the cause was clear. `nohup` alone does not save it, and **`setsid` does not exist on
    macOS** — the attempted detach failed with `command not found` and the push never started at all,
    which the poll loop then reported as "still 2 ahead." Launch the push itself under
    `run_in_background: true` so the harness owns its lifetime, and poll in SHORT calls or an
    until-loop that is also backgrounded.
  - **Cause, diagnosed rather than guessed:** git opens the SSH connection first, the hook then runs
    for minutes, and GitHub closes the idle session — in the measured case at line 240 of a
    1077-line push log, with the hook still working for another 800 lines. `git ls-remote` succeeded
    throughout, so it is idle-timeout, not connectivity.
  - **A THIRD mode, 261005, and the keepalive fix below does NOT prevent it:** the push dies with
    `git@github.com: Permission denied (publickey)` / `Could not read from remote repository` — while
    `git ls-remote origin` **succeeds seconds later**. So it is not a key, an access right, or
    connectivity. Credential state that was good when the push launched has aged out across the ~20
    minutes the gate runs before git transfers. Keepalives address the SOCKET, not an aging agent
    key. On the same day, mode 1 (idle timeout) was ALSO hit with the keepalive config already in
    place — which is the evidence that config is necessary and not sufficient.
  - **A FOURTH mode, 261016 — it dies BEFORE the hook, and its error text is identical to mode 3.**
    The push failed with `Could not read from remote repository` / *"make sure you have the correct
    access rights"* — the mode-3 wording — and was diagnosed as credential aging on that basis. It
    was not: the log's FIRST line was `Connection to 140.82.113.4 port 22 timed out`, and the log
    contained **no `gate checks:` line at all**, so the pre-push hook never ran. git opens the SSH
    connection BEFORE invoking the hook, so a connect-time network failure produces mode 3's message
    without any of mode 3's causes. **The discriminator is the log's HEAD plus the absence of a gate
    verdict, never the tail** — which is the same lesson as every other costume of reading a fragment:
    the tail of a push log describes the ending, not the cause. Two consequences: the keepalive config
    and the pre-warm are both irrelevant here (nothing had started), and the retry must run the gate
    FRESH — so budget the full window rather than expecting a warm minute or two. Recovery is
    unchanged and cheap: `merge-base --is-ancestor origin/main HEAD`, then push again.
  - **The mitigation that actually worked, and the one to reach for first:** run
    `python3 catalog_tests.py --tier1` to completion FIRST, then push backgrounded. The in-push gate
    then runs cache-warm and the transfer window shrinks from ~20 minutes to a minute or two. On
    261005 both successful pushes pre-warmed; both failures ran a cold gate. A retry after a
    publickey failure is a plain fast-forward and loses nothing — check `merge-base --is-ancestor`
    before assuming otherwise.
  - **…and pre-warming is DEFEATED by a concurrent agent fleet, so check the load first.** Warming
    addresses the CACHE; it does nothing about CPU, and the in-push gate re-runs the suite either
    way. Measured later on 261005: a pre-warm passed 83/0, then the in-push gate ran **25 minutes**
    with five dispatched agents holding **load average 47** across ~51 heavy processes (`node
    --test`, `soffice`, headless Chrome, `tsc`) — the window pre-warming exists to close, reopened,
    and reopened precisely where the credential ages and the SSH session idles out. This repo has no
    compute mediator, so nothing throttles N agents against a push gate competing for the same
    cores. So: `sysctl -n vm.loadavg` before pushing, and **order the push BEFORE dispatching a
    wave, or after it lands** — never dispatch five agents and then immediately push, which is the
    sequencing mistake that produced the measurement.
  - **A FIFTH mode, 261117 — the gate REFUSES rather than dies, and the refusal is about a stale
    CACHE WORKTREE, not about your change.** The push is rejected with a real gate verdict (`pre-push:
    phase FAILED: book PDF`), which reads like a defect you introduced. It is not: the gate runs in
    `~/Library/Caches/gc-gate-worktree/<hash>/prepush/gc-prepush`, and **those are REGISTERED git
    worktrees** (`git worktree list` shows them). A fresh worktree has none of the gitignored build
    artifacts, and the TikZ pool's reuse key is computed from INPUTS — so it reports "reusing 135
    verified candidates", skips the compile, and leaves the worktree with nothing to reuse. The build
    then fails on `Missing publication grayscale figure: latex/build/tikz/candidates.pdf`.
    - **Remove them with `git worktree remove --force <path>`, then clear the cache root.** A bare
      `rm -rf` leaves dangling worktree registrations behind.
    - **Two diagnostic traps cost most of the time here, both already named elsewhere in this file.**
      (1) The pronoun checker prints three `PRECONDITION FAILED` lines — a missing source, an empty
      manifest, an unreadable one — that are its own NEGATIVE SELF-TESTS; the fixture is literally
      `part9/9.9-absent.tex`. They are not the failure, exactly as the `latex_kernel` version
      mismatch is not the failure. (2) `BUILD` for the TikZ pool is `<repo>/latex/build/tikz`, at the
      REPO ROOT, not `book/latex/build/tikz`; checking the wrong path reports the artifact missing
      when it is present, which points the expensive way and nearly condemned a healthy tree.
    - A concurrent book build is a separate, real cause worth ruling out first: a `.aux` read while
      `lualatex` is writing it yields `Argument of \new@label@record has an extra }` on a line that
      begins mid-token. Wait for the build, then delete that one gitignored artifact so it
      regenerates.
  - **All three modes share one root, which is worth stating once:** the gate runs BEFORE the
    transfer, so both the verdict and the credential age across a long window. That is why the exit
    code is never the check and `git log --oneline origin/main..HEAD` returning EMPTY always is.
  - **A PUBLISH is not done when the push lands, and a CANCELLED run looks like a successful one
    job-by-job.** Measured twice on 261119. Both runs showed `web-editions success`,
    `site-gates success`, `book-editions success` — and concluded **`cancelled`**, with `assemble`
    interrupted partway through `upload-pages-artifact` and `deploy` never starting. Nothing
    published either time. The cause is benign and will recur in any shared checkout: a concurrent
    writer pushed on top, and Pages cancels the superseded run in flight. It is NOT a failure of
    your change, and the producer jobs passing is NOT evidence that anything shipped.
    - **Read the RUN's `conclusion`, never the job list** — `success` / `failure` / `cancelled` are
      three different outcomes and only the first published.
    - **A superseding commit CONTAINS yours**, so the next uninterrupted run ships your work with
      the other writer's. Do not re-push; check whether your sha is an ancestor of `origin/main`.
    - **The honest end-to-end check is the PUBLISHED PAGE**, not the pipeline: `curl` the URL and
      grep for something your change added. A job status describes the build; the page describes
      what a reader gets.

  - **A SIXTH mode, 261118 — the gate PASSES and the hook then dies writing its own output, because
    you piped the push.** The log ends in a Python traceback from `hooks/pre-push` —
    `BlockingIOError: [Errno 35] write could not complete without blocking` at `sys.stderr.write` —
    directly below a clean `== 105 gate checks: 99 passed, 0 failed ==`. That shape invites reading
    the hook as broken. It is not: `git push ... 2>&1 | tail -60` gives the hook a pipe whose 64 KB
    buffer fills while `tail` holds its output to the end, and a non-blocking write to a full pipe
    raises rather than waiting. The gate had already passed; only the reporting failed, and the push
    was refused anyway.
    - **So never pipe a backgrounded push through `tail`, `head` or a pager — redirect to a file**
      (`> /tmp/push-<stamp>.log 2>&1`) and read the file. The pipe also costs you progress
      visibility, since `tail` emits nothing until exit, which is the same reason it is wrong for
      any long backgrounded command.
    - The discriminator against modes 3 and 4 is that a gate verdict IS present and says `0 failed`.
      A traceback below a green verdict is plumbing, not a defect in your change.

  - **Fix, repo-local so nothing outside the working tree is touched:**
    `git config core.sshCommand "ssh -o ServerAliveInterval=20 -o ServerAliveCountMax=30"`.
    Reverts with `git config --unset core.sshCommand`. Related, and cheap to get wrong: `git commit -m "msg" -- <paths>` —
  the message must come **before** `--`, or git reads it as a pathspec and fails with "did not match any
  file(s) known to git".
- **An orchestrator holding an UNPUSHED `main` sets a trap for every agent it briefs.** A brief that
  says "rebase on main first" is read by the agent as `git fetch origin main && git rebase
  origin/main` -- the only `main` an agent can fetch. When the orchestrator is deliberately sitting on
  local merges (waiting for a quiet host, or for a red tree to go green), `origin/main` lags, and the
  agent rebases onto a base that is missing work already merged locally. Measured 261006: local main
  was 9 commits ahead of origin, and the fix agent's branch came back carrying rebased COPIES of two
  commits already merged into local main -- patch-id-identical, different shas.
  - It is recoverable and usually benign: `git rebase main` on the branch drops patch-equivalent
    commits, and `git show <sha> | git patch-id --stable` against `git log origin/main..main` tells
    you which commits are duplicates BEFORE you merge. Verify by patch-id, never by sha.
  - The cheap prevention is to say WHICH main: a brief should name the base explicitly
    (`git rebase <sha>`) whenever local and origin have diverged, because "main" is ambiguous
    exactly when it matters. And prefer pushing before dispatching a wave -- the same ordering rule
    the push-gate bullet above gives for load reasons holds here for correctness reasons.
- **Do not mix isolation modes in one wave.** If some agents in a wave get worktrees, they all do. On
  261002 three workbench agents had worktrees and did not collide; the one agent left on `main` is the
  one that collided. The control worked exactly where it was applied and failed exactly where it was not.
- **A writer is done only when it says so.** Gate the next writer on the agent's own completion
  signal. A `DONE-*.md` checkpoint, landed commits, and a quiet transcript all mean "it reached a
  reporting step" — none of them mean it stopped writing; agents routinely commit, checkpoint, then
  keep going through a verification round. Inferring completion from an artifact caused three
  concurrent-write incidents in one session (260930). If you must proceed without the signal, the
  cheap check is on the WRITER's side: a unit whose first commit's parent is not the HEAD it was
  given has just detected a concurrent writer, and should rebase rather than revert. Also treat the
  human as a writer — they open the deck or the file in an app whenever they like, so a dirty tree
  you did not cause is a reason to stop and ask, never to clean up.
- **A clean tree is not a safe tree: check for a live handle before rewriting a binary.** Before any
  unit rewrites a whole `.pptx` (a reorder, a repack, anything that replaces the package rather than
  patching one part), check `lsof <file>` for an open handle and look for a sibling `~$<name>.pptx`
  lock. An app holding the file open writes the WHOLE package on the next save, so its save silently
  replaces everything the unit did — and for a `sldIdLst` reorder there is no partial-credit version
  and nothing in the tree afterwards to show the work existed. The tree being clean and byte-identical
  to HEAD proves only that the human has not saved YET; it says nothing about what their next Cmd-S
  will do. Verified live on 260930: a unit's pre-flight caught an open handle on an otherwise
  pristine tree. Do the read-only analysis while you wait, then write as one fast transaction and
  re-check the handle immediately before writing — a confirmation that the file was closed goes stale
  in minutes.
- **A MODIFIED DECK IS THE AUTHOR'S SAVE UNTIL PROVEN OTHERWISE: COMMIT IT BEFORE STARTING ANY NEW
  WORK ON IT.** Author's standing instruction, 261119, after the orchestrator destroyed his work.
  If `git status --porcelain -- <deck>` shows a `.pptx` modified and you did not modify it, the
  overwhelmingly likely explanation is that he opened it and saved. That content exists in exactly
  one place on earth: the working tree. Commit it FIRST, as its own commit, with a message saying
  it is the author's save recovered by the orchestrator. Only then begin new work on that deck.
  - **The check must be its OWN STEP and must GATE.** The 261119 loss happened because the status
    check and the overwrite were in the SAME command: the probe printed ` M`, and the next line
    wrote over it regardless. A check whose result cannot stop the action is decoration. Same
    lesson as gating a destructive `rm` on a separate liveness check.
  - **There is no recovery.** All four macOS avenues were tried within minutes and all four were
    empty: no APFS local snapshots, an empty PowerPoint AutoRecovery directory,
    `/.DocumentRevisions-V100` unreadable without sudo, and every `.pptx` elsewhere on disk either
    predating the overwrite or being a copy of it. A `.pptx` is replaced whole; there is no partial
    credit and no sibling to diff against.
  - **This generalizes to every binary the author edits** — `.pptx`, `.docx`, `.xlsx`, images. For
    TEXT his save would still be in the diff and recoverable; for a binary it is simply gone.
  - The cheap habit that makes it impossible: when a landing would overwrite a tracked binary, run
    the dirty check as a separate command, read it, and commit what you find before writing.

- **Never infer from a fragment when the whole is a command away — this governs reading ARTIFACTS as
  much as agents.** The failure class is one thing wearing four costumes, all seen on 260930–261002:
  a live unit judged dead from transcript quiet; a dense ten-finding review judged empty from a
  one-word closing line; a slide paragraph reported as clipped because a single `<a:t>` run was
  read as though it were the line; and a shipped fix nearly reported BROKEN because a probe read
  `result.refusal` when the refusal lives at `result.answer.refusal` — three `null`s that described
  the probe, not the seam. In the third case the claim was false and shipped in a commit message
  before it was caught. Whenever you are about to characterise something, ask what the SMALLEST
  unit is that could carry the whole meaning, and read THAT. The concrete rules that follow, below.
  - **A probe that returns nothing has two explanations, and the likelier one is the probe.** Absent
    fields and empty results are the expected output of reading the wrong path, the wrong file, or
    the wrong revision — so before reporting an absence as a finding, dump the WHOLE object (or
    `ls` the directory, or `git show` the revision) and confirm the thing you were looking for is
    genuinely not in it. A verification that cannot distinguish "not there" from "I looked in the
    wrong place" reports the second as the first, and that direction of error is expensive: it
    condemns working code and sends someone to fix what is not broken.
  - **A throwaway probe you WROTE must assert its own preconditions, or it will hand you a confident
    wrong number.** The bullet above covers a probe that returns NOTHING. The nastier costume is a
    probe that returns something — a count, a verdict, a clean bill of health — computed over the
    wrong thing. Four instances on 261005-261006, all orchestrator-authored, all one mechanism:
    - a `.pptx` table converter matched slides by TITLE, the author had retitled the slide, and it
      converted nothing (its own 0-of-20 guard caught it — the guard is why this one cost minutes);
    - an injection probe's anchor did not match the file's actual indentation, so it injected
      nothing and `validate` reported **clean on an unmodified file**, which was one step from being
      reported as evidence that the engine rejects the edge;
    - an entity-type census mis-read the YAML shape and returned `0 of 77 typed`, when the corpus is
      **160 of 160 typed** — and that figure shipped into a published decision record before the
      design wave re-measured it three ways and refuted it;
    - an `lsof` pre-flight written as `lsof "$F" | head -3 && echo ABORT || echo ok` printed ABORT
      and then wrote the file anyway, because `head` exits 0 on empty input. The guard inverted
      silently.
    **The control is cheap and mechanical: a probe must fail loudly rather than return a value.**
    Assert the anchor matched before editing; assert the denominator is non-zero before dividing;
    assert the parse found the shape it expected (`assert anchor in s`, `assert len(found) > 0`);
    test a conditional's FALSE branch before trusting its TRUE one. And prefer the authoritative
    reader to your own parse — the census above was wrong because it re-implemented YAML traversal
    the loader already does correctly, and the refutation ran `canonicalize` instead.
    A probe with no precondition is not a measurement; it is a number with the provenance removed.
  - **Three SHELL mechanics produce a false absence even when the probe's logic is right, and all
    three fired on 261117 while searching a corpus.** The bullets above are about looking in the
    wrong PLACE; these are about the search never running at all, which looks identical.
    - **zsh does not word-split an unquoted parameter expansion.** `FILES=$(ls ...)` then
      `grep X $FILES` passes ONE argument containing newlines, so grep searches a file that does
      not exist and reports nothing. Build an array — `FILES=(${(f)"$(...)"})` or a glob — and echo
      `${#FILES[@]}` before trusting a zero result.
    - **A pipeline's exit status is the LAST command's**, so `ls missing | sed s/x/y/ || echo NONE`
      never prints NONE: `sed` succeeded on empty input. Test the file, not the pipeline
      (`[ -f x ] && ... || ...`). Same family as the `head`-exits-0 inversion above.
    - **Quoting inside a nested `awk`/`python` one-liner breaks silently** and the interpreter's
      error can scroll past above a wall of empty results.
    **The control is one line: run the probe against a term you KNOW is present before you believe
    a zero.** A corpus search that cannot find `the` is not reporting an absence.
  - **Two further costumes, both found on 261006. First: a probe that GUESSES A SHAPE reports the
    absence of its own guess.** Four in one sitting, all orchestrator-authored against
    `window.mage`, each read at first as a missing feature: `requirements()` was assumed to return
    an array and returns an object; `sanctionedRoute` was assumed top-level and lives at
    `.authoring.sanctionedRoute`; `cases()`/`loadCase()` were invented, the real names being
    `examples()`/`loadExample()`; example ids were assumed to be `{id}` objects and are plain
    strings. `MISSING` was one keystroke from a report that the landed work had not landed.
    **Dump the shape before asserting on it** — `Object.keys`, a recursive key-find, one
    `JSON.stringify` — and prefer the surface's own published description (`describe()`,
    `examples()`) to a remembered name. Note which way the error points: a guessed shape yields a
    FALSE NEGATIVE, so it slanders working code, which is the direction that wastes a wave.
    **Second: a pixel probe must restore the coordinate state its geometry was written in.** The
    F6 focus-ring probe clipped in page coordinates while its subject sat in a scrolled
    `overflow: auto` rail; Tab's minimal-reveal re-scrolled the rail between the two shots and the
    clip then sampled pixels the control had moved out from under. Same commit, same element, ring
    painted and `:focus-visible` matched throughout: 1804/4704 band pixels with the scroll held
    still, 0/4704 through the unrestored dance, 155/4704 under CI's fonts. It read as a WCAG 2.4.7
    regression in a day-old panel and was reported upward as one. Any screenshot comparison must
    hold still everything but the single property under measurement — and its control test must
    show the measurement still goes RED when the property is genuinely removed, or the fix is
    indistinguishable from a weakened probe.
  - **The guessed-shape error has an ENVIRONMENT flavour, and the bullet above does not catch it —
    THREE instances in one session on 261014.** The rule above says *dump the shape before asserting
    on it*, which aims at an API object. The same error aims at the RUNTIME and the SERVING PATH,
    where there is no object to dump: (a) a gate runner invoked `npm` through `subprocess` and died
    instantly on **Node 20**, never having inherited nvm's pinned v24 — the same version skew that
    had silently stopped `html-validate` validating earlier that day; (b) a CI poller returned five
    empty reads because GitHub's single-run payload carries a raw control character and `json.load`
    is **strict by default**, so the failure described the parser and read as "CI is telling me
    nothing"; (c) a post-publish check fetched `book/part7/<file>.html` and got three identical
    **404s at 9,378 bytes** — the published shape is `book/mage-book/<file>.html`. Taken literally,
    (c) reports a broken publish of work that was in fact live, the expensive direction again.
    **So: a probe must pin its own environment and derive its own paths, then assert both.** Prepend
    the pinned toolchain and assert the version before the first real call (`node -v` against the
    `.nvmrc` pin); parse third-party JSON with `strict=False` plus an assert on the key you need;
    and resolve a URL from the artifact that LINKS to it (`grep href= index.html`), never from how
    the repo lays sources out on disk — a built site routinely publishes under a different shape
    than it stores. Identical byte counts across "different" responses mean you are reading one
    error page, not three results.
    A fourth instance, same session, in the EDIT path rather than a probe: this very bullet failed to
    land twice because its anchor was quoted from memory (`show that the measurement` for the file's
    `show the measurement`, then a guessed indent). Anchors are shapes too — `python3 -c` the exact
    `repr()` of the lines before editing a file you have only seen quoted in context.
  - **And an ARTIFACT flavour: a render-based check must assert the render came from the target
    FILE.** The three flavours above guess a shape, an environment, and a scope; this one guesses
    the artifact, and it is the hardest to doubt because the findings come out precise. On 261029 a
    visual-QA agent told to render a 23-slide `.pptx` instead rendered a **stale PDF sitting at the
    repo root with a matching basename**, and returned seven MUST-FIX findings with pixel
    coordinates and zoom-verified detail: title/rule collisions, a label on a panel border, broken
    elbows, detached arrowheads. Every one was real in the stale artifact and already fixed in the
    committed deck. The orchestrator believed it, told the author the published deck carried seven
    visible defects, and dispatched a fix pass that found nothing to fix. **The discriminator was
    one integer: the render had 21 pages, the deck has 23 slides.** So assert `pages == slides`
    before reading a single pixel, render from an explicit absolute path rather than a basename
    match, and write renders to `/tmp` — a stale sibling that never accumulates in the tree cannot
    be matched later. Precision is not provenance: a confident measurement of the wrong artifact
    reads exactly like a confident measurement of the right one, and it points the expensive way,
    condemning work that is already correct. Corollary: a fix agent reporting "all findings stale,
    nothing to change" has SUCCEEDED, and the misleading artifact it names should be moved out
    (moved, not deleted) before the same dispatch repeats.
  - **A brief's `file:line` facts are claims, and the orchestrator is the worst-placed person to
    trust them.** The same failure recurred SIX times on 261004, always by the same mechanism: a
    `file:line` asserted into a brief from a grep hit, without reading enough around it.
    `view-model.ts:926` was cited as a property's text when it is a model's PURPOSE — the brief's own
    exempt category; "~82 API members" conflated an interface's declared members with the 31-callable
    live surface; a model was called ungated when three test files load it; a sanctioned-consumer set
    named an entity a refactor had deleted; and a composition was declared absent that the registry
    declares (`machine-of-entity`). A seventh brief drew five corrections at once. Every instance was
    caught — by the agent, which is the system working, but at the cost of a round trip and an agent
    that had to argue with its own instructions.
    The fix is a step, not more care: **before dispatch, re-read each cited line with its
    surroundings and each cited symbol's definition.** Grep locates; it does not characterise. The
    two instances caught BEFORE dispatch on 261004 were both caught by exactly that step, which is
    the evidence it works. And say in the brief that its ground truth is a starting point the agent
    must verify — the reports that corrected these briefs all came from agents told to do so.
  - **A brief that transcribes TWO lists from one source document inherits that document's internal
    tension, and the agent is left holding it. Reconcile the lists, or state a precedence rule.**
    Three instances on 261104, same mechanism each time: the author's deck reviews legitimately carry
    both a per-slide copyedit pass ("delete this footer") AND a separate preserve list ("do not
    delete every concluding statement — keep these seven"). Those sections disagree about specific
    elements, because he wrote them as successive thoughts rather than as one instruction. I copied
    both into the brief verbatim and shipped the conflict: 3-4-1's slide 22 appeared in the delete
    list and the keep list with *different quotations of the same footer*; 3-3's slides 9 and 12 were
    marked delete in one section and retain in another. Every one was caught by the agent, which is
    the system working, at the cost of a round trip each.
    **The source document is not wrong — a review is allowed to think out loud. Reconciling it is the
    brief's job.** So before dispatch, diff the two lists against each other and resolve every
    overlap; where the resolution is genuinely the author's call, write an explicit precedence line
    (*"§8's verdict table overrides §2 where they conflict"*) rather than leaving two instructions
    standing. Cross-DOCUMENT precedence is easy to remember and I did state it; the within-one-review
    case is the one that slips, because both halves arrive in the same file.
    Corollary for the agent's side: **tell the brief's reader that a delete-vs-keep collision is an
    authoring error, not a judgment call** — keep the substance, revise the wording if needed, and
    name the conflict in the report so the brief gets fixed instead of the next agent rediscovering it.
  - **Measure the PRESENTED set, and never measure a deck mid-wave.** Two orchestrator measurement
    errors on 261104, both of which produced a confident wrong number about finished work. (a) A
    TIMING total that counted every slide before the `UNUSED SLIDES` divider — which silently
    includes slides carrying `show="0"`, so a 26-slide lecture reported as 28 and its budget looked
    breached. Resolve hidden slides explicitly (`show="0"` on the slide part) and report
    presented-vs-hidden. (b) A deck flagged as 7 minutes over budget when the figure was a
    *checkpoint*: the agent was between its two passes and the trimming pass was built but not yet
    committed. The agent refuted it with `sldId` evidence. **A deck with a live agent on it has no
    final numbers**; verify after the return, not during. Related trap the same day: two slides write
    `TIMING: 1.0 minute.` (singular), so a regex requiring `minutes` under-reports the total by 2.0
    and reports those slides as untimed.
  - **A fresh worktree is NOT a clean baseline for a check that reads derived or
    gitignored state — it answers a different question and the answer looks identical.**
    The costume this wears is "let me verify at the pre-change commit": `git worktree add
    <tmp> <sha>` reproduces only what git TRACKS, so any check whose inputs include
    build output, emitted trees or ignored assets runs against a thinner world and
    reports CLEAN. Measured 261112 on the BLOCKING svg page-fit gate: the real tree
    failed, the fresh worktree at the identical commit passed, and that false clean was
    read as proof a merge had caused the failure. It had not — the cause was stale
    `book/latex/build/**` output that no worktree would ever contain. Acting on it cost
    a `git reset --hard` on main and a re-merge, both unnecessary.
    **So: to test whether a commit is the cause, revert IN PLACE and re-run there**
    (the reset is what finally proved it — the red survived the merge's removal), or
    seed the worktree with the same derived state before trusting a clean. The general
    rule is the one above about search scope, aimed at TIME rather than PATH: a
    complete check of a thinner tree reads exactly like a complete check.
    **Same class, third axis — a check that SKIPS its subject reports nothing, and
    nothing reads as pass.** Measured the same day: the course lander word-band gate
    returned no finding for a lander that is roughly double its band, because the check
    opens with `if status != "ready": continue` and that lander is `draft`. "Not flagged"
    meant "not examined". So before reporting a check as clean for ONE subject, confirm
    the subject was in scope — read the check's own predicate, or assert the subject
    appears in whatever the check enumerated. A gate that silently skips is reporting on
    a set you did not choose.
  - **A premise taken from a DESIGN DOC is a claim about the past, and the step above cannot catch a
    stale one.** Re-reading a cited line confirms the doc says it; it does not confirm the doc is
    still true of the code. Three briefs on 261005 stated a load-bearing premise accurately quoted
    from a doc and false at HEAD: the render brief said the forbidden generic fallback *"ships today"*
    (§A.3's own measurement — a commit that removed it was already an ANCESTOR of the wave's baseline);
    the ceiling brief said a student *"cannot author a budget requirement"* (the schema has carried
    `within:` for a version, and the Sensor Node ships exactly that requirement); the migration brief
    said the join gate *"compares two recorded strings"* (Phase 2's wording — it already interpreted
    through `verify`). Each wave refuted its brief and did the right work anyway, so the cost was a
    redirect rather than a defect; a brief that had been BELIEVED would have produced three wrong
    changes.
    The step: **when a premise is "the code does / does not do X," cite CODE at the brief's base sha
    — never a doc that asserts it.** A doc may motivate the work; it may not supply the fact. And
    keep the standing instruction that makes the failure cheap: every brief tells the agent the
    premises are a starting point and asks it to report what the brief got wrong. All three
    corrections above came from that sentence.
  - **A negative claim is only as wide as the search that produced it, and the step above cannot
    catch one.** The dual of the bullet above, and the more dangerous half: that step says *re-read
    each cited line*, which is unavailable when the finding IS that nothing matched. Twice on 261004
    the orchestrator asserted an absence from a shaped search. A grep of `models/` — the four
    SELF-models — found no `executes_in_state` and produced the conclusion that the property was
    unused; it lives in `examples/document-processing/system.mage.yaml`, and `src/quant/charge.ts`
    calls it "the join entity accounting runs on", so the brief that nearly shipped would have sent
    an agent to delete a live feature. Then a grep for `sum`/`min`/`max` as operator names found none
    and produced "quantity aggregation is machinery we do not have" — it ships and runs in CI, and
    the operators are absent because the FORM fixes the aggregation while the query selects the set
    (`a target selects WHICH executions — never how they aggregate`). A design question was put to
    the author on that false premise and had to be withdrawn.
    Both misses were structural, not careless: the first was scoped to the wrong subtree, the second
    searched for a spelling the design deliberately does not use. **So before writing an absence into
    a brief, widen it on all FOUR axes — PATH (is the subtree the whole corpus?), SPELLING (would the
    codebase name this differently?), SHAPE (could the capability exist without the token you
    searched for?), and TREE (am I searching the base the BRIEF will be cut from?).**
    **TREE was added 261005, after the class recurred twice on that axis in one session** — and both
    times the search itself was flawless, which is what makes it the nastiest of the four. (a) A probe
    counted quantity-decided requirements on `main` and the figure went into a brief cut from a feature
    branch that had two more; the agent corrected it. (b) A survey of the browser suite globbed
    `test/browser/*.test.mjs`, concluded no test drives a student's click-path through edit-and-recheck,
    and commissioned a design for the gap — the refuting file was `test/browser/a11y/keyboard.test.mjs`,
    one directory down, in a subdir the same session had already listed. **A complete search of the
    wrong scope reads exactly like a complete search.** So: run the probe on the brief's base sha, and
    when a glob answers a question about a whole tier, check whether that tier has subdirectories.
    Then write the negative as a premise to refute and name the search that produced
    it, so the agent can widen what you narrowed. That is what caught both: the joins brief said "if
    any part of this does not survive your own reading, say so and stop", and the quantification brief
    asked for evidence either way — the first was confirmed, the second refuted the premise it was
    sent to check.
- **A fifth axis, PROVENANCE: before you brief an edit to a path, establish what git thinks of it.**
    This repo generates heavily, and several high-traffic paths are artifacts or ignored, so the file
    you *find* is not always the file you may edit or commit. Verified 261005: **`book/_typst/`** is
    gitignored (`.gitignore:51`) and regenerated by `book/book_typst.py` — the chapter sources are now
    `book/latex/sources/` with metadata comments. The original `.md` paths are generated compatibility
    views (`python3 tools/mage_latex.py sync`), never editable prose; **`handbook/dist/course-landers-stapled.md`** is emitted by
    `handbook/scripts/build.py` from the `course/lectures/<act>/<unit>/index.md` sources that guidance
    documents nonetheless cite, because the stapled file is what a human reads; and
    **`book/_design/drafts/`** is gitignored (`.gitignore:122`), so a `git commit -- <that path>` dies
    with *"did not match any file(s) known to git"* and commits nothing — a session can believe it
    banked durably when it committed nothing at all. The 261005 near-miss: a brief was composed
    against `book/_typst/mage-book-02-Chapter2.typ` and would have had the agent edit a build artifact
    whose every change the next regen discards. So: `git ls-files <path>` (empty ⇒ untracked) and
    `git check-ignore -v <path>` before briefing; and when a file looks generated, find its emitter
    with `grep -rn "<basename>" --include="*.py" .`. Derived view artifacts (`book-models/*.json`)
    are **re-derived through their generator, never hand-edited** — renaming a chapter heading is a
    join that reaches `outline.json`, which has its own freshness-drift check.
- **Where a colour original has been followed by a black-and-white rendition, that figure has TWO
  sources — and the one you find first is probably not the one that ships. Edit both, or they
  diverge permanently.** This is a **transitional state, not a property of every figure**: it
  applies only where the publisher grayscale pass has already produced a monochrome candidate, and
  it ends when that pass does. The cheap test before assuming either way: look for a
  `book/tikz/figures/<name>.tex` beside `book/assets/<name>.svg`. No candidate, one source.
  Measured 261111 while removing a panel from Figure 4.11.
  - **The shipped asset renders from the authored SVG**, `book/assets/<name>.svg`.
    `mage_latex.py:145` names its PDF by hashing the SVG's **path**, not its content —
    `book/latex/assets/<name>-<10hex>.pdf` — then calls `render_svg_cached`. Two consequences
    that read backwards if you assume content-hashing: the asset **filename never changes when
    you edit the figure**, so no `\includegraphics` path needs updating; and that PDF is
    gitignored (`/book/latex/assets/`), so it is created, never committed.
  - **`book/tikz/figures/<name>.tex` is the PUBLISHER's grayscale candidate**, compiled by
    `tools/mage_tikz_review.py` into `latex/build/tikz/candidates.pdf`. It is a parallel
    rendition of the same drawing, not the book's copy. I edited it first and would have
    shipped an unchanged figure.
  - **`book/tikz/inventory.json` is an INPUT, not an output** — `mage_tikz_review.inventory()`
    READS it and only appends nav records in memory. So it is hand-maintained, and its `caption`
    field duplicates the manuscript caption: a caption edit must touch both or they drift.
    (`mage_tikz_charts.py` DOES generate receipts, but only for quantitative charts, and it
    writes `required_terms=[]` — a receipt with hand-authored required terms was review-authored
    and is yours to edit.)
  - **The receipt's hashes have checkable semantics, so check them rather than guessing:**
    `source_sha256` is sha256 of the SVG and `candidate_sha256` sha256 of the TikZ `.tex` — both
    verifiable with `git show HEAD:<path> | shasum -a 256`. The `proof_sha256` / `page` /
    `width_bp` / `height_bp` / `geometry_findings` fields come from the review compile. **Do not
    estimate those**; leave them stale with a key that names them, or run the compile.
  - **CHANGING A FIGURE'S CONTENT MEANS RETIRING ITS REVIEW RECORDS, and that is enforced at
    PRE-PUSH ONLY.** `tools/mage_tikz_review.py` compiles the candidate pool and audits its text
    against `book/tikz/{typography,layout,style,fidelity,grayscale}-review.json`; delete a label
    and the audit refuses with `Semantic typography differs from review: [... "text": "Design",
    "problem": "missing text or changed capitalization"]`. Neither `catalog.py validate` NOR
    `catalog_tests.py --tier1` reaches this — both went green on the 261111 panel removal that
    the push then refused. **So a figure edit can be fully green locally and still be refused.**
    Check the prose fields too, not only the mechanical ones: the same change left
    `fidelity-review.links_and_groups` and `grayscale-review.rationale` describing a panel that
    no longer existed, and neither is audited, so nothing would ever have told you.
  - **Verify that chain in ~2 minutes instead of paying a ~15-minute push:**
    `timeout 1200 python3 tools/mage_tikz_review.py --figures-only` — the gate itself reached the
    failure at 113s. It VALIDATES and does not regenerate these records, so they stay
    hand-maintained. A green run prints `N figures; N checks; 0 findings` for semantic typography
    plus a 0-finding geometry audit.
- **Deleting part of a figure MAGNIFIES what remains — it does not shrink the figure.** Every
  figure in the book is `\includegraphics[width=\linewidth]` (135 of 135; zero fractional widths).
  So removing a panel narrows the viewBox and the survivor is scaled UP to the same printed width.
  On 261111 deleting one of two panels would have taken 10.27pt labels to **~16.6pt in a 10pt
  book**, which looks like a rendering bug and is really arithmetic. The fix is to **re-lay the
  survivor out to fill the ORIGINAL viewBox width at unchanged font sizes**, not to narrow the
  include (that would be the book's only fractional width, against the uniformity the 135 share).
  Verify by measuring, never by eye: render the asset, read its MediaBox, and compute
  `scale = 450 / native_width_bp` (the text block is 450bp = 6.25in, which is also the
  `maximum_dimensions_bp` the reviews pin), then `label_pt = svg_px * 0.75 * scale`. Hold that
  number equal to its pre-edit value and the type cannot drift. Related: a `wrapfig` is usually
  unavailable for these — holding label size inside a wrap column needs ~0.46–0.62\linewidth,
  which leaves a prose column too narrow to read.
- **A deck PowerPoint offers to REPAIR: get the repaired copy, diff the packages, and rank parts by
  byte delta — but remember the delta shows what PowerPoint REMOVED, which is often collateral, not
  cause.** Measured 261103 on `3-2-Data-Management.pptx`, where **every tool we own passed**: zip
  integrity clean (151 entries, 0 dups, `testzip()` None), `python-pptx` opened all 29 slides, and
  `tools/pptx_validate.py` reported **0 OPC / 0 schema** with the schema layer confirmed run. The
  author hit *Repair*, saved a copy, and the package diff localised it in one step — 145 parts differed
  by ~1 byte of XML-declaration re-serialisation, and **one part differed by 3,390 bytes**.
  - **Rank by delta, not by presence.** The outlier part is the lead; the 1-byte crowd is noise.
  - **The big delta was a `<p:timing>` block PowerPoint had stripped — and that was NOT the cause.**
    Repair discards animations as a matter of course. Reasoning backwards from the deletion produced a
    confident wrong diagnosis, and the instruction built on it ("timing is never legitimate, remove
    it") nearly destroyed an author-built animation. `<p:timing>` is in **20 of the course decks**,
    written by PowerPoint itself whenever the author adds a build.
  - **The two actual PowerPoint-fatal defects, both invisible to every gate above**, were *referential*
    and *structural*: a **`<p:spTgt spid="N">` targeting a shape id absent from the slide** (slide 14
    animated shapes 7 and 8, which had been deleted), and a **`custGeom` missing its `<a:rect>`**
    (slide 28). Check both directly — they are two cheap scans:
    `set(spTgt spids) - set(cNvPr ids)` must be empty, and every `custGeom` must carry `rect` + `pathLst`.
  - **A shape id on a slide is `p:cNvPr` — PRESENTATIONML. Get this wrong and the scan above inverts
    into a false alarm on every animated deck you own.** The namespaces are
    `p = http://schemas.openxmlformats.org/presentationml/2006/main` (both `spTgt` AND the shape
    `cNvPr`) and `a = .../drawingml/2006/main` (`custGeom`, `rect`, `pathLst`). `a:cNvPr` exists but
    appears only inside charts, diagrams and some graphic frames, so a scan keyed on it alone finds
    almost no shape ids and reports nearly every target as dangling. Take the UNION of both to be safe.
    Measured 261104: `a:cNvPr` found **0** ids on a slide holding **29**, and the scan called **7 of 9**
    Act III decks structurally broken — including six the author had personally opened in PowerPoint
    and confirmed clean. The orchestrator wrote that scan **from the line above**, which named
    `cNvPr` without its namespace; the guidance was followed exactly and still produced the wrong
    answer. **So assert the precondition and the scan cannot lie to you:**
    `assert ids, "no shape ids found — wrong namespace"`. The membership of the failing set is the
    other tell: when a scan condemns work that was independently verified, suspect the scan.
  - **The dual of that trap: a namespace-BLIND match COLLIDES. `tag.endswith('}sldId')` catches both
    `p:sldId` and `p14:sldId`, and sums them.** The two bullets above are wrong-PREFIX errors — I
    matched the wrong namespace — so following them does not save you here, where the error is
    matching too much. The two tags carry different meanings: `p:sldId` inside `p:sldIdLst` is the
    presentation order, `p14:sldId` inside a `p14:section` is section membership, and a whole-tree
    `iter()` counts every slide once for each. Measured 261106: a **41**-slide deck reported as
    **82** (41 + 41), and the conclusion drawn from that — "the deck has been duplicated" — would
    have discarded a healthy in-flight restructure. Scope every match to its parent element. Related,
    the same hour: an attribute-adjacency regex, `p14:section name="…"`, reported **0 sections** on a
    deck holding **5**, because the attributes are not adjacent in the serialized form.
  - **So for deck FACTS, stop hand-rolling the reader — `deck-inspect` already reports sections,
    notes and the hidden flag** (the bullet below gives its output and its one parsing trap). Every
    wrong answer in this family came from a probe written to answer a question the canonical reader
    already answers. If you are about to write Python or a grep to count slides, resolve sections, or
    find parked slides: don't.
  - **Better than the surgical fix: RE-EMIT, do not patch.** For every slide whose shape set changes,
    re-emit the whole `<p:timing>` tree through the typed timing mutator rather than editing the
    existing one — then an effect **cannot outlive its shape by construction**, where excision only
    makes the orphan *detectable afterwards*. And when a slide loses ALL its animated shapes, **strip
    its timing entirely rather than leaving an empty sequence**: an empty `<p:timing>` passes a
    dangling-target scan while still being wrong. Measured 261104 — the one deck agent that worked
    this way returned 0 dangling across a reorganization that added a slide, replaced two and added
    reveals, and said so unprompted; the briefs that specified excision instead got the same result
    only because the agents were careful. Where excision is still the right call (removing a few
    effects from an otherwise untouched author-built sequence), excise only the dangling effects —
    the rest of the author's build is legitimate and unrecoverable if dropped.
  - **Deck statistics come from `ada-tool deck-inspect`, not a hand-rolled `python-pptx` probe.** It
    emits per-slide `hidden`, `notes` and section membership, so presented-vs-hidden counts, TIMING
    totals and section audits all fall out of one JSON dump. I hand-rolled that probe about EIGHT
    times in one session and got it wrong once — counting `show="0"` slides as presented, which
    reported a 26-slide lecture as 28 and made its budget look breached. A ninth hand-rolled copy is
    not the fix; the canonical reader is. (Parse `--output <file.json>`, not stdout: the verbs print a
    PLAN preamble and a `##PHASE_TIMING##` line around the JSON, so `json.loads(stdout)` fails.)
  - **`ppt/slides/slideN.xml` is NOT presentation position N — resolve through `sldIdLst`.** Part
    filenames reflect authoring history, not order; any deck that has had slides reordered, parked or
    swapped is scrambled, which is all of them. Measured 261105 on a reliability deck: position 19 was
    `slide17.xml`. A probe keyed on the filename reads a DIFFERENT slide's build tree and reports its
    click order with full confidence — the guessed-shape error aimed at the artifact, pointing the
    expensive way (it condemns a slide that is correct). `deck-inspect` is already in presentation
    order; prefer it. The orchestrator made the same mistake a day earlier by indexing hidden slides on
    filenames while counting them in presentation order, and reported a 75-minute deck as 65.
  - **Parking or resequencing a slide silently falsifies every speaker note that points at another
    slide by position.** After any such change run `python3 tools/deck_note_refs.py <deck> --since
    <ref-before-the-change>` and triage its HIGH band. Advisory, never a gate — see its docstring.
  - **A section is a slide-ID LIST, so reordering a slide does not move it between sections.** Parking
    a slide — `show="0"` plus a move behind the UNUSED divider — leaves its ID in whatever live section
    it started in, so the section still counts a hidden slide and the ranges stop being contiguous.
    Move the ID explicitly. Verified 261105 across three decks; two had section lists that were
    *structurally* broken rather than merely misnamed (stale IDs, scrambled order, a phantom section
    whose eight IDs all dangled).
  - **A reveal has THREE failure modes, and a flat render shows none of them.** (1) Promised in the
    notes and never built. (2) Built correctly but spoiled by the slide's own TITLE, which already
    states the figure the later click reveals — the build is right and useless. (3) Built BACKWARDS:
    the answer card in an earlier click group than the question card. All three were measured on
    261105; mode 3 was found inside a sequence the author had marked protected. So an author reviewing
    rendered slides is unreliable in BOTH directions — the same day produced three reveal defects
    reported that did not exist, two real ones that went unreported, and one inverted build nobody
    suspected. **Parse the click groups and report the ORDER**, not merely that the ask and the answer
    sit in different groups.
  - **Three deck-authoring rules the author states as standing instruction, 261105. They govern every
    slide you touch, not only the one you were sent to fix.** All three are about the same mistake —
    treating a thing a reader perceives as ONE object as several objects to animate or compose.
    1. **An arrow or connector animates WITH the boxes it joins, never on its own click.** A line
       arriving before or after its endpoints is meaningless on screen. Corollary found the same day:
       an "unexplained dark rectangle" on a slide turned out to be a *collapsed arrow* — a connector
       animated independently, rendering as a bar before its endpoints arrived. The author could not
       tell what it was, which is the whole argument.
    2. **A header box and its own text box are ONE beat — never two clicks.** *"it's going a little
       overboard with separate animations for header box and its associated text box."* The author
       demonstrated the fix in his own save rather than only describing it: he merged each
       `ModelLabel` with its `ModelBody` and took a slide from 12 click groups to 7, keeping only the
       terminal reveal. That save is the house form; follow it over any prose description.
    3. **Text goes in a text box layered over a background shape — never as the text of the coloured
       box itself.** *"Claude should use text boxes separate from the background color box, as it has
       done in the past."* The failure mode is that fill-shape text cannot be inset, aligned or
       wrapped independently of the fill, so dark bands end up with unfixable formatting.
    **When re-emitting a slide's timing for any reason, collapse label+body and line+endpoint groups
    even on slides nobody asked you to change**, and report what you merged. Over-animation is the
    default failure of a generated build: a mutator that can target every shape will, and the reader
    experiences a flicker of fragments rather than a sequence of ideas.
  - **The session scratchpad is shared across concurrent agents — `mktemp -d` per unit, and assert the
    package.** Measured 261105 with six deck agents live: one had a directory it had unzipped its deck
    into silently replaced by a different 33-slide deck, and a probe script of its own overwritten
    mid-run. The clobbered probe then reported one deck's slide labels as another's. It was caught by a
    slide-part-count precondition, which is the whole defense — assert the count or SHA the package
    against the file on disk before trusting a number from it.

- **Reading OOXML text: runs are not lines. Join the runs inside each `<a:p>` before you compare
  anything.** PowerPoint splits a single sentence across arbitrarily many `<a:t>` runs and re-splits
  them on every save, so a run routinely begins mid-word — the 261001 instance was a run starting
  `raw boxes and arrows…` because `…why do SWEs d` ended the run before it. Diffing runs therefore
  invents edits that never happened and hides real ones; diff PARAGRAPHS. The same caution applies to
  any claim about on-slide wording: extract per-`<a:p>`, join, then compare. (Sibling gotcha: a
  `slidenum` field's `<a:t>` is a stale RENDER CACHE, not the position — see above.)
- **Writing OOXML: child ORDER is schema-constrained, and `append` silently violates it.** lxml will
  attach an element wherever you put it and python-pptx will save the file without complaint, so the
  deck looks fine until `pptx_validate` refuses it — or PowerPoint offers to repair. Measured 261112
  widening a 6x3 table to 6x4: `a:tr` is `(tc+, extLst?)`, the rows already carried an `extLst`, and
  appending the new `a:tc` put it AFTER that, producing seven `Sch_UnexpectedElementContentExpecting
  Complex` findings naming "unexpected child element a:tc". Insert positionally against the schema's
  sequence rather than appending — or append, then reorder the children by type before saving. The
  repo-wide rule this is an instance of: **run `tools/pptx_validate.py` after ANY programmatic OOXML
  surgery**, because the authoring library is not a schema checker and the next reader may be
  PowerPoint. Same session, same class: a hand-built section id of `{00000000}` passed every local
  check and failed the GUID pattern — section ids are full GUIDs (`uuid.uuid4()`), not short hex.
- **An agent's state comes from a content probe, not a surface signal.** Silence, a terse closing
  line, a short tool count, a stale task-output file — none of these distinguish a dead unit from a
  working one, or an empty review from a dense one. **The task-output file's mtime is not a liveness
  signal at all:** on 261001 one sat frozen for 40 minutes while the agent it belonged to committed
  three times and staged a fourth. Probe the content instead. For liveness: `git log --format=%cI`
  for commit times, and `git status --porcelain` on the artifact — a staged-but-uncommitted change
  means the unit is mid-commit *right now*. For a review: read the report body, never the final
  message. Both directions cost real work on 260930–261001 — a unit judged dead after an hour of
  transcript quiet was live, and a `git checkout --` was staged over its uncommitted fixes (its index
  lock is what stopped it); a review judged empty from a one-word tail held ten measured findings,
  two of which inverted an author's intent. The asymmetry is the point: a probe costs seconds, and
  acting on a wrong inference destroys work or discards a finding nobody will look for twice. A
  corollary for whoever holds the tree: a live unit's staged work sits in the SAME index you are
  about to commit from, which is the second reason `git add -A` is banned here — stage named paths,
  or you will author a commit containing another writer's in-flight work.
- **A read-only agent must write its report to a scratch file — "your final message is the
  deliverable" loses the work.** The bullet above says to read the report BODY and never the final
  message; a read-only survey has no body, so there is nothing to read. On 261003 a layout-engine
  survey spent 15 minutes, 68 tool calls and 207K tokens, and its completion arrived as the single
  word `Complete.` — every finding gone, despite a brief that said in terms "return your findings
  inline as your final message — that text IS the deliverable." The transcript is no fallback: it is
  the full subagent JSONL and reading it overflows the orchestrator's context. Recovery exists —
  `SendMessage` by name resumes a completed agent from its transcript and a prioritised, word-capped
  request gets the findings — but it costs a second round trip of the same length. So: when the
  deliverable is analysis rather than code, have the agent **write the report to a scratch file
  outside the repo working tree** (the session scratchpad or `/tmp`) and reply with only that path
  plus three lines. It stays read-only with respect to the tree — no worktree, no collision with
  in-flight writers — and the deliverable becomes durable and selectively readable. A file is the
  artifact; a final message is a courtesy.
- **An agent killed mid-task has usually FINISHED more than its last line says — verify and commit on
  its behalf before redoing the work.** Two waves died to a session limit on 261002 with zero
  commits, each ending on a line like "Now the node-tier test." Both were in fact COMPLETE,
  including the tests they said they were about to write: `tsc --noEmit` was clean and the suites
  were green at the recovered trees (634 and 642). The recovery is cheap and the rework is not, so
  the order is: probe the worktree (`git status --porcelain` for the surface, `git diff --cached`
  for anything staged), run the FULL gate set yourself at that tree, then stage named paths and
  commit on the agent's behalf — noting in the message that the orchestrator recovered it and what
  was verified, since the commit is not the author's own claim. Only redo work the gates reject. A
  dead agent's closing sentence describes its INTENT at the moment the process stopped, which is a
  statement about its plan and not about the disk.
  - **Decide what to do with the recovered work by whether it is INDEPENDENTLY VERIFIABLE, not by how
    finished it looks.** Three deaths on 261105 — an arm-and-exit, an API "connection closed
    mid-response", and a 600 s stall — made the orchestrator re-derive this each time, so it is
    written down. **Structural work verifies and should be banked**: a slide reorder checks against
    `sldIdLst`, section integrity against the slide-ID lists, a stylesheet sync against its parity
    check. **Prose does not verify** — an unwritten paragraph and a wrong one look identical on
    disk — so re-dispatch it rather than guessing, and tell the new agent which half is already
    committed so it cannot redo it. **Commit the verifiable half even when the rest is missing**: a
    half-finished round is a fine commit and a dirty tree is not, because the hook force-stages a
    bare `*.html` glob at any depth and any sibling's next commit sweeps whatever is sitting there.
  - **When you bank work whose own verification never ran, say so IN THE COMMIT MESSAGE.** The
    261105 type-scale raise was committed with its 36-measurement overflow sweep unrun, because
    leaving six pages dirty was the worse risk; the message states that plainly and a follow-up
    agent ran the sweep. A commit that looks clean implies a verification that happened — if it
    did not, the message is the only place that can say so, and silence there is the expensive kind.
- **COMMIT BEFORE YOU REPORT. An agent that stops with work only in the working tree has banked
  nothing, and a worktree clean destroys it.** Third instance on 261006: an agent wrote a 25 KB test
  file, left it UNTRACKED, and reported *"Still running; a11y progressing through the keyboard
  suite."* It was not running; it had stopped. The file survived only because the orchestrator
  probed the directory instead of believing the sentence, ran the suite (8 pass), and committed on
  the agent's behalf. The two earlier instances had at least committed first, so their misleading
  reports cost a duplicate dispatch rather than the work itself.
  - **So briefs must say it, in the gate block:** commit as the LAST action, before composing the
    final report; never end a turn with uncommitted changes; and if a verification is still running
    when the budget runs out, commit what exists and say what is unverified. A report describes
    intent; the commit is the only thing that survives.
  - The orchestrator's half: on EVERY return, `git status --porcelain` the worktree before accepting
    a completion. Untracked work plus a confident closing line is the shape this failure takes.
  - **For a LONG multi-item job, commit after each ITEM, not once at the end — "commit as the LAST
    action" is the floor, not the whole rule.** Read alone, the bullet above says to commit once,
    at the end, which is exactly what loses everything when the process dies mid-task. Three agents
    died on `API Error: Connection closed mid-response` on 261118, two of them hours into a deck
    rebuild with nothing committed. Both were recoverable only because the orchestrator probed the
    worktree instead of re-dispatching, and one of them had in fact finished all seven of its edits
    while its closing line said it was starting the fourth.
    So a brief covering N numbered items should say: commit after EACH item, backgrounded, with a
    pathspec; a half-finished round is a fine commit and a dirty tree is not. The cost is N hook
    runs instead of one; the alternative is losing an hour of work to a dropped connection. Keep
    the final commit too, for whatever the last item left.
- **The 261006 browser-tier wedge is FIXED, and concurrency was never the mechanism.** The tier
  hung at ~0.11 s of CPU five times that day (19m46s in one agent, the pre-push gate, finally a
  GitHub Actions run — a fresh machine with no stale profiles and no concurrent agents, which is
  what ruled the environmental theories out). The mechanism, reproduced in ISOLATION and then
  watched both fail and pass: `composed-view.test.mjs`'s after hook called `shutdown(server,
  browser)` POSITIONALLY where the signature takes one `{ browser, server }` object, so both
  destructured to `undefined`, the hook cleaned up nothing without a sound, and the leaked server +
  Chromium handles kept the child process from ever exiting — `node --test` waits on the child
  forever. The "two runs wedge, one passes" observation was two independently-wedged runs side by
  side; the file wedged every run, and a `timeout`-bounded run prints its full pass summary on
  SIGTERM, which is how a wedge read as "passes clean in isolation."
  - **The harness now makes this failure class loud and bounded** (all sabotage-verified): the
    call is fixed; `shutdown` throws on any wrong call shape; a leak watchdog in `harness.mjs`
    turns any still-leaked browser/server into an exit-1 red ~60 s after the file's tests finish,
    naming the resource and its creation stack, then force-releasing it; `--test-timeout=300000`
    on the browser tiers bounds mid-test wedges; and the three CI browser steps carry
    `timeout-minutes` as the outer belt.
  - **Concurrent tiers are now actually safe, verified** — two full `test:browser` runs at once,
    both 173/0. That took removing the tier's LAST fixed port (8143, `workbench.test.mjs`): two
    overlapping tier runs raced for it and the loser cancelled a whole file's tests (37) on
    EADDRINUSE. Every suite now starts on a kernel-chosen port, and the harness no longer exports
    a default port or origin to regress onto.
  - Killed runs no longer poison the tmpdir: every launch gets an explicit `wb-browser-*` profile
    dir the harness itself removes on every path, and the harness sweeps profile dirs older than
    a day at startup (12 stale `puppeteer_dev_chrome_profile-*` dirs had accumulated by the time
    the wedge was measured — a symptom of killed runs, not a cause of wedges).
  - Still keep tier runs `timeout`-bounded in briefs (the bullet below): the watchdog covers the
    leak class it can see, and an outer bound is what catches the class nobody has met yet.
- **Resuming a COMPLETED agent with new work DOES work — its closing report is what lies. Verify the
  disk, and never re-dispatch on the strength of a terse reply.** Twice on 261005 a finished agent
  was handed a new assignment by `SendMessage` and answered as though it had done nothing: one
  replied *"Complete. 3 commits, clean tree, unpushed, gates green. No orchestrator actions
  taken."*, the other *"Task complete. Orchestrator-scoped hook; no action."* **Both had in fact
  done the work** — the first landed the cross-wave reconciliation it was sent to do
  (`dc0ddfc3f`, a third verdict state that discharged both pinned findings), the second applied a
  911-line copyedit across a 33-slide deck, confirmed later by probing the file for two of the
  spec's judgment-call landmarks. A finished agent wakes with its own final report as the nearest
  frame and tends to re-emit it, so the report describes its PREVIOUS state while the tree holds the
  new work.
  - **The expensive move is believing the report.** Reading "no action" as a no-op produced a second
    agent dispatched onto the same `.pptx`, which raced the first. Only the second agent's
    exact-match failsafe — every old string already replaced, so exit without saving — stopped a
    whole-package overwrite with no partial-credit version. That is the orchestrator committing the
    never-infer-from-a-fragment error against an agent's PROSE, where the rule is usually invoked
    against a `grep` hit or a slide run.
  - So: after any resume, probe the artifact (`git log`, `git status --porcelain`, or the file
    itself) before concluding anything, exactly as for liveness. And if a branch already carries a
    fix, check for it before dispatching a second agent to produce one — two agents converging on
    one defect is pure waste, and the one that rebased first usually wins on merit.

- **A stale branch over a BINARY artifact is a revert by default. Diff the file's history on main
  before merging it.** Decks, `.docx`, `.xlsx`, images and rendered PDFs take the whole blob on
  merge: no conflict markers stop you, there is no partial credit, and the loss stays invisible
  until somebody opens the file. Before landing any such branch:

      B=$(git merge-base main <branch>)
      git log --oneline "$B"..main -- <path-to-binary>     # any output = merging REVERTS it

  Measured 261006: a 24-hour-old branch subject *"deck 2-2-2: the two tables become TABLES"* looked
  exactly like unlanded work worth recovering. Main had moved **5 commits** on that deck — including
  `5777381fe`, *the same task redone on the author's current version*, plus two new demonstration
  slides and the author's own final save. Merging would have discarded all five silently.
  - **Be suspicious when the subject line agrees with you.** The stale branch and the landed commit
    had near-identical subjects *because they were the same task done twice*; the subject is what
    makes the superseded branch look like the missing piece.
  - The text reflex is the opposite and still correct: recover stranded TEXT branches. When one will
    not merge because surrounding content moved, check whether the target strings survived and apply
    the edits directly to current main rather than resolving unrelated conflicts — that worked the
    same day for a Learn copyedit (5 strings intact, applied by hand, 1521 pass / 0 fail).
  - **The same hazard at BRANCH scope, which is the common case in a busy checkout: a worktree
    branch carries a stale copy of EVERYTHING that landed after it was cut.** The bullet above
    tells you to check the history of the file you came for; that is not enough, because the branch
    also silently holds the pre-landing version of every other file anyone has touched since.
    Measured twice on 261201: a branch cut minutes earlier carried the previous version of a deck
    that had just been published, and a second one additionally carried a stale lander, six stale
    figures, and twenty-odd files of a concurrent session's book work. Landing either wholesale
    would have reverted all of it, with no conflict and no warning.
    - **Before landing, LIST the branch's whole footprint** — `git diff --name-only main..<branch>`
      — **and land only the paths the task owns.** Extract a path-scoped patch
      (`git diff main..<branch> -- <unit-path>`) for text, or `git show <branch>:<path> > <path>`
      for a binary, then verify by object id. Never `git merge` a branch in a checkout where
      anything else has landed since it was cut.
    - **Then assert the negative.** After applying, confirm the files you did NOT intend to touch
      are still unmodified: `git diff --quiet HEAD -- <other-unit>`. That is the check that catches
      the revert you did not think to look for, and it costs one command.

- **`fatal: Unable to write index` means a stale `index.lock` — and in THIS repo it is not where you
  will look.** gc is a submodule: `governance-catalog/.git` is a FILE, not a directory, so `ls
  .git/index.lock` reports *"Not a directory"* and sends you hunting a permissions or disk problem
  that does not exist. Resolve the real gitdir first:

      G=$(git rev-parse --git-dir)        # → ada-tool/.git/modules/talks-and-notes/governance-catalog
      ls -la "$G"/*.lock

  Measured 261006: a merge died mid-write when the session outage killed its git process, leaving a
  **zero-byte** `index.lock`. Every subsequent `git merge` failed identically, and `df` showed
  104 GB free — the disk-full hypothesis the message suggests was wrong twice before the lock was
  found. **Prove it is orphaned before removing it** — `lsof "$G/index.lock"` returning no holders,
  no `git merge|commit|stash` in `ps`, a stale mtime, and 0 bytes meaning it was never written. A
  lock a LIVE process holds is doing its job; deleting that one corrupts a real operation.
  - **The sibling `next-index-<PID>.lock` NAMES THE OWNER — check that first.** 261106: a 347 KB
    `index.lock` beside `next-index-7208.lock`; PID 7208 was alive, mid-`pre-commit`, and its commit
    landed. The 0-bytes-and-stale-mtime test above explicitly did NOT fit, so the documented recovery
    was one keystroke from destroying a live commit. A PID is a stronger discriminator than size or age.
  - **Bound a commit at 1800s, not 540s, whenever the fleet is busy.** The hook rebuilds the site and
    regenerates `book-models/*`; under load that exceeds 540s, so a short bound kills it mid-hook and a
    retry loop pays the same cost per attempt to fail identically. 1800s committed first try.
  - **The LIVE-lock case is far more common, and the fix is a retry loop — `git` refuses rather than
    queues.** `git commit` does not wait for a held `index.lock`; it exits **128** immediately with
    *"Another git process seems to be running"*. With several agents committing in one checkout that
    is the normal case, not an incident, and **exit 128 here means "try again", not "something is
    wrong"** — the message's own suggestion to remove the file manually is advice for the stale case
    and is destructive in this one. The hook makes it worse by running for minutes, so a commit holds
    the lock far longer than the write itself takes. Wait for the lock to clear, then commit, and
    bound the whole thing:

        G=$(git rev-parse --git-dir)   # a submodule's .git is a FILE; resolve it, per above
        for a in 1 2 3 4 5 6; do
          for i in $(seq 1 60); do [ ! -f "$G/index.lock" ] && break; sleep 10; done
          git status --porcelain | grep -q '^D' && { echo "staged deletion - stop"; break; }
          timeout 540 git commit -F msg.txt -- <paths> && break
        done

    Then **verify by content, never by the exit code** — `git show --stat HEAD` plus a clean
    `git status --porcelain -- <paths>`. Run six times on 261105 across CLAUDE.md, the lab style
    guide and two deck imports; the first bare attempt failed at exit 128 while the tree was
    perfectly healthy. Agent briefs should say this outright, or an agent reads 128 as a real failure
    and either gives up with work uncommitted or starts deleting locks.

  - **Two more ways a commit silently lands NOTHING, both measured 261118 and both reading as
    success.**
    - **`timeout 1800` on an AGENT's foreground command is silently clamped to its ~600s cap, and
      the pre-commit hook takes roughly 12 minutes.** So the documented 1800s bound, copied into a
      brief verbatim, gets the commit killed mid-hook with nothing committed and no error that
      names the cause. Brief agents to run the commit BACKGROUNDED and wait for it; the orchestrator
      has no such cap and can bound it in the foreground.
    - **A pathspec commit needs TRACKEDNESS, and existence is not trackedness.** `git commit -- <new
      file>` dies with "did not match any file(s) known to git" and commits NOTHING, so a pre-flight
      that tests `[ -e "$p" ]` and `git check-ignore` passes while the commit cannot work. Worse and
      quieter: a DIRECTORY pathspec over a figures dir commits only the files git already tracks and
      drops every new one without a word. `git add` the new paths first, and pre-flight with
      `git ls-files`, which is the only one of the three that answers the question being asked.
      **And build the pathspec from `git status --porcelain`, NEVER from `git diff --name-only`.**
      This failed a SECOND time on 261119, hours after the rule above was written, because the
      pathspec came from `git diff`, which lists only TRACKED changes — so a newly authored figure
      was silently dropped from the commit while the markdown that referenced it landed. The next
      push would have published a broken image. `git status --porcelain` lists `??` entries;
      `git diff` cannot. Knowing the rule is not the control; sourcing the path list from the
      command that can see new files is.
      **The cheap structural check for a page that references assets:** after committing, resolve
      every `figures/*.svg` the page references and assert each is tracked
      (`git ls-files --error-unmatch`). A reference whose target is untracked is a broken image
      that no markdown lint will see.
    - **And build the pathspec as a zsh ARRAY.** `FILES=$(...)` then `git commit -- $FILES` passes
      all ten paths as ONE argument, because zsh does not word-split an unquoted expansion, and git
      reports one impossible filename. `FILES=(${(f)"$(...)"})` then `"${FILES[@]}"`, and echo
      `${#FILES[@]}` before the commit. This is the same trap as the shell-mechanics bullet above,
      aimed at a pathspec rather than a search.

- **`warning: core.bare and core.worktree do not make sense` means something WROTE to the submodule's
  gitdir config — and the line that shouts is not the damage.** Same family as the lock above: the
  symptom surfaces in the working tree, the cause sits in `G=$(git rev-parse --git-dir)`. The warning
  is followed by `fatal: unable to set up work tree using invalid config` or `fatal: this operation
  must be run in a work tree`, every work-tree operation dies, and `git rev-parse --show-toplevel`
  fails — so anything deriving a repo root from it reports nonsense. The discriminator is a **sibling
  submodule**: the others read `bare = false`, so `true` here is always a leak, never a configuration
  anyone chose.
  - **Read the WHOLE config, not the shouting line.** The same 261106 leak also wrote
    `core.hooksPath` to a temp directory that no longer existed — an accidental `--no-verify` on a
    repo that bans it, announced by nothing. It was found only because `core.bare` broke loudly
    beside it. Check `git log --format='%h %an <%ae>'` over recent commits too: a leaked `[user]`
    section mis-attributes authorship, silently. (Today's came back clean; the window was real.)
  - **Repair:** back the config up, then `core.bare false`, `core.hooksPath hooks` (the value
    `catalog.py install-hooks` sets), and unset any leaked `user.*`. Verify with
    `git rev-parse --show-toplevel` and `git config user.name`.
  - **Cause, and the transferable half: a self-test that can reach the repository it is testing is
    not a self-test.** A harness shelled out to `git` with `cwd=<tempdir>` while `GIT_DIR` was
    inherited from the hook environment — and `GIT_DIR` BEATS `cwd`, so `git init` plus four
    `git config` calls landed in the live repo. The control that leaked was built that morning to
    stop one writer's state reaching another's commit. Every git call that drives a chosen
    repository now goes through `tools/git_env.py`, which strips the binding variables and passes
    `-C`; reach for it rather than `subprocess.run(["git", …], cwd=…)`.

- **A push refused by the PDF gate is usually the BLANK-PAGE RATCHET, and it fires on ordinary
  end-of-division pages. Measured TWICE in one session, 261014.** The pre-push hook runs
  `book/build_book.py --pdf`, and its content-integrity gate is **the only check in the repo that
  renders the PDF** — `tools/land.py` does not, and neither does a hand-rolled
  validate/build/tier1 chain. So a pagination regression is invisible until the push, and the push
  is refused, not warned.
  - **Both trips were a division's LAST page, which is normal typography, not a defect.** A Preface
    rewrite left p23 at 62% blank with *List of Figures and Tables* opening next; a one-paragraph
    addition to §4.4 — Chapter 4's final section — left p182 at 56% blank with the Chapter 5 opener
    next. A chapter does not end at a page bottom, and the next division must start fresh. **Read
    the page before deciding**: `pdftotext -f N -l N book/mage-book.pdf -` and compare its character
    count against its neighbour's (1,393 vs 2,713 for the p182 pair). A short *final* page of a
    section is accepted; a short page in the MIDDLE of running prose is a real finding.
  - **`--write-baseline` REPLACES the whole fingerprint set; it does not append.** Running
    `python3 book/check_blank_pages.py book/mage-book.pdf --write-baseline` records every
    currently-detected blank page, so a stale entry silently disappears — the first 261014 re-baseline
    dropped a "Figure 2.1-1" fingerprint that no longer qualified and the accepted count stayed at 1.
    Check `count` and the fingerprints afterwards; do not assume the number only grows.
  - Fingerprints key on the **NEXT page's opening text**, so they are stable against page-number
    drift and cannot silently absorb an unrelated future blank. Reverse any entry by re-running
    `--write-baseline` once the prose fills the page again.
  - **The control has an asymmetry worth knowing:** chapter OPENER pages are sparse by design and are
    not flagged, while chapter CLOSER pages are. Expect this gate to re-fire on any edit that shifts
    a division boundary, and budget a re-baseline into such an edit rather than treating it as a red.
- **A failed Pages run: read the STEP NAME from the API, then reproduce locally — the logs are 403.**
  `catalog.py deploy github` and a plain `git push` both hand off to GitHub Actions, and when that
  fails the instinct is to read the log. You cannot: `/actions/jobs/<id>/logs` and
  `/actions/runs/<id>/logs` both return **403 without a token**, so the error TEXT is unavailable.
  What IS public is enough to work with —
  `curl -s .../actions/runs?per_page=3` gives `head_sha` / `status` / `conclusion`, and
  `curl -s .../actions/runs/<id>/jobs` gives every step with its conclusion, so the FAILING STEP'S
  NAME is one call away. Take that name, find the step's `run:` block in
  `.github/workflows/pages.yml`, and execute exactly that command locally. Three failures on 261003
  were diagnosed this way and each had a different cause: a Python install ordered after the suite
  that shells out to it; a gate asserting zero where the local suite accepted a known violation; and
  a tier that passes locally and fails on the runner. **The third is the one to expect** — when a
  step passes here and fails there, suspect what the runner does NOT have (fonts are the first
  candidate: the workflow installs none, and any assertion pinned to a layout that depends on text
  metrics is pinned to the developer's font stack). Watch the run to CONCLUSION rather than reporting
  the push: a clean push proves the pre-push hook ran, nothing more.

- **Drafting parallelizes; infrastructure serializes.** Split a big job into (a) SEQUENTIAL INFRASTRUCTURE —
  `catalog.py` / `book/build_book.py` / `book/book_typst.py` renderers, packers, migrations (shared
  files, one writer) — and (b) PARALLEL CONTENT DRAFTING — prose, blurbs, notes — that writes to DRAFT files
  under `book/_design/drafts/` (NOT `main`, not committed, not built). Draft files are independent, so MANY
  drafting agents run concurrently, with each other and with the `main` drain; an infrastructure wave
  assembles the drafts later. This is how to author a large appendix/section without serializing on the
  single-writer tree.
- **Per-effort draft subdirs + verify-before-fold.** `book/_design/drafts/` accumulates ALREADY-FOLDED,
  stale drafts across many rounds — a flat dir invites a later wave to re-read a superseded draft or
  clobber a fresher one. So each drafting wave writes to its OWN subdir, `drafts/<effort>-<date>/` (e.g.
  `drafts/part5-r3-260810/`), never the flat root. And before folding a draft into `main`, DIFF it against
  the current `main` chapter: if `main` diverged since the draft was cut (a fold-time fix, a sibling wave's
  edit), PATCH-fold the draft's intended change onto `main` rather than REPLACE-folding the whole file —
  a replace-fold silently reverts every fix `main` gained after the draft forked.
- **Gate discipline:** verify each `main` commit on the full suite BEFORE stacking the next writer; NEVER
  `git add -A` (it sweeps `book/_design/`); briefs read this file (the submodule ROOT `CLAUDE.md` — there is
  no `book/CLAUDE.md`).
- **Run the TYPE-CHECK and the tests after every land, not just the tests.** A clean merge can produce a
  tree where every test passes and the code does not build, because disjoint branches can be
  *semantically* incompatible. Seen 261002: one wave stubbed an `AccessibleScene` literal, a concurrent
  wave added eight required fields to that type, no line was touched by both, git merged happily, and
  `tsc` went red while `npm test` stayed green at 325 the whole time — `node:test` does not typecheck. The
  fix was not to pad the stub but to use the real renderer the stub stood in for; a stub in a module
  named `realPorts` was the actual defect, and it silently voided the accessible-view requirement at the
  one seam that produces it.
- **A gate exists and the path meant to run it does not reach it — so check the WIRING, not the gate.**
  Three instances on 261002–261003, every one silent. `npm run all` reached neither the browser nor the
  a11y tier, so a wave that broke four a11y assertions ran the default gate, saw green, reported "tsc and
  build clean" (true of the node tier, and of nothing else), and landed a duplicate-landmark defect on
  `main`. The publishing workflow never ran the smoke tier it gained the same day, the only gate that
  loads `learn.html` as a page rather than as a module. And that workflow ran the node suite before
  installing the Python the suite shells out to, which failed a published build. The class points two
  ways: a gate the runner never INVOKES, and a gate it invokes before the gate can RUN. Patch one costume
  and the other stays free, which is how three of these landed in two days. The rule: when you add a
  gate, wire it into every runner that should reach it, and DECLARE the runners that deliberately do not.
  A measured reason to exclude a tier is fine; an undeclared exclusion is not, because from a script list
  alone an excluded gate and a forgotten one look the same. Both halves are now held —
  `workbench/test/gate-reachability.test.ts` walks the default gate and the workflow against a gate set
  derived from `package.json`, and `tests/ci.py` holds an install ahead of the suite that needs it.
  Checking a runner you have not watched fail is worth little: sabotage it, see the red, restore.
- **BOUND every test-tier run with `timeout`. The browser tier can hang at zero CPU, and an agent's
  own cleanup can hang behind it.** Measured 261006: an agent ran `npm run test:browser` unbounded;
  it sat **19 minutes 46 seconds at 0.11 s of CPU** — alive, consuming nothing, producing nothing.
  The agent noticed and issued `kill … ; sleep 2; pkill -f "test/browser"`, and THAT wedged too, for
  another twenty minutes. The agent could not rescue itself, and from outside it looked busy.
  - **Why it is hard to see:** the task transcript stops growing during a tool call, so a hung
    command and a long-but-working one look identical from the outside. The discriminator is CPU,
    not existence: `ps -o pid,etime,time,pcpu` — a process with large ELAPSED and near-zero TIME is
    stuck, and one at 20-35% is working. Checking only `pgrep`/process-count tells you nothing, and
    counting `grep` matches will count YOUR OWN probe shell and report a dead agent as healthy.
  - **But apply that discriminator to the process TREE, not the process — a parent that forks per
    unit of work is near-zero TIME BY DESIGN.** The rule above, read literally, says a healthy
    orchestrating parent is stuck. It misled the orchestrator THREE times on 261013, each time
    toward declaring a working gate wedged: `git push` and its `pre-push` hook both at 0.0% while
    `build_visual_aids.py` ran underneath at 46.9%; a `catalog_tests.py --tier1` parent at 0.26s of
    CPU over 3:26 with a live child at 24.7%; and two tier1 parents reported at 0.0% when a fuller
    listing showed one of them at 60.3%. `catalog_tests.py`, `catalog.py`, the pre-push hook and
    `land.py` all spawn a fresh subprocess per check, so the parent's own CPU measures nothing but
    its waiting.
    So: resolve the children before judging — `ps -eo pid,ppid,etime,time,pcpu` and look for a
    descendant doing work, or scan for ANY python/node above ~8% before concluding a tree is idle.
    A single `ps` line is also an instantaneous sample: a parent can read 0.0% between work units
    and 60% a second later. Wedged means **no process in the tree** is accumulating CPU.
  - **The fix is the flag, not more vigilance.** A bounded run fails loudly and the agent carries
    on; an unbounded one silently costs the wall-clock of everything waiting on it. **This is an
    ORCHESTRATOR defect before it is an agent one** — the 261006 incident happened because all three
    briefs in flight spelled the gate block unbounded, and the agent ran exactly what it was told.
    Copy this block into briefs verbatim rather than retyping it:

        cd workbench && timeout 300 npm run build && timeout 300 npx tsc --noEmit \
          && timeout 900 npm test && timeout 900 npm run test:browser \
          && timeout 900 npm run test:a11y
        cd .. && timeout 600 python3 catalog.py validate && timeout 600 python3 catalog.py build

    Build and type-check are minutes at worst; the three tiers are the ones that hang. And do NOT
    pipe a tier through `tail` without a timeout in front of it — the output you wanted to trim is
    also the only evidence of where it stopped.
  - **Before killing a leaked browser, check it is actually leaked.** Clearing that hang surfaced 27
    headless Chrome processes that looked like orphans and were owned by a LIVE `test:a11y` run at
    25-35% CPU — killing them would have destroyed the run the unblock had just freed. `ps -o ppid`
    and look for a live `node --test` owner first.
- **A worktree's `node_modules` may be a SYMLINK to the main checkout's — never `npm install` in one.**
  Parallel agents share that one directory, so an install mutates every live agent at once: silently, and
  blamed on whichever one fails next. A brief that needs a package to *measure* something must say to
  install it in an isolated `/tmp` directory with its own `package.json`. Check `pwd` before invoking a
  package manager.
  - **`git worktree add` does not create that symlink — the orchestrator does, as a second step.** A
    fresh worktree has NO `workbench/node_modules`, so the agent's first `npx tsc` or `npm test` fails
    on a missing package and its likely next move is the `npm install` banned above. Create the link
    when you create the worktree, not when the agent reports a failure.
  - **It is THREE symlinks, not one** — corrected 261003 after a wave reported the gap and created the
    two the procedure had missed. The browser and a11y tiers resolve across the whole tree: the root
    `node_modules` holds axe-core, `book/node_modules` holds Puppeteer, and `workbench/node_modules`
    holds the workbench's own dev deps. A worktree with only the third gets a green `tsc` and a green
    node suite, and the browser tiers cannot start — which reads as infrastructure trouble rather than
    as a missing link. Create all three:
    `for d in node_modules book/node_modules workbench/node_modules; do ln -s <main>/$d <worktree>/$d; done`
    then confirm one binary resolves through each (`.bin/tsc`, and that Puppeteer's entry file exists).
    Verify they are SYMLINKS afterwards: a real directory there means someone ran the banned install,
    and the lockfiles are the place to check for damage.
  - **Seed every class of UNTRACKED LOCAL STATE, in the same step as the symlinks — enumerate the
    classes, do not collect incidents.** `git worktree add` reproduces only what git tracks, and this
    repo keeps three kinds of untracked state the gates nonetheless require. The first version of this
    bullet named one gitignored asset; it then grew a second, which is the signal that the right unit is
    the CLASS. Derive the list from `.gitignore` rather than from memory — `grep -n '^/book' .gitignore`
    — and resolve each by its own cheapest route:
    - **A shared install → SYMLINK it** (the three `node_modules`, above).
    - **An emitted tree or asset → RUN ITS EMITTER in the worktree.** `/book/web/` (`.gitignore:60`) is
      a 31 MB generated MkDocs projection and the published web edition since the C3 swap;
      `python3 book/book_mkdocs.py` re-emits all 126 pages in **3.2 s**, measured. Never copy it — a
      copy is 31 MB of someone else's render, and it goes stale the moment either tree's prose moves.
      It is not one gate's input but the PAGE SURFACE a whole family of checks reads — `tests/book.py`,
      `tests/citations.py`, `tests/common.py` and `tests/html.py` all enumerate `book/web/docs/*.md` —
      so a fresh worktree starts red and the reds do not obviously share a cause.
    - **A binary with no cheap emitter → COPY it.** The two cover thumbs (`.gitignore:79-80` —
      `book/assets/cover-thumb.png`, `book/assets/handbook-cover-thumb.png`) have one in principle
      (`tools/cover_assets.py regen`) but it needs LuaLaTeX, Poppler and Pillow, so copying is cheaper:
      `for a in cover-thumb.png handbook-cover-thumb.png; do cp <main>/book/assets/$a <worktree>/book/assets/$a; done`
    **The red names the wrong culprit, which is the expensive part — and it has now misled twice.**
    Measured 261013: a chapter-7 prose review came back `80 passed, 1 failed` with
    `index.html -> book/assets/handbook-cover-thumb.png (missing target)`. Three sibling worktrees had
    been seeded and this one had not, so the editor's diff was reported upward as carrying a regression
    it had nothing to do with — and the gate that caught it was the content gate added that morning,
    which made the false attribution more credible, not less. Measured 261014: a models-sync worktree
    opened on two reds naming the missing emitted tree, and the agent had to diagnose the ritual rather
    than do its work. **A failing check that names an ASSET or a PATH, not a claim, is the tell:** check
    the worktree for the file before reading the diff.
- **The `pre-commit` hook stages MAIN-CHECKOUT files into a worktree agent's commit.** `core.hooksPath`
  points at the main checkout, so the hook runs with that `cwd` and its `git add` of regenerated `*.html`
  + `book-models/*` inherits `GIT_INDEX_FILE` — the files ride into the agent's commit snapshot even
  though it used a pathspec and edited none of them. Two agents reported this independently on 261002.
  Harmless when those blobs already match `main` (verify with `git rev-parse <branch>:<path>` against
  `main:<path>` — identical blobs are a no-op in the 3-way merge), and a silent cross-writer edit when
  they do not. Verify before landing; do not assume.
- **Generated output drifts when a commit route skips the hook — `git merge` is such a route.** The hook
  rebuilds the site and force-stages the regenerated `.html`, which keeps the committed HTML in sync for
  ordinary commits and does nothing on a `merge --no-ff`. After several merge-landings in a row the
  committed `index.html` was missing a card `catalog.py` had been generating for hours; nothing reached
  the published site, because CI re-renders from source on push, but the committed tree was stale and the
  drift surfaced only when a later hook run left a modification that blocked the next merge. Prefer a
  gate that compares committed output to a fresh render over one that depends on every future commit
  route cooperating.

## Writing style

An entry is read by a busy engineer and a coding agent. Write for both: plain, direct, no padding. Aim
for Hemingway — short sentences, strong verbs, few qualifiers.

- **Active voice; name the actor.** "The reclaim trusts the record," not "the record's correctness is
  what the reclaim trusts." Prefer "X does Y" to "Y is what X does."
- **Avoid the "the X *is* a Y" copula, except very rarely.** An equative sentence stalls — reach for the
  verb that says what X *does*. "The pre-commit hook gates every commit," not "the pre-commit hook *is* a
  gate." Keep the copula only when the identity claim itself is the point and no verb captures it.
- **Short, declarative sentences — one idea each.** Break a clause-stacked sentence into two.
- **Break up blocks; prefer bullets.** A wall of text goes unread. Keep paragraphs to 2–4 sentences —
  lead a section with the frame, then break the detail out. An enumeration of three or more items is a
  list, not a comma-run; give each bullet a **bold lead-in** naming what it is.
- **Say it once.** State the point and move on. No "One line:", no "the heart of it", no closing
  sentence that restates the paragraph. And don't let two sections restate each other — the Motivation,
  the "Why it's not just", and the closing each make a *distinct* point.
- **Concrete words, not reflex labels.** Reach for the precise term — *central*, *authoritative*, *the
  weak point*, *essential*. Use "load-bearing" very sparingly, if at all.
- **Cut qualifiers.** Drop *very, quite, essentially, arguably, reliably*, and "the whole point". Keep
  *precisely because* / *exactly when* only where they sharpen a causal claim — cut them as bare
  intensifiers. Bold one or two phrases per section, not by habit.
- **Describe, don't sell.** Give the mechanism and the failure it kills. Don't crown it (*the best*, *the
  highest-leverage*), don't tell the reader every project should adopt it, and don't comment on the
  entry's own novelty or thinness — those are the reader's calls. In book prose the same rule holds —
  present clinically, confidence paired with an explicit caveat, never absolutism — but the sanctioned
  first-person field-note asides that carry the book's warmth stay intact (see
  [`writing/voice.md`](plugin/mage/skills/self-communicate/writing/voice.md) §"Engineering textbook, not conference keynote").
- **Organize exposition by the engineering system, not the project timeline.** A lived incident may
  *motivate* a section, but its spine is the architecture the mechanism belongs to, and the reader should
  be able to follow the mechanism without the chronology (as-built status notes excepted — mark them as
  divergence). See [`writing/voice.md`](plugin/mage/skills/self-communicate/writing/voice.md) §"Engineering textbook, not conference keynote".
- **Avoid excessive LLM tells — vary, don't ban.** The em-dash-as-universal-joint, the mechanical
  tricolon (rule of three), the reflexive "not X, but Y", and a uniform antithesis cadence are the giveaways
  of machine prose. The fix is not prohibition — these are classical rhetorical figures that land when used
  deliberately. The tell is *sameness and density*: the same figure on a fixed beat. So cap em-dash density
  (prefer a period, comma, or colon; reach for the dash only for a genuine aside), and don't let any one
  figure recur on every beat. Draw variety from the toolkit in
  [`writing/rhetoric.md`](plugin/mage/skills/self-communicate/writing/rhetoric.md),
  and match the house voice in
  [`writing/voice.md`](plugin/mage/skills/self-communicate/writing/voice.md). To audit existing
  prose against all of these rules and emit concrete fixes, follow
  [`writing/audit.md`](plugin/mage/skills/self-communicate/writing/audit.md). These style files are
  the resources of the `self-communicate` skill.
- **Instance entries lead with the portable pattern.** When an entry instantiates a general pattern,
  open its Intent with the transferable claim, then name the project instance in parentheses —
  *"…route all mutation of a format through one typed model with a ban-lint on the raw library (our
  instance: `PdfModel`)."* A reader who doesn't share the domain still gets the idea.

## The content model

- **Entries** live at `<role>/<family>/<mechanism>.md` — roles are `agent/`, `models-bridge/`, `product/`.
  Every entry follows the template documented in [`README.md`](README.md): a title, an `**Intent** —`
  line, a 6-row metadata card (`Summary · Target · Form · Move · Model · Enforcement`) plus an optional
  7th `Derivation` row on `is-a-model` entries, then the sections (`Motivation` … `Related mechanisms`).
- **[`INDEX.md`](INDEX.md)** is the census — one row per entry, grouped by family. The `Form`, `Move`,
  `Model`, and `Enf.` columns MUST match the entry's metadata card (the validator enforces this).
- Cross-cuts: 9 **forms**, **soft/hard** enforcement, and two book-principle axes — **Move**
  (`constraint`/`sensor`/`package`, the Alignment-Principle axis) and **Model**
  (`is-a-model`/`governs-a-model`/`—`, the Modeling-Principle axis), each independent of soft/hard
  (`README.md`). Plus **relationship** tags on the Related-mechanisms bullets — a tight, **closed**
  canonical set (`REL_TAGS` in `catalog.py`, UML-informed: `Counterpart`, `Generalization`, `Enabler`,
  `Consumer`, `Layer`, `Bridge`, `Sibling`, `See also`). The validator **enforces membership**: every
  Related bullet's lead tag (minus any trailing `(qualifier)`) must be in that set.
- **One entry, or two, for a construction + its enforcement?** By enforcement scope. A **dedicated**
  (one-to-one) enforcement — a ban-lint guarding *this one* seam — is **bundled into the construction
  entry** (the typed model + its ban-lint is one mechanism). A **cross-cutting** (one-to-many) enforcement
  that governs *many* constructions earns **its own entry** (`drift-parity-gates` governs every model;
  `f10-wiring-lint` governs every mutator verb). Don't split a dedicated pair; don't bundle a cross-cutting
  one.

**When you add or edit a mechanism:** update both the entry and its `INDEX.md` row in the same change,
then `python3 catalog.py validate` (must be 0 issues). The schema, INDEX-consistency, link-integrity,
and hover-summary checks all live there.

## Where a new check runs — the placement rule

The publishing workflow ([`.github/workflows/pages.yml`](.github/workflows/pages.yml)) is a parallel
fan-out — producer jobs emit the published pieces, gate jobs hold quality lines, and `deploy` waits
only on `assemble`'s artifact-integrity asserts. The pre-push hook is the scoped accelerator on the
author's machine. A new check goes to exactly one station; place it by this rule rather than asking:

- **Pre-push, only when ALL THREE hold:** (a) **cheap under load** — seconds of single-threaded work
  measured on a LOADED host, not an idle one. This machine routinely runs an agent fleet (load
  average 47 was measured mid-wave), and this repo has no compute mediator, so nothing throttles N
  agents against a push gate competing for the same cores; a check that is "fast in isolation" is
  not fast here. (b) **deterministic on this machine** — no browser, no network, no verdict that
  depends on the environment (fonts are the canonical offender: the runner installs none, and
  `WB_F6_SIMULATE_CI_FONTS=1` exists precisely because an a11y verdict differs under CI's font
  stack — only the runner's answer is authoritative, so the check must live where the runner is).
  (c) **fails on the author's own edit** — scoped to the pushed change's own inputs, so a red names
  the pusher's work, not a sibling's landing.
  The reason the bar is all three: pre-push is already deliberately weaker than CI (`--tier1` vs
  `--full`, scope-guarded renders), and a slow pre-push gate does not become a careful ritual — it
  becomes `--no-verify` (observed 261006: a 14-minute pre-push under fleet load, bypassed by the
  human). A bypassed gate is worse than a CI-latency gate, so when in doubt the check goes UP.
- **CI, as a fan-out gate job** for everything else — slow, contended, browser-driven, or
  environment-sensitive. Add the check to the job that already owns its inputs (the workbench
  bundle → `browser-tiers`; the built site HTML → `site-gates`), or a new job fanning out from the
  producer it consumes. A red gate job turns the RUN red — visible on the commit, the alerting
  surface — but does not block `deploy`.
- **CI, blocking deploy (`assemble`)** only for artifact INTEGRITY: "the thing we are about to
  publish is present and well-formed" — a missing bundle, PDF, or thumb; a leaked internal
  playbook. Behavior/quality verdicts never gate the unrelated rest of the site: on 261006 a red
  FR-A11Y tier held `llms.txt`/`robots.txt` unpublished though nothing about them was broken, and
  that class of coupling is what the fan-out removed.

Moving a check between stations is allowed; deleting one is not. CI runs the authoritative,
unconditional superset; pre-push may only ever hold a scoped subset of what CI holds. And wire the
check into every runner that should reach it, or declare the exclusion — the reachability test
(`workbench/test/gate-reachability.test.ts`) and `tests/ci.py` police the wiring.

**The one named exception — a LOCAL-ONLY build artifact, and its gates go with it.** The superset
rule above governs checks on things we SHIP. An artifact built purely for the author's review, never
published and never served, is the one case where a gate may live in pre-push and nowhere else: a
regression in it cannot reach a reader, so CI minutes spent rendering it buy a backstop on nothing.
Declaring an artifact local-only therefore WITHDRAWS its gates from the unconditional run, and a
`--no-verify` push can ship a regression in it unseen. Take that trade only for an unpublished
artifact, and only in writing.

- **Declare the scope as DATA, in one place; derive every surface from it.** Each book declares its
  own artifacts — `book/book-manifest.json`'s `build_artifacts`, `handbook/book.yaml`'s — under ONE
  shared vocabulary that `tools/latex_reuse.py` owns (`published` / `local-only`, a closed set it
  validates). Two manifests are fine; two vocabularies would defeat declaring scope at all.
  The build reads it and skips a local-only artifact on a publication run, so the pre-push hook and
  the publishing workflow run the identical command and cannot disagree. No flag restates the
  decision at a call site, because three surfaces each encoding an artifact-scope rule is how the
  rule stops being one rule.
- **Narrow the published-artifact globs too.** The build skip is the efficiency half; the upload
  globs are the publication half. A bare `book/*.pdf` in the site-artifact upload published 21
  per-section review PDFs for months — files nothing linked to — because the glob was wider than
  anyone's intent. Name the published paths one by one and let a test hold them to the declaration.
- **Withdraw the inbound LINKS with the artifact, and check whether there are any.** A published
  link to an unpublished file 404s, which is worse than either choice, and nothing here catches it —
  the chapter links were raw HTML so MkDocs' strict mode would not chase them, and the site link
  checker skips the whole CI-built `book/se-handbook/` subtree. The book's 21 section PDFs were
  orphans so this half did not arise; the handbook's 15 chapter PDFs carried **30** inbound links (a
  per-chapter download row and a Contents "(PDF)"), and those emitters went with the declaration.
- **Write down what stopped being verified, at the declaration.** The book's
  `_build_artifacts_gate_consequence` key and the handbook's artifact-scope comment block name the
  withdrawn gates and why the trade is acceptable. An exception that contradicts this rule without
  amending it is how the rule stops being trusted.

Two live instances (261106). **The MAGE book's 21 per-section PDFs:** what left CI is the per-section
LaTeX diagnostics and the per-section PDF structure checks over the split assembly; what stayed is the
whole-book render, which shares every chapter source and shared LaTeX input, plus the reuse-key and
stamp-guard unit tier. **The handbook's 15 per-chapter PDFs:** same shape, plus the link withdrawal
above, and the per-chapter structure check arrived in the same change that withdrew it — so CI never
held it. The author wants both sets locally and regularly refreshed; change-aware reuse makes an
unchanged unit a fraction of a second (measured: the handbook's fifteen chapter compiles went 213.4s
serial → 57.2s pooled at 4 workers → **0.6s** fully reused), so his pre-push pays almost nothing for
either. One trap that cost two runs to find: a reuse key must hash a figure's SOURCE, not the
intermediate the build regenerates from it — `rsvg-convert` is not byte-reproducible, so hashing its
output churned the key every run and reuse hit only the chapters with no figure.

## Build & deploy

The site is generated from Markdown. MAGE and Handbook manuscript Markdown is itself generated
from authoritative `.tex` sources; run the native-source sync commands after editing those sources.
Catalogue and course Markdown remains authored. **Never hand-edit the `.html`** (it carries a
`GENERATED by catalog.py build` banner and is overwritten on every build).

| Command | What it does |
|---|---|
| `python3 catalog.py validate` | schema + INDEX + link + summary checks; exit 1 on any violation |
| `python3 catalog.py build` | render every `.md` → sibling `.html` + regenerate `index.html` (census) + `catalogue-views.html`; BLOCKING reachability gate — fails (exit 1) if any built page is an orphan (rendered but nothing links to it) |
| `python3 catalog.py deploy local` | validate → build → serve at `http://127.0.0.1:8137/` (`--port` to change; **not** 8080) |
| `python3 catalog.py deploy local --pdf` | same, but first render `book/mage-book.pdf` (native LaTeX path) so the local preview's **Download PDF** link serves the current book |
| `python3 catalog.py deploy github` | validate → build → commit changes → `git push origin main` (GitHub Actions then deploys Pages **and renders + publishes the PDF**) |
| `python3 catalog.py install-hooks` | one-time: `core.hooksPath=hooks` so `pre-commit` auto-runs validate+build+stage |

### The PDF print edition

The book ships a **PDF** at `/book/mage-book.pdf` (the landing's "Download PDF" button). It is **gitignored
on purpose** — a multi-MB binary does not belong in git history — so it is *created, never committed*:

The PDF is rendered by the **native LaTeX path**: `book/build_book.py --pdf` reads the
native manuscripts through their checked compatibility views and existing resolved book model,
then compiles print TeX with LuaLaTeX. Both books share `latex/house.sty`. Author `.tex`, run
`python3 tools/mage_latex.py sync` and `python3 handbook/scripts/latex_source.py sync`, then
build the usual web, PDF and ePub editions. Hooks reject stale compatibility views.
The compiler rejects errors and final warnings, including overfull boxes, missing glyphs and
undefined references. Only underfull horizontal/vertical boxes are allowed. See
`latex/README.md` for toolchain, authoring and accessibility details.

- **Published (authoritative):** the Pages workflow ([`.github/workflows/pages.yml`](.github/workflows/pages.yml))
  runs `python3 book/build_book.py --pdf` on **every push**, runs the content-integrity gate (whole-book
  text extraction + page floor/ceiling + density + no-raw-mermaid + tag-tree present), and hard-asserts the
  file into the site artifact. So `deploy github` always ships a PDF freshly rendered from source — no flag needed.
- **Local preview:** the default web build does **not** render the PDF, so any `book/mage-book.pdf` on disk
  goes stale between renders. Regenerate it on demand (LuaLaTeX runs until references and contents converge)
  with `catalog.py deploy local --pdf`, or directly via `python3 book/build_book.py --pdf`.

**Two deploy modes, one command:**
- **`deploy local`** — preview in a browser. Blocks while serving; Ctrl-C to stop. Add `--pdf` to also
  render the PDF print edition first (see "The PDF print edition" above).
- **`deploy github`** — publish. Commits any pending changes and pushes; the
  [`.github/workflows/pages.yml`](.github/workflows/pages.yml) workflow rebuilds and deploys to Pages.
  (Requires Settings → Pages → Source = "GitHub Actions".)

Both modes **always validate + build first**, so a broken schema can never be served or published.

### Gate failures that look alarming but are not

Three recurring symptoms that cost a session's time to re-derive each time:

- **`pre-push` fails the `print toolchain` phase, and the log says
  `Host print toolchain differs: {"latex_kernel": "2024-11-01", ...}`.** That line is **normal
  and not the failure** — it is TeX Live 2025's host kernel, and the gate *always* falls back to
  the frozen Docker image, which reports `2025-11-01` / tagpdf `0.99y` from inside the container.
  Do not chase the version mismatch. Read further for the real error: usually the containerized
  LuaLaTeX run. One known cause is a concurrent writer — the gate bind-mounts the whole repo into
  the container, so an agent editing `book/latex/sources/**` mid-compile can break the build.
  Re-run `python3 tools/check_print_toolchain.py` standalone; if it passes, retry the push once
  the tree is quiet.

- **A green `catalog.py validate` does NOT predict a successful commit — the hook runs MORE checks
  than validate does.** Measured 261119: validate went `0 issue(s)`, the commit was launched on the
  strength of it, and `pre-commit` refused with `book-float-ref BLOCKED` — a numbered float whose
  introducing `[ref:]` came after it, in a sibling's in-flight chapter. Waiting on validate alone
  therefore reports a window that is not open. When another writer is sweeping, expect successive
  attempts to trip DIFFERENT whole-tree checks as their edits move through; retry patiently rather
  than diagnosing each one as a new problem, and never "fix" the sibling's half-finished file to
  clear your own path.
- **Every commit in the checkout fails with a `catalog.py validate` error in a file you did not
  touch.** `hooks/pre-commit` runs `validate` over the **whole working tree**, not over staged
  paths, so one agent's half-finished caption blocks *every* writer in the checkout. This is
  shared fate by design; find the owner of the offending file rather than reverting it.

- **Commits fail with `ModuleNotFoundError: No module named 'pypdf'` from
  `tools/test_mage_tikz_links.py`.** The hooks run under `#!/usr/bin/env python3` → homebrew
  python, which carries pptx/lxml/PIL/yaml but not always pypdf. Fix it there, not in a scratch
  venv that gets reaped: `python3 -m pip install --break-system-packages 'pypdf>=6,<7'`
  (the interpreter is EXTERNALLY-MANAGED). `site/.venv` is **not** a substitute — it has pypdf
  but lacks pptx and lxml. The underlying gap is that this repo declares no Python dependencies
  anywhere; there is no `requirements.txt` or `pyproject.toml` outside `site/`.

## Serving model

GitHub Pages serves the committed HTML (deploy path = the Actions workflow, which re-runs
`catalog.py build` in CI — the "executable, can't-drift" build). The tracked `hooks/pre-commit` keeps
the committed HTML in sync locally; CI is the source of truth on push. `.nojekyll` disables Jekyll so
files are served as-is.

## Submodule relationship

This repo is embedded in a parent repo as a submodule. Edits happen **here** (commit + push to this
repo's `origin/main`); the parent then bumps its gitlink pointer separately. This repo has no knowledge
of the parent — treat it as standalone.

## Standalone posture

The catalogue is distilled from a real product (DocAble, live at scholaccess.com) — referencing it and the paper is fine. The
real constraint is that every entry stays **standalone and interpretable**: no absolute paths, and no
dangling internal file or rule-number references an outside reader can't resolve (the abstractions
glossary exists for exactly this — see the interpretability principle above). `scholaccess.com` and the
paper are the deliberate outward links.
