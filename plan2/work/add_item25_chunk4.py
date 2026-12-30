import sys
p = sys.argv[1]
t = open(p, encoding='utf-8').read()
lines = t.split('\n')
# 1. item 8 narrowed in place (its start, matched by the assembler, is unchanged)
i8 = next(i for i, l in enumerate(lines) if l.startswith('8. **The Word reader is light**'))
assert lines[i8 + 1].startswith('   changes and hidden text; text boxes'), lines[i8 + 1]
lines[i8 + 1] = ('   changes, and text marked hidden directly on a run or a paragraph mark (`w:vanish`, `w:specVanish`,\n'
                 '   `w:webHidden`); text hidden through a style, white or tiny text and the text of a text box inside a\n'
                 '   paragraph are not looked for and may be read; headers, footers, comments, equations and pictures are\n'
                 '   not read; a tab or a line break reads as a space, a non-breaking hyphen as a hyphen, and a content\n'
                 '   control is read through (the second fix run, group F12).')
# 2. sub-items of item 25
i25 = next(i for i, l in enumerate(lines) if l.startswith('25. **Built by the second fix run'))
assert i25 == len(lines) - 1 or all(not x.strip() for x in lines[i25 + 1:])
assert ' (o) ' not in lines[i25]
new = (
 " (o) 2.1, the Brief row, and the design bullet for the Word reader (F12): the reader reads what a person sees in a paragraph: `w:t` as text, `w:tab`, `w:ptab`, `w:br` and `w:cr` as one space, `w:noBreakHyphen` as a hyphen (only the children of a run count; the tab stops of a paragraph's properties are no tab), and looks through content controls (`w:sdt`) of the body, of a table and of a row, at any depth. It refuses text marked hidden directly on a run or a paragraph mark by `w:vanish`, `w:specVanish` or `w:webHidden` (a mark switched off by `0`, `false` or `off` is not hidden text). Not looked for, and so possibly read: text hidden through a style, white or tiny text, the text of a text box inside a paragraph. The committed contract (line 39: `hidden text` unqualified, `text boxes ... are not read`) and the committed design (line 38) say more than the code does until they are revised; item 8 above is narrowed in the same words. A table of contents that Word writes is believed to mark its page numbers `w:webHidden`, so a brief that holds one would be refused as hidden text (not tried on a file written by Word). Seven of the 31 changes the T02 record lists as caught by no test are now caught (the tab and the pipe delimiters, the frozen `Fact`, the join of the runs of a word, the line break between the paragraphs of a cell, the cleaning of the text, a document with no body); 24 stay recorded."
 " (p) 7.1, the cap of a `coincides` sentence (F14): the committed contract gives the 500 characters to a `coincides` sentence with the frame F4; the built default (the owner's answer: the defaults stay) gives the 500 to every `coincides` sentence, whatever its frame, and every statement in the plan now says so (the comment of `parameters.TEXT_CHARS_F4`, the docstring of `verify_evidence._cap`, the prompt sentence `500 for a coincides sentence`, the T03 test name, the Limits of T18). The restricted reading (500 only for a sentence that lists events) is described as the twenty-first entry of the Refinements, with the places that change together; it is not built. The lines that still say `with the frame F4` are the committed line 319 and the lines 524 and 604 of this file; how a model reads `500 for a coincides sentence` is shown by no test, only by the first call of T38."
)
lines[i25] = lines[i25] + new
open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('ok', len(t), '->', len('\n'.join(lines)))
