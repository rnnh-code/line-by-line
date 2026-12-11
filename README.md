# Ontario Tax Breaks for AI

Every way to save on your 2026 taxes in Ontario, in one list your AI can read. Give it to your AI with last year's return and it tells you which ones fit.

This site lists the federal and Ontario tax credits, deductions, benefits and planning moves an Ontario resident can use for the 2026 tax year. There are 194 entries: 185 in law, 2 proposed, and 7 that have ended but that people still search for.

Each entry gives the rule in plain words, who qualifies, the deadline, the steps, the watch-outs, and the government sentence it rests on. Most also show what the move is worth at five incomes, from $40,000 to $300,000.

**Website:** https://tax.rainazar.com/

![The home page](.github/screenshot.png)

## Status: work in progress

This site is not finished and no tax professional has checked it.

On December 9, 2026, three AI models audited it: GPT scored it 6 out of 10, Gemini 7 and Grok 8. The serious problems they found have been fixed. **41 problems are still open.** They are listed on the [Known problems page](https://tax.rainazar.com/known-issues.html) and in [`site/known-issues.json`](site/known-issues.json). Each entry an open problem touches says so in a red box, and in the files for AI.

Use it as a map of what to ask about, and confirm anything you act on with the CRA, Ontario, or a tax professional. It is general information, not tax advice.

## Use it with an AI assistant

The site was built to be read by AI assistants as well as people.

| File | What it is |
|---|---|
| [`site/llms.txt`](site/llms.txt) | Where an assistant should start |
| [`site/breaks.md`](site/breaks.md) | Every entry in short form, about 43,000 words |
| `site/breaks/<slug>.md` | One entry in full, with its quoted government sources |
| [`site/breaks-index.json`](site/breaks-index.json) | The short form as JSON |
| [`site/breaks.json`](site/breaks.json) | Everything, about 1.5 MB |
| [`site/schema.md`](site/schema.md) | What each field means |
| [`site/known-issues.json`](site/known-issues.json) | The open problems |

The [For AI page](https://tax.rainazar.com/agents.html) has a ready-made prompt. Paste it into ChatGPT, Claude or Gemini and it will interview you, then match your answers to the entries.

## How the dollar figures are worked out

A small calculator works out the 2026 tax bill of an example person with and without each move. The difference is the figure shown. By default the person is a single Ontario employee who claims only the basic personal amount. Entries about couples, children or a business name their own example person, and price each person on their own return.

The calculator counts federal tax, Ontario tax, the Ontario surtax, the Ontario tax reduction, the Ontario Health Premium and Ontario's low-income workers credit. It leaves out CPP and EI and the Canada employment amount. The [method page](https://tax.rainazar.com/how.html) lists every rate it uses, with sources, and rebuilds the five example tax bills line by line.

## How it was checked

- A script matched 1,416 quoted sentences to their government pages, word for word.
- The calculator matches TaxTips.ca's published 2026 marginal rates in every bracket.
- Three rounds of audit by GPT, Gemini and Grok, described above.

The quote check proves a sentence is on the page. It does not prove the entry reads the rule correctly. That needs a person who knows Canadian tax.

## Found a problem?

Please [open an issue](https://github.com/rnnh-code/line-by-line/issues). Name the entry, what is wrong, and the government page that shows it.

## Build it yourself

You need Python 3. There are no other dependencies.

```bash
python3 build/build.py          # builds site/ from data/entries/*.json
python3 build/test_engine.py    # tests the tax calculator
python3 build/check_entries.py --all --quiet   # re-checks every quote against its live government page
```

`build/publish.sh` rebuilds the site and publishes the `site/` folder to the `gh-pages` branch, which GitHub serves at tax.rainazar.com.

Entries live in `data/entries/`, one JSON file per topic. [`build/WRITERS.md`](build/WRITERS.md) explains the format.

## License

The code is under the MIT License (see [LICENSE](LICENSE)). The entries and the text of the site are under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Quoted government text belongs to the Government of Canada and the Government of Ontario, and is quoted with its source.
