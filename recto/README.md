# Recto

A word processor, made with Brille. With Tally, the spreadsheet, it is an office suite.

![A report in Recto](recto.png)

```bash
brille/tools/build.sh --o3 recto
build/o3/recto "My report.docx"
```

- **Pages** are A4 or Letter, upright or on their side, with a header, a footer and page numbers. They break as you type. The ruler moves indents, and the zoom goes from 50% to 200%.
- **Text** has styles (Title, Subtitle, Heading 1 to 3, Body, Quote, Code), three families with real bold and italic faces, sizes, colors, highlights, links, and raised and lowered letters. Three looks change all styles at once.
- **Paragraphs** can be justified, spaced, indented and put in nested lists that number themselves.
- **Tables** get rows and columns from their menu, and wider columns by dragging a line. **Pictures** are PNG files, and their corners resize them.
- **Around it** are an outline that jumps to headings, find and replace, a word count, and undo for all of it.
- **Files** are `.docx`, `.md` and `.txt`. When a file has something that Recto can't keep, such as the comments in a Word file, it says so when it opens it, and asks before it saves over it. Only [a few small things](#what-a-word-file-loses-without-a-word) go without a word. What Markdown has beyond text, such as HTML and formulas, stays as it is written. The rest of a Markdown file is written in one way: a paragraph is one line, lists have `-`, and a link has its address beside it. If another program changed the file meanwhile, Recto asks too.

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
- Comments, footnotes, columns, text boxes, charts, form controls and marked changes of a Word file aren't kept, and neither is much else that Word can do. Recto names what a file has of these when it opens it. A part that is damaged is named too, and the rest opens without it.
- A formula of a Word file becomes a line of text, such as `x=(-b±√(b^2-4ac))/(2a)`, and Recto says so.
- Some things of a Word file do nothing here, but are kept for Word: the languages of its text, places where a word may be split, and the settings that split words at the ends of lines, swap the margins on every other page, mark changes, and leave names and times out of the file.
- A document can have at most 64 MB of text and half a million paragraphs and cells, and a Markdown file two million lines. Recto doesn't open a longer one, doesn't save one either, and doesn't take a paste that would make more paragraphs.
- Headers and footers stand about halfway into the margins, so those of a Word file can move a little. All text in one has the same size and color.
- Tables have the same lines everywhere, and only the head has a color behind it. A Word file whose cells differ in that loses it, and Recto says so.
- The built-in fonts cover most languages of Europe, with Greek and Cyrillic letters. Others, such as Vietnamese, Hebrew or Chinese, show as boxes, but are kept.
- Only pictures in PNG are shown, of up to 67 million pixels each and 268 million in a Word file. Others in a Word file are kept as they are. What a Word file cuts off at the sides of a picture stays hidden and is kept, but can't be changed here.
- In Markdown, a few things come out another way when a file is saved: `<br>` becomes a line break, `1.` on every item becomes `1.`, `2.`, `3.`, and bold or an HTML tag around a picture goes.
- It wasn't checked in Word itself, but with python-docx, with 3,000 real Markdown files, and with LibreOffice. That read about 1,500 test files of its own and of Apache POI before and after Recto had saved them, and their texts were compared, and for those of which Recto named no loss the pages too.

## What a Word file loses without a word

Recto has [a list](src/known.rt) of what it knows in a Word file, and names whatever isn't in it. So it also names what a later Word adds. These are the things in that list that it neither keeps nor names:

- What Word notes for itself: numbers of editing sessions, marks at spelling mistakes, bookmarks that it made and that no link leads to, tags that older versions gave to names and dates, the control that it puts around a table of contents or the number of a page, who saved the file last and when, how many words and pages it has, and a small picture of it.
- What SharePoint, LibreOffice, WPS Office and Google Docs note for themselves in a file.
- How Word's window, its menus, its drawing grid, a web page and a printer are set, where Word should do as an older version did, and how notes and formulas look in a file that has none.
- Names and locks of pictures, the names of looks of tables, and what was changed in styles of Word's own that no text has. Which style comes after which, and the order of styles in Word's menus.
- That a color or a font is that of the theme. The text keeps it, but no longer changes with the theme.
- Signs of the fonts Symbol and Wingdings become the same signs of all fonts, and a pattern behind text becomes one color.
- Of letters: joined ones and the room between pairs, up to a point more or less room between those of a style, how those of different heights stand on a line, and that the spelling of some text isn't checked.
- Of paragraphs: that a single line may be left alone on a page, which it never is here, and the finer rules for how words are split and which signs a Chinese or Japanese line can't start with.
- Of lists: how far each level is indented, and of its signs and numbers all of their look but bold, italic and a color: the size, the font, and what comes from the end of their paragraph, such as a line through them, a color behind them, or capitals. Recto names other kinds of signs and numbers.
- Of lists, two things differ after saving. A number that is bold, as all of its text is, isn't bold any more once some of the text isn't, and it is the same with italic and a color. What is typed in Word into an empty item looks like its number.
- Of tables: whether Word may change the widths of the columns, rows that are up to 24 points high, and a few points of difference in where the table stands and in the room within its cells.
- Of headers and footers: how far they are from the edge of the paper, and the language of their text.
- Of links: which window they open in.

The text is set in [Literata](../fonts/OFL-Literata.txt), [Inter](../fonts/OFL-Inter.txt) and [JetBrains Mono](../fonts/OFL-JetBrainsMono.txt), all under the SIL Open Font License. Brille's [fonts/build.py](https://github.com/pb3975/brille/blob/main/fonts/build.py) made [faces.rt](src/faces.rt) from their official releases.
