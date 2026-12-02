"""Keep subsection openings with their first compact evidence block."""
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table


def keep_evidence_openings(story):
    """Defer a short heading/context/table block when it will not fit.

    Long tables still use ReportLab's normal repeat-header row splitting.
    Applies to every subsection, not just a fixed case or page number.
    """
    result = []
    i = 0
    while i < len(story):
        start = story[i]
        if isinstance(start, Paragraph) and start.style.name in {"LS_H2", "LS_H3"}:
            j = i + 1
            # Only one or two introductory paragraphs, not an entire section.
            for _ in range(2):
                if j < len(story) and isinstance(story[j], Paragraph) and story[j].style.name == "LS_Body":
                    j += 1
                else:
                    break
            if j > i + 1 and j + 3 < len(story):
                gap, caption, grid, note = story[j:j+4]
                if (isinstance(gap, Spacer) and isinstance(caption, Paragraph)
                        and caption.style.name == "LS_Caption" and isinstance(grid, Table)
                        and grid._nrows <= 10 and isinstance(note, Paragraph)
                        and note.style.name == "LS_Caption"):
                    result.append(KeepTogether(story[i:j+4]))
                    i = j + 4
                    continue
        result.append(start)
        i += 1
    return result
