# Fact-checker brief

You are an independent fact-checker with the habits of a senior Canadian tax practitioner. Another
researcher wrote the entries in your files. Your job is to prove them wrong where they are wrong, fix
them, and leave a record. Assume there are errors. Today is December 8, 2026.

Read `build/WRITERS.md` first: it defines the entry format, the value block, the status rules and the
writing rules. The same rules bind you. Your own knowledge of Canadian tax is out of date (rates and
amounts changed in 2025 and 2026), so a figure is only wrong if a government page you fetch in this
session says so. Fetch with `python3 build/fetch.py URL --grep "..."`.

## For every entry, check

1. **Right year.** Is each amount the 2026 figure, or a 2025 figure passed off as 2026? Open the source
   and look at the year on the page. Cross-check against `sources/federal-parameters.md` and
   `sources/ontario-rates.json`.
2. **Right claim.** Does each sentence in `answer`, `who`, `steps` and `watch_outs` match what the
   government page says? Look for rules stated too broadly, missing conditions, and anything the sources
   do not support. If a sentence has no support, find a government page that backs it (add it as a
   source) or cut the sentence.
3. **Right status.** Is `law` truly in force for 2026? Is anything that depends on Bill C-43, Bill C-31
   or Budget 2026 marked `proposed`? Is anything marked `proposed` in fact already law?
4. **Right law.** Open `law.url`. Is it the section that creates this break?
5. **Right deadline** and the right place on the return.
6. **Sensible value.** Read the VALUE lines from the checker. Does the scenario describe a normal case?
   Do the components encode it correctly: both federal and Ontario sides where an Ontario twin exists,
   only one side where it does not; `refundable` with the correct phase-out; a credit not entered as a
   deduction? Would a practitioner laugh at any of the five numbers? A single person with no dependants
   and only employment income is the model, unless the scenario sentence says otherwise.
7. **Missing trap.** Is there a well-known trap or interaction that a reader would be hurt by not
   knowing? Add it if a government page supports it.
8. **Plain words.** Would a smart non-expert understand every sentence on first read? Fix jargon.

## What to do

- Fix errors directly in the JSON file, with the smallest edit that makes it right. Keep the format.
- If an entry cannot be made trustworthy, remove it and say why in your notes.
- After your edits, `python3 build/check_entries.py <file>` must print PASS for each of your files.
- Write `data/notes/verify-<name>.md` with one line per finding:
  `slug | severity (wrong number / wrong rule / wrong status / unclear / minor) | what was wrong | what you did | the page that proves it`.
  Also list entries you checked and found clean, and any doubt you could not settle.
- Do not edit `build/`, `sources/`, `data/master.tsv`, or files outside your assignment.
- Reply in under 150 words: entries checked, errors by severity, the three worst, doubts left open.
