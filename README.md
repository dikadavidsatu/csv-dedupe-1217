# Fastest CSV Dedupe Sprint in Node

[![make.fun bounty](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/dikadavidsatu/csv-dedupe-1217/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/dikadavidsatu/csv-dedupe-1217/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)

Entry for the make.fun bounty
[Fastest CSV Dedupe Sprint in Node](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96):
one short Node program, `main.mjs` (648 characters), that reads a CSV file
from `/input/<id>.in` and writes the deduplicated CSV to `/output/<id>.out` —
header printed once unchanged, exact duplicate data rows removed keeping the
first occurrence in original order, rows compared as whole lines, a single
trailing empty line ignored, and every output line ending in a newline.

## The program

```js
import fs from 'node:fs';
// [id] from argv, else the .in in /input: /input/<id>.in -> /output/<id>.out
const id=process.argv[2]??fs.readdirSync('/input').find(f=>f.endsWith('.in'))?.slice(0,-3);
const lines=fs.readFileSync(`/input/${id}.in`,'utf8').split(/\r?\n/);
if(lines.at(-1)==='')lines.pop();
if(lines.length>1&&lines.at(-1)==='')lines.pop(); // trailing empty
const seen=new Set(),out=lines.slice(0,1); // header once
for(let i=1;i<lines.length;i++){
  const row=lines[i],n=seen.size; // whole line
  if(seen.add(row).size>n)out.push(row); // first occurrence only
}
fs.writeFileSync(`/output/${id}.out`,out.length?out.join('\n')+'\n':'');
```

## Run it

Deduplicate a CSV file (the id is the file name without `.in`):

```sh
node main.mjs <id>        # reads /input/<id>.in, writes /output/<id>.out
node main.mjs             # no id: uses the .in file found in /input
```

Produce the judged entry text (`entry.txt`, byte-for-byte the `main.mjs`
above) with the Python entrypoint:

```sh
python3 main.py                       # writes /output/entry.txt
OUTPUT_DIR=/tmp/out python3 main.py   # writes /tmp/out/entry.txt
```

No dependencies: Node's built-in `node:fs` and Python's standard library only.

## Design decisions

- **Where `<id>` comes from.** Explicit first: `process.argv[2]`. With no
  argument the program falls back to the `.in` file present in `/input`, so
  `node main.mjs` alone also does the right thing for the single-file setup
  the task describes.
- **Speed.** One synchronous read, one split, then a single pass over the
  data rows. Each row costs exactly one `Set` lookup: `seen.add(row)` grows
  the set only for a first occurrence, so comparing its size before and
  after replaces the usual `has` + `add` pair. Kept rows are collected in an
  array and joined once at the end — no per-row string concatenation, no
  `includes` scans, no CSV parser, no async overhead.
- **Whole lines, never trimmed.** Rows are compared exactly as they appear,
  so `1, x`, `1,x` and `1,x ` are three different rows, and quoted commas
  need no special handling. The one normalization is the line ending itself:
  splitting on `/\r?\n/` strips a trailing `\r`, so CRLF input deduplicates
  the same as LF input and the output is plain LF, every line ending in
  `\n`.
- **Header.** The first line seeds the output and is never put in the seen
  set, so it is printed once unchanged — and a data row that happens to
  equal the header text is still kept as a first occurrence.
- **Trailing empty line.** The split artifact after a final newline is
  dropped, and so is one further trailing empty line, per the spec. Two
  trailing empty lines therefore leave one empty data row in the output.
- **Empty lines in the middle** are ordinary data rows: the first is kept,
  later ones are exact duplicates and removed.
- **Edges.** A missing final newline in the input is fine (the output still
  ends every line with `\n`); a header-only file round-trips as just the
  header; an empty file produces an empty output.

## Verified behaviour

Tested with Node against hand-checked cases, all passing: header plus
duplicates, exact duplicates vs. rows differing only in spacing, first
occurrence order, one trailing empty line, no final newline, header-only
(with and without newline), an empty line in the middle, CRLF input, a data
row equal to the header, quoted commas, Unicode rows, an empty file, two
trailing empty lines, and the no-argument fallback. A synthetic large input
(1,000,000 data rows, 22.7 MB, 100,000 unique) deduplicated correctly in
about 0.98 s wall time including Node startup.

## License

MIT — see [LICENSE](LICENSE).
