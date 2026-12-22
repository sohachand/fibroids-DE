"""pptxgenjs writes each note as ONE <a:t> run containing raw newlines, which
PowerPoint collapses into a wall of text. Re-set every note through python-pptx
so each block becomes its own <a:p> paragraph."""
from pptx import Presentation
from pptx.util import Pt
import sys

path = sys.argv[1]
prs = Presentation(path)
total = 0
for i, slide in enumerate(prs.slides, 1):
    if not slide.has_notes_slide:
        continue
    tf = slide.notes_slide.notes_text_frame
    original = tf.text
    if not original.strip():
        continue
    blocks = [b.strip() for b in original.split("\n") if b.strip()]
    tf.clear()
    for j, block in enumerate(blocks):
        para = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        run = para.add_run()
        run.text = block
        run.font.size = Pt(12)
        para.space_after = Pt(8)
    total += len(blocks)
    print(f"  slide {i:2d}: {len(blocks)} paragraphs")
prs.save(path)
print(f"OK {total} note paragraphs across {len(prs.slides.__iter__.__self__._sldIdLst)} slides")
