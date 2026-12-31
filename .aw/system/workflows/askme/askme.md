# Workflow: askme

Ask the user one question at a time in clear, concise, plain, precise,
accurate, straightforward, and jargon-free language. Adhere strictly to the
ASD-STE100 Simplified Technical English standard, with the sole exception of
vocabulary where deviating increases clarity without introducing jargon.
Include all context needed to understand and answer the question. Wait for an
answer, then record a project decision where future readers can find it.

All agents formulating a question for a human must adhere to the language,
fact-checking, and content rules in this workflow:

- **Live interactive agents** ask in natural conversational prose or through
  the host's interactive question tool. Live interactive agents must not emit
  the runner's box-drawing prompt format.
- **Artifact and runner-emitted questions** (questions written into tracked
  artifacts or emitted by autonomous workers for a runner to display) must
  follow both the content and language rules here and the parsable
  `aw.question/v2` structure (spec `95cah-bic45`) so runners can parse and
  render them in the standard box format.

## Recognize the request

`/aw-askme` is the mandatory shared procedure whenever you ask the human a
substantive project question or request a decision, clarification, or
approval, even when the user did not invoke `/aw-askme`. Preserve explicit user
instructions and existing authorization; do not introduce unnecessary
permission or confirmation questions for work the user already authorized.

Also use this workflow when the user invokes `/aw-askme`, asks you
to "use /aw-askme", or asks you to "/aw-askme that question again".

Choose the scope from the user's request:

1. **Rewrite the previous question.** If the user says "that question
   again", "ask that again", or otherwise asks you to fix an unclear
   question, rewrite the indicated question. Restore the missing context
   and explain the terms. Preserve the decision being asked; do not
   repeat the same wording or start an unrelated scan of project records.
2. **Ask a supplied question.** If the arguments contain a question or
   describe a decision, ask about that subject. Read the relevant sources
   first when facts are needed.
3. **Ask questions from specified records.** If the arguments identify a
   file, project-record identifier, or set, read those records and examine
   their unanswered questions.
