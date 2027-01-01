# Tally

A spreadsheet, made with Brille. With Recto, the word processor, it is an office suite.

![A budget in Tally](tally.png)

```bash
brille/tools/build.sh --o3 tally
build/o3/tally "My budget.xlsx"
```

- **Sheets** have 1,048,576 rows and 16,384 columns, and only what shows is drawn. Rows and columns can be resized, hidden, frozen, inserted and deleted, and formulas follow.
- **Formulas** have 292 functions, from `SUM` to `XLOOKUP` and `XIRR`, and follow what Microsoft's documentation says of them. References have the colors of their boxes on the sheet, and are picked with the pointer or the arrows. Names are completed, and arrays spill. Only what depends on a change is computed again.
- **Cells** have number formats and your own patterns, bold and italic, sizes, colors, borders, alignment, wrapping and merging. Conditional formats are color scales, data bars and rules.
- **Dates** count from 1900 as in Excel, or from 1904 in a file that does so.
- **Data** can be sorted by several columns, filtered by a list of values, and found and replaced. In order, signs such as `_` and `~` come before letters, as in Excel. But `-` and `'` count like other signs here, where Excel passes over them. The fill handle goes on with numbers, dates, days and months.
- **Charts** are columns, bars, lines, areas, pies and points. They sit on the sheet and follow its cells.
- **Files** are `.xlsx`, `.xlsm`, `.csv`, `.tsv` and `.txt`. When a file has something that Tally can't keep, such as macros or pivot tables, it says so when it opens it, and asks before it saves over it. Only small things go without a word: the zoom and the view of a sheet, split panes, whether columns have numbers instead of letters, how it was sorted last, the paper and its margins, the header and the footer that LibreOffice gives to every sheet, the mark of cells that a `'` made text, which way the text of a cell is read, the names of Excel's own cell styles, whose looks stay, the warnings that somebody dismissed, whether a name or the button of a filter is hidden, and who made the file. Of a chart these are its name and its locks, whether it moves with its cells, the gaps between its bars, its grid lines, the lines and marks of its axes, its frames, how its letters look and where its parts are. Text files keep their separator, their letters, the end of each line, the kind of new lines in cells, and the empty cells and lines at their ends. A cell that nobody changed or moved is written just as it was, such as `2e-3` or `"Tea"`. Formulas go into them as the results that show. If a number has more digits than there is room for, Tally says so and asks too. `tally --convert FROM TO` makes one file of another without a window.

Everything can be undone, up to 200 steps, or fewer if they are very large.

## Keys

They are as in Excel. F1 shows those that are used most, and the menus show others beside their commands.

| | |
|---|---|
| To the edge of the data, select on the way | Ctrl+arrows, Shift |
| Edit the cell, a new line in it | F2, Alt+Enter |
| Fix a reference with `$` | F4 |
| Sum, insert a function | Alt+=, Shift+F3 |
| Fill down, right, all selected cells | Ctrl+D, Ctrl+R, Ctrl+Enter |
| Paste values only | Ctrl+Shift+V |
| Number format, currency, percent | Ctrl+1, Ctrl+Shift+4, Ctrl+Shift+5 |
| Insert cells, delete cells | Ctrl++, Ctrl+- |
| The menu of the selected cells, rows, columns or chart | Shift+F10, or the Menu key |
| Filter, chart | Ctrl+Shift+L, F11 |
| Find, replace, go to a cell or a name | Ctrl+F, Ctrl+H, Ctrl+G |
| The next sheet, the one before | Ctrl+Page Down, Ctrl+Page Up |
| To the menus and tools, and back to the cells | F6 |

## What it doesn't do

- It wasn't checked in Excel itself, but with Excel's documentation, with Python's libraries for `.xlsx` and for statistics, and with LibreOffice. That read 518 test files of its own and of Apache POI before and after Tally had saved them, and their values, formulas and formats were compared.
- Pivot tables, macros, comments and pictures of an `.xlsx` file can't be kept. Neither can links, fonts, drop-down lists and other rules for what may be typed, protection, groups of rows, sparklines, conditional formats with icons, text that is turned or shrunk to its cell, and looks of single words in it. Tally names what a file has of these, and of much else, when it opens it. A part that is damaged is named too.
- Formulas that Tally can't compute, such as those with `LET`, `LAMBDA` or several ranges in parentheses, and what-if tables keep the results that their file has until something changes that they may read. That may be any cell for a what-if table, for a function that somebody made, and with `INDIRECT` or `OFFSET` in the formula. Then they give `#NAME?` in all cells that they filled, and so does what uses these, unless it counts, has a condition or catches errors, as `COUNT`, `SUMIF` and `IFERROR` do. Those are the cells that the file names, and as many more or fewer as a range of the same size in the formula gets. If it would fill others too, they stay empty and count as 0. That can be so if a program named only its first cell in the file, or if something was in its way when the file was saved. With `TODAY`, `NOW` or `RAND` in them they do so from the start. The formulas stay in the file, and Excel computes them again when it opens it. What `CELL("filename")` gives is still the path from Excel, also if the file is somewhere else now.
- Results that may be old already in a file are computed again when it is opened: if Excel was told to compute only by hand, and if the program that wrote the file can't compute or left it to others. What Tally can't compute then gives `#NAME?`. A program can also change a file without a sign that its results are old now. They stay so, in Excel too, until what they depend on is changed or F9 computes everything again. F9 leaves what Tally can't compute as it is, and says so.
- A chart has the names of its series at the top, or beside a pie, and Tally's own colors. Where another program had the names stays in the file, and so does the theme, from which other programs take the colors of the series in their order. What somebody else chose for a chart, such as another color, a dashed line, a text in it or the ends of an axis, can't be kept, and Tally says so. It has [a list](src/xlsx/known.rt) of what it knows in a chart, and names whatever isn't in it.
- References through several sheets, such as `Jan:Mar!B2`, work in `SUM`, `COUNT`, `COUNTA`, `AVERAGE`, `MIN` and `MAX` only.
- There are no tables with names. Formulas that name one, such as `SUM(Sales[Amount])`, get its cells when a file is opened. New rows below them don't count by themselves then.
- A computation can't be stopped. A formula over a whole column, put into hundreds of thousands of cells at once, takes minutes. So does opening a file that has such formulas without their results.
- A file can have up to 1 GB. One of Excel can have up to 20 million cells, and unpack to no more than 600 MB for a sheet and 2 GB in all. Texts of more than 32,767 letters, for which a cell of Excel has no room, can be 4 GB in all, where what many cells share counts for each of them. Tally doesn't open a larger one, and doesn't save one either. The results of formulas have no limit: 200,000 texts of 32,000 letters, as `REPT` can make them, take 14 GB of memory.
- `SUMPRODUCT` and other arrays over whole columns count only the rows that are used. `COUNTIF` and its kin count them all.
- A condition over several `OFFSET`s at once, as in `SUMIF(OFFSET(A1,{0,1,2},0),">0")`, gives `#VALUE!`, and names that use each other more than 100 deep give `#CIRC!`.
- It can't print or make a PDF.
- The built-in fonts cover most languages of Europe, with Greek and Cyrillic letters. Others, such as Vietnamese, Hebrew or Chinese, show as boxes, but are kept.

Cells are set in [Inter](../fonts/OFL-Inter.txt), under the SIL Open Font License, with digits that are all as wide. `fonts.py` made [faces.rt](src/faces.rt) from its official release.
