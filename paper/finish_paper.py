"""Selesaikan paper dengan Word (COM): §EQ§ → persamaan native (UnicodeMath BuildUp), §TOC§ → daftar isi, simpan DOCX + PDF."""
import os
import win32com.client as wc

HERE = os.path.dirname(os.path.abspath(__file__))
raw = os.path.join(HERE, 'AeroGrove_Full_Paper_raw.docx')
docx_out = os.path.join(HERE, 'AeroGrove_Full_Paper.docx')
pdf_out = os.path.join(HERE, 'AeroGrove_Full_Paper.pdf')
w = wc.DispatchEx('Word.Application'); w.Visible = False; w.DisplayAlerts = 0
try:
    d = w.Documents.Open(raw, False, True, False)   # read-only sumber, tak mengunci file
    n = 0
    paras = [d.Paragraphs(i + 1) for i in range(d.Paragraphs.Count)]
    for p in paras:
        t = p.Range.Text
        if t.startswith('§EQ§'):
            d.Range(p.Range.Start, p.Range.Start + 4).Delete()
            r = p.Range; r.MoveEnd(1, -1)
            m = d.OMaths.Add(r); m.OMaths(1).BuildUp(); n += 1
        elif t.startswith('§TOC§'):
            r = p.Range; r.MoveEnd(1, -1); r.Text = ''
            d.TablesOfContents.Add(r, True, 1, 2)
    d.Repaginate()
    for i in range(d.TablesOfContents.Count):
        toc = d.TablesOfContents(i + 1); toc.Update(); toc.Range.Font.Name = 'Arial'; toc.Range.Font.Size = 12
    d.SaveAs2(docx_out, FileFormat=16)
    d.ExportAsFixedFormat(pdf_out, 17)
    print('equations', n, 'pages', d.ComputeStatistics(2))
    d.Close(0)
finally:
    w.Quit()
