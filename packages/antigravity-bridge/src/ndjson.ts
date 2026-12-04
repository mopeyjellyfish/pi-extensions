import { StringDecoder } from "node:string_decoder";

import type { Readable } from "node:stream";

const LF = 10;
const DEFAULT_RECORD_BYTES = 8 * 1024 * 1024;

export class NdjsonRecordLimitError extends Error {
  constructor() {
    super("NDJSON record exceeds its byte limit.");
  }
}

function parseLine(line: string): unknown {
  try {
    return JSON.parse(line);
  } catch {
    return undefined;
  }
}

/** Frame on LF bytes only. JSON.parse accepts a trailing CR as whitespace. */
export async function* readNdjson(
  input: Readable,
  maxRecordBytes = DEFAULT_RECORD_BYTES,
): AsyncGenerator {
  const decoder = new StringDecoder("utf8");
  let line = "";
  let bytes = 0;
  for await (const chunk of input) {
    if (!Buffer.isBuffer(chunk)) throw new TypeError("Expected NDJSON bytes.");
    let start = 0;
    while (start < chunk.length) {
      const lf = chunk.indexOf(LF, start);
      const end = lf === -1 ? chunk.length : lf;
      bytes += end - start;
      if (bytes > maxRecordBytes) throw new NdjsonRecordLimitError();
      line += decoder.write(chunk.subarray(start, end));
      if (lf === -1) break;
      const record = parseLine(line + decoder.end());
      bytes = 0;
      line = "";
      start = lf + 1;
      if (record !== undefined) yield record;
    }
  }
  if (bytes > 0) {
    const record = parseLine(line + decoder.end());
    if (record !== undefined) yield record;
  }
}
