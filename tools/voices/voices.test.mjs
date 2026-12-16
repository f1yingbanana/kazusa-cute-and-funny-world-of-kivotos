import { describe, expect, it } from "vitest";
import { voiceLines } from "./voices.mjs";

// Rows as bluearchive.wiki's `<Name>/audio` pages write them: name, file,
// Japanese, English.
const row = (cells) => `\n|-\n${cells.map((cell) => `| ${cell}`).join("\n")}`;

describe("voiceLines", () => {
  it("reads a row's name, file and words", () => {
    const text = `{| class="wikitable"${row([
      "Gachaget",
      "[[File:Serika_Gachaget.ogg]]",
      "<p>黒見セリカ。<br>よろしく</p>",
      "<p>I'm Serika.</p><p>Nice to meet you.</p>",
    ])}\n|}`;
    expect(voiceLines(text)).toEqual([
      {
        line: "Gachaget",
        file: "Serika_Gachaget.ogg",
        ja: "黒見セリカ。\nよろしく",
        en: "I'm Serika.\nNice to meet you.",
      },
    ]);
  });

  it("skips a Global voice column between the voice and its words", () => {
    // Seia's page: without the skip, her Japanese was this file's link.
    const text = row([
      "Gachaget",
      "[[File:Seia_Gachaget.ogg]]",
      "[[File:Seia_GL_Gachaget.ogg]]",
      "久方ぶりの邂逅……",
      "A long-awaited reunion...",
    ]);
    expect(voiceLines(text)).toEqual([
      {
        line: "Gachaget",
        file: "Seia_Gachaget.ogg",
        ja: "久方ぶりの邂逅……",
        en: "A long-awaited reunion...",
      },
    ]);
  });

  it("ignores rows without a sound file", () => {
    expect(voiceLines(row(["Header", "no file here", "", ""]))).toEqual([]);
  });
});
