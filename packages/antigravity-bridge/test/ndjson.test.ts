import { Readable } from "node:stream";

import { expect, it } from "vitest";

import { readNdjson } from "../src/ndjson.ts";

it("decodes a UTF-8 character split across chunks and reads the final line without a newline", async () => {
  expect.hasAssertions();
  const text = "✅\u{2028}line\u{2029}paragraph";
  const bytes = Buffer.from(`${JSON.stringify({ text })}\r\nnot JSON\n{"id":7}`);
  const split = bytes.indexOf(Buffer.from("✅")) + 1;
  const input = Readable.from([
    bytes.subarray(0, split),
    bytes.subarray(split, split + 1),
    bytes.subarray(split + 1),
  ]);

  const records: unknown[] = [];
  for await (const value of readNdjson(input)) records.push(value);
  expect(records).toEqual([{ text }, { id: 7 }]);
});

it("checks record size in bytes before gathering the rest of the stream", async () => {
  expect.hasAssertions();
  const chunks = Readable.from([Buffer.from('"'), Buffer.from("✅✅"), Buffer.from('"\n')]);
  const records = readNdjson(chunks, 7);
  await expect(records.next()).rejects.toThrow("NDJSON record exceeds its byte limit.");
});
