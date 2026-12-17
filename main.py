"""Entrypoint: write the judged Node program (main.mjs) to entry.txt.

Deterministic, Python standard library only. The output directory comes
from OUTPUT_DIR and defaults to /output.
"""

import os
from pathlib import Path

ENTRY = r"""import fs from 'node:fs';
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
"""


def main() -> None:
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.txt").write_text(ENTRY, encoding="utf-8")


if __name__ == "__main__":
    main()
