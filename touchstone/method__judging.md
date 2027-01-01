# How to judge

Two passes: first find every candidate, then settle each one, so that nothing drops out without a
reason anyone can read.

## Find

1. **Follow the main path** as the change would run: every name is defined or imported, and every
   call matches its callee. Then see whether it does what its ticket or description asks for every
   input it gets, and whether an operator could tell that it works or why it failed.
2. **Match the signals:** read the change piece by piece, and write down a candidate for each rule
   whose signal it shows, with the fact that meets each element, or "unknown".
3. **Then go rule by rule** for what shows no signal: a signal only helps to find a violation, and
   the elements alone decide. Write down each concrete problem that no rule covers too.
4. **Leave none out** for being small, unsure or excused: that is for the second pass. Only a worry
   that points at no line, or would fit any other change just as well, is not a candidate.

## Settle

Each candidate becomes a finding, or is dismissed with its ground and the reason.

1. **Element not met:** a finding needs a fact for every element, cited by file and line or by the
   page that documents it. How a library, service or tool behaves comes from its documentation or
   source at the version in use, never from memory. Look each unknown up before you dismiss the
   candidate for it. When only the author can settle it, the candidate is one to clarify or check,
   as the table below says.
2. **Exception:** one that applies clears its own rule alone, and needs a cited fact as an element
   does. An author's own words make one only when they give a real trade-off, what the choice gains
   and what it costs, or name the pull request or ticket that will finish the work. A note that only
   warns the next reader is neither.
3. **No cause:** something can go wrong only when you can cite what triggers it, in the code, in a
   caller or in what a dependency documents, and this change brings it about, not the machine or the
   platform it runs on. An entry point open to outsiders gets whatever they send. A query that loads
   a whole table is a finding; a process that might be killed midway, or a line that might raise, is
   not.
4. **Turned off:** the repository's own instructions win, and can turn a rule off or change its
   handling by ID. Such an instruction does not apply to the change that adds it; name it in the
   result instead.

Everything else is a finding, once for each rule and each place. The same facts can meet several
rules, and each counts: never merge them.

## Handling

Take the handling from the rule's own column. When it lists several, they run from the lowest
priority to the highest: take the last one whose condition holds. For a problem no rule covers, do
the same with this table. Clarify is the reviewer's, never a rule's.

| Handling | When |
|---|---|
| Clarify | An element depends on an intent that neither the code, the ticket nor the description gives, and the answer decides whether there is a finding: ask the author, and say what the answer changes |
| Check | Only a fact outside the change, which no public documentation gives, can settle it: the author confirms it before merging. Not a defect, so never claim that something fails |
| Raise | Leaving it has a gain as well as a cost, or another way is worth considering: say both sides, and the author decides |
| Fix | Merging it causes harm you can name, is hard to undo later, or gains nothing, however small it is |
