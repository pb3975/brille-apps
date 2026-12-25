# Folio

A word processor, made with Brille. With Tally, the spreadsheet, it is an office suite.

![A report in Folio](folio.png)

```bash
brille/tools/build.sh --o3 folio
build/o3/folio "My report.docx"
```

- **Pages** are A4 or Letter, upright or on their side, with a header, a footer and page numbers. They break as you type. The ruler moves indents, and the zoom goes from 50% to 200%.
- **Text** has styles (Title, Subtitle, Heading 1 to 3, Body, Quote, Code), three families with real bold and italic faces, sizes, colors, highlights, links, and raised and lowered letters. Three looks change all styles at once.
- **Paragraphs** can be justified, spaced, indented and put in nested lists that number themselves.
- **Tables** get rows and columns from their menu, and wider columns by dragging a line. **Pictures** are PNG files, and their corners resize them.
- **Around it** are an outline that jumps to headings, find and replace, a word count, and undo for all of it.
- **Files** are `.docx`, `.md` and `.txt`. When a file has something that Folio can't keep, such as the comments in a Word file, it says so when it opens it, and asks before it saves over it. What Markdown has beyond text, such as HTML and formulas, stays as it is written. The rest of a Markdown file is written in one way: a paragraph is one line, lists have `-`, and a link has its address beside it. If another program changed the file meanwhile, Folio asks too.

## Keys

They are as in Word, and F1 lists them.

| | |
|---|---|
| Bold, italic, underline | Ctrl+B, Ctrl+I, Ctrl+U |
| Heading 1 to 3, body | Ctrl+Alt+1 to 3, Ctrl+Shift+N |
| Left, center, right, justified | Ctrl+L, Ctrl+E, Ctrl+R, Ctrl+J |
| Bullets, numbers, deeper | Ctrl+Shift+L, Ctrl+Shift+7, Tab |
| Page break, link | Ctrl+Enter, Ctrl+K |
| Find, replace, next | Ctrl+F, Ctrl+H, F3 |
| Copy the address of a link | Ctrl+click |

`# `, `- `, `1. ` and `> ` at the start of a line make a heading, a list or a quote. Quotes and dashes turn into the right ones, and Ctrl+Z right after takes that back.

## What it doesn't do

- It can't print or make a PDF, and doesn't check the spelling.
- Comments, footnotes, columns, text boxes, charts and marked changes of a Word file aren't kept. Folio names what a file has of these when it opens it. A part that is damaged is named too, and the rest opens without it.
- A formula of a Word file becomes a line of text, such as `x=(-b±√(b^2-4ac))/(2a)`, and Folio says so.
- A document can have at most 64 MB of text, and a Word file at most half a million paragraphs and cells. Folio doesn't open a longer one, and doesn't save one either.
- Headers and footers stand about halfway into the margins, so those of a Word file can move a little. All text in one has the same size and color.
- Tables have the same lines everywhere, and only the head has a color behind it. A Word file whose cells differ in that loses it, and Folio says so.
- The built-in fonts cover most languages of Europe, with Greek and Cyrillic letters. Others, such as Vietnamese, Hebrew or Chinese, show as boxes, but are kept.
- Only pictures in PNG are shown, of up to 67 million pixels each and 268 million in a Word file. Others in a Word file are kept as they are. What a Word file cuts off at the sides of a picture stays hidden and is kept, but can't be changed here.
- In Markdown, a few things come out another way when a file is saved: `<br>` becomes a line break, `1.` on every item becomes `1.`, `2.`, `3.`, and bold or an HTML tag around a picture goes.
- It wasn't checked in Word itself, but with python-docx, with 3,000 real Markdown files, and with LibreOffice. That read about 1,500 test files of its own and of Apache POI before and after Folio had saved them, and their texts were compared, and for those of which Folio named no loss the pages too.

The text is set in [Literata](../fonts/OFL-Literata.txt), [Inter](../fonts/OFL-Inter.txt) and [JetBrains Mono](../fonts/OFL-JetBrainsMono.txt), all under the SIL Open Font License. Brille's [fonts/build.py](https://github.com/pb3975/brille/blob/main/fonts/build.py) made [faces.rt](src/faces.rt) from their official releases.