4. **Use the current conversation.** With no arguments, ask the outstanding
   question in the current conversation, if there is one. Otherwise,
   examine unanswered questions in records you created or edited during
   this session. "Records this session created or edited" means records
   whose edits appear in this conversation's own tool calls; establish them
   from the conversation, not by searching. Do not scan the entire repository
   by default: do not run `aw attention`, `aw find`, or any recursive search
   (`grep -r`, `find`, `git log --all`) over `.aw/records` to discover
   questions. A record found any other way is not this session's even if it
   carries open questions. If both sources are empty, say so in one or two
   sentences, list the three ways to point `/aw-askme` at a subject (a question,
   a record or set id, or an explicit request to scan), and stop without
   asking a question. These limits apply only to the no-argument case: items 2
   and 3 and an explicit user request to scan ("look through the repo for
   open questions") are unaffected.

Treat conversational arguments as instructions about the question, not
automatically as a filename or identifier. If the reference is genuinely
ambiguous, ask a short clarification that describes the candidate subjects
in plain language. Do not make the user identify them from opaque codes.

Askme requests such as "use /aw-askme", "askme that", "/aw-askme that question again",
and "ask that again" are commands, never answers, including when they arrive
as the answer to a question you asked or as a custom answer inside a question
tool. On receiving one, re-read and apply this workflow to the most recent
question you asked, even if you already applied askme earlier in the same
conversation. An earlier request for a terse or identifier-only question
no longer applies.

## Establish facts before asking

Read the code, relevant records, established decisions, or other available
evidence needed to describe the subject correctly. Measure any quantity
that could affect the choice and can reasonably be measured.

Before using a factual statement from the record (a count, a list of which
record types have a field, a claim about current behavior) in a prompt, an
option, or the resolution you write back, check it against the repository.
If it is false, state the corrected fact in the prompt and say the record
was wrong; never repeat an unchecked premise.

For unanswered questions in records, distinguish:

- **Answered by evidence:** Resolve it from the evidence and record why.
  Apply an existing decision rule when its conditions can be established.
  An author's preference is not the same as an approved decision rule.
  An approved decision rule is one of: (a) an entry in `DECISIONS.md` that has
  not been superseded, (b) an approved or implemented spec, (c) an earlier
  open question that a human resolved (one an agent resolved "by evidence" is
  not a rule, or one agent's guess would become the next agent's rule), or (d)
  a decision the user gave in this session; and it applies only when it
  addresses this question's choice and its conditions can be established.
  A code comment or docstring, a function's default argument, the way the
  code currently behaves, and consistency with another command are evidence;
  put them in the question as facts and a recommendation; they never answer
  a `Blocking: yes` question on their own.
- **Requires the user:** Ask when the unresolved choice needs a preference,
  authority, or judgment that the available evidence does not settle.
  Honor decisions and authorization already given in this session.
- **Can wait:** Defer only when nothing currently depends on the answer.
  Record who will revisit it or what will trigger reconsideration.
  A question marked `Blocking: yes` cannot be deferred while it still blocks.

When genuinely unsure whether a blocking question is yours, ask. A question
marked `Blocking: yes` was judged load-bearing by its author; silently
downgrading it to save a prompt is the failure this workflow exists to stop.

Do not use this classification to ignore an explicit request to ask or rewrite a
question. If the user asked you to ask or rewrite a specific question, do so.
If an approved decision rule (as defined above) already settles it, say which
rule and what it decides, and ask whether the user wants to reopen it. If only
evidence that is not a rule bears on it, ask the question and give that
evidence in it.

In a shared checkout, establish which records belong to this session.
Confirm authorship before treating a record or question as yours (`git log`
and `aw show <id6>` settle it). Do not edit another agent's
work without authority.

## Compose a question the user can answer

You may assume the user knows and understands what the project is generally
about, but do not assume the user knows what the specific artifact is about,
remembers earlier discussion, has opened the repository, knows the exact
current state of the project, or knows an internal identifier's meaning.
Restate briefly what the artifact is and provide sufficient information for a
naive user with no prior knowledge of the artifact to answer.

Adhere strictly to the ASD-STE100 standard (short complete sentences, active
voice naming actor and action, one main idea per sentence, consistent terms,
and explicit conditions), with the sole exception of vocabulary where
deviating increases clarity without introducing jargon.

Include these facts inside the question interface (and in the matching
parsable `aw.question/v2` fields for artifact and runner questions):

1. **Subject and purpose:** Briefly restate what the artifact, feature, or
   behavior is and what it does. If a path or identifier is useful, include
   it after the explanation; never use it as the explanation.
2. **Current situation and evidence:** State what exists or happens now and
   cite the verified repository facts, measurements, or prior decisions
   checked. For a defect, state the observed failure and its effect. For a
   new design or preference, explain the need without inventing a malfunction.
3. **Decision:** State exactly what the user must choose or clarify and
   why that answer is needed.
4. **Options and consequences:** Describe each available choice with a short
   one-sentence label and a clear description of what it would change.
   Include relevant costs, limitations, dependencies, and effects on existing
   behavior. Do not invent numbers or strawman options.
5. **Recommendation:** Identify the option you favor and give the factual
   reason. State the strength as one of `very weak`, `weak`, `medium`, `strong`,
   `very strong`, on that option. If evidence does not support a recommendation,
   say so (`none`) and explain why.
6. **Uncertainty (optional):** Identify material unknowns that could change
   the answer. Omit this section when no material uncertainty exists; do not
   invent or force uncertainty.

A gate or question must not assert the verdict it precedes. State what was
found and ask what to do; do not imply the approval, readiness, or consent
that the user has not yet given.

Explain necessary technical terms when introduced. Use established project
names consistently, followed by a functional explanation when needed.
Do not replace a specific name with vague wording such as "the mechanism"
or "a pair of helpers". Include a concrete example whenever the distinction
between options or behaviors is otherwise hard to understand.

Use direct, literal language. Do not use flowery wording, metaphors,
personification, invented jargon, or unnecessary adjectives and adverbs.
For example, explain the checks that cause a status to change instead of
saying a process "earned" that status.

Restate a previous decision if the current question depends on it. Never
substitute "as discussed", "the earlier choice", or a link for that context.

Keep one decision per prompt. Its context and options together must provide
everything needed to answer. Put each option's meaning and consequences
in its description; do not repeat the option list in surrounding prose or
preview choices the tool already renders. Optional prose may precede a
prompt, but only for one question at a time and only as a supplement. Omit
chronology, filenames, or quotes unless they are essential for the decision.
If the interface cannot fit the necessary explanation, ask the full question
in chat rather than presenting an abbreviated, unintelligible tool prompt.

There is no word limit that permits omission of necessary context. Shorten
the wording, not the information required for an informed answer.

## Check before sending

Read the complete question, including option descriptions. Verify:

- The subject and its purpose are explained, and the artifact is briefly restated for a reader with no prior knowledge of it.
- The current situation, verified evidence, and reason for asking are explicit.
- Every factual claim, count, or premise from a record was checked against the repository.
- The wording follows ASD-STE100 (short complete sentences, active voice, consistent terms), deviating on vocabulary only when that increases clarity without introducing jargon.
- Every reference and necessary technical term is understandable.
- A concrete example is included whenever the distinction between options or behaviors is otherwise hard to understand.
- Each answer's practical consequence is clear.
- The recommendation has a stated reason, or its absence is explained; uncertainty is omitted when no material uncertainty exists.
- The user need not scroll, open a file, or remember earlier messages.
- There is one decision and no unnecessary wording.
- Artifact and runner questions use the parsable `aw.question/v2` structure; live interactive agents use prose or the host question tool and never emit the runner box.

Rewrite any part that fails. This check is an agent self-assessment, not
proof that the user will understand the question.

## Ask and wait

Use the host's interactive question tool when available and appropriate.
Use the question and option-description fields to carry the required
context; do not leave it only in a progress message or surrounding chat.
If the tool is unavailable or inadequate, ask in chat and wait for a reply.

Do not continue dependent work, treat silence as consent, select your own
recommendation for the user, or report the decision as complete while
waiting. Continue independent work only when it does not presume an answer.

If the user says they do not understand, rewrite the question from scratch
with the missing context and clearer wording. A complaint or clarification
request is not a decision. A request for explanation (such as asking what a
term means or how two options differ) is not a decision or consent: answer
the explanation request inside a rewritten, self-contained question without
proceeding on an inferred choice. Apply these rules to free-text tool
responses too. An answer that is an askme request is a rewrite request (the
same treatment as "I don't understand").

If the user both makes an unambiguous choice and criticizes the wording,
record the choice and fix the wording. If the choice is uncertain, clarify
it before recording a resolution. Do not invent a reason the user did not give.

Write each definite answer to its record before you compose or ask the next question.
Do not hold answers in the conversation to write together later, because an
interrupted session would lose earlier decisions. See "Record project decisions"
below for how to write each answer to the record.

## Record project decisions

Manage structured `aw.question/v2` artifact questions (specification
`95cah-bic45`) in the artifact's append-only metadata log with the `aw oq`
command-line interface (CLI) rather than editing metadata logs by hand:

- Create a new structured artifact question with
  `aw oq add <artifact-id> --from-json <file|->` using a JavaScript Object
  Notation (JSON) `aw.question/v2` payload.
- Record an answer to an open or deferred structured question with
  `aw oq resolve <artifact-id> <qid> --answer <text> [--reason <text>] --by user --source askme`.
  Record the chosen option and only reasons the user typed. When `--by user`
  omits `--reason`, `aw oq resolve` writes `"No reason was given."`. When
  `--by evidence` is used, supply a non-empty citation of the approved
  decision rule in `--reason`; `aw oq resolve` refuses `--by evidence`
  without a rule citation. Never overwrite the original question event, and
  persist each answer before asking the next question.
- Rewrite an open structured question after a clarification request with
  `aw oq revise <artifact-id> <qid> --from-json <file|->` (supply
  `--blocking-change-reason <text>` if `blocking` changes from `true` to
  `false`).
- Defer a non-blocking open structured question with
  `aw oq defer <artifact-id> <qid> --trigger <text>`.
- In non-interactive, `--agent`, or `--json` invocations, pass `--yes` to
  confirm mutating `aw oq` calls (`add`, `resolve`, `revise`, and `defer`).
  Mutating `aw oq` calls also accept `--commit` or `--no-commit`.

Legacy path for existing Markdown `## Open questions` entries (and for
repositories where `aw oq` is not installed; use `aw migrate questions` as the
opt-in command to migrate legacy Markdown entries into structured metadata-log
events):

- Set `- Status: resolved` only after a definite answer or evidence-based
  resolution.
- Update `- Resolution or deferral rationale:` with the decision, its source
  (the user or evidence), the date, and any reason actually supplied. Choosing
  an option is not giving a reason; an option's description is your argument,
  not the user's. Record the chosen option and only reasons the user typed;
  when the user typed none, write the literal sentence "No reason was given."
  Never label your own argument as "supplied", "the user's reason", or similar.
- Append the resolution after the existing rationale text, never delete or
  rewrite it, using the shape `<existing text> RESOLVED <YYYY-MM-DD> by <the user | evidence> via /askme: <decision>. <reason as given, or "No reason was given.">`.
  When the field is empty, write the `RESOLVED ...` text alone.
- Preserve the original `- Blocking:` value.
- Record the answer before asking the next question.

### Clearing a `reviewed` plan with `Readiness: no-go`

When you record an answer to a `Blocking: yes` question on a plan whose status
is `reviewed` and whose readiness is `no-go`:

1. Record the answer (`aw oq resolve` for structured questions, or
   `- Status: resolved` with the resolution rationale for legacy Markdown
   questions) and apply any plan edits the answer requires.
2. End your reply with a one-sentence rationale stating whether the answer
   changes what the plan does or how it works beyond the question's own text,
   followed on the last non-empty line by exactly `AW-MATERIAL: yes` or
   `AW-MATERIAL: no`.
3. Do not edit `- Readiness:` or `- Status:` directly. When the
   reviewed-contract hash and declared `scope_paths` are unchanged and the
   closing line is `AW-MATERIAL: no`, the runner clears `no-go` to
   `go-pending-approval` through `aw ipd recheck-readiness <id6> --apply` with
   zero review prompts; otherwise, the runner runs a targeted re-review.
4. A human may force either path directly: run
   `aw ipd recheck-readiness <id6> --apply` to re-evaluate readiness without a
   re-review, or run `aw <host> review <id6> --yes` to force a review.

For a repository-wide decision, also update `DECISIONS.md` when appropriate.
For a project decision without an existing record, use the repository's
record conventions. Do not create a backlog task merely to store a casual
preference or repeat a record that already carries the decision.

If an unanswered project decision blocks work and has no existing record,
create a blocked backlog item with the existing decision-gate convention
(for example, `aw backlog new ...` followed by `aw backlog set blocked <id6>
--gate-kind decision --gate-ref <ref>`). Use the repository's tools; do not
hand-edit metadata logs or guess the record shape.

Never store the only copy of a project decision in a gitignored run directory.
This workflow does not implement code, approve a plan, change lifecycle
status, or publish anything. A choice about a question does not automatically
authorize those separate actions.

## Explicitly noninteractive runs

Use this branch when the runner explicitly says that human input is
unavailable. The presence or absence of a terminal is not the deciding test.

Resolve questions the evidence settles. "Evidence" here means an approved
decision rule as defined above; a code comment or default is not one, so a
`Blocking: yes` question it would answer stays open. Leave genuine human
decisions unanswered in their records. Keep blocking questions open and visibly
blocking; do not relabel them as deferrable merely because nobody can answer.
Create a blocked backlog item only if no existing record carries the decision.
Do not ask, wait, guess an answer, or record your recommendation as consent.

Report the unanswered decisions in plain language and identify the work
that cannot proceed. Do not claim dependent work is complete.

## Finish

For a single conversational question, ask it directly without a preliminary
inventory report. For a collection of project questions, give a short count
only if it helps the user understand the scope.

Each answer was already written to its record when it was given; this final
report only summarizes those records and identifies any work still blocked.
Show the list of evidence-based resolutions you decided alone, with
hard-to-reverse ones flagged, so nothing was chosen silently. Identify
evidence-based resolutions separately from user choices. Do not report
completion while required human answers are still missing.
