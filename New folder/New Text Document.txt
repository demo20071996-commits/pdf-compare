# import fitz  # PyMuPDF
# from diff_match_patch import diff_match_patch
# from reportlab.lib.pagesizes import A4
# from reportlab.pdfgen import canvas
# from reportlab.lib.colors import HexColor, black
# from datetime import datetime
# import os
# import tempfile


# # -------------------------------------------------
# # Get PDF metadata dynamically
# # -------------------------------------------------
# def get_pdf_metadata(pdf_path):
#     doc = fitz.open(pdf_path)

#     page_count = doc.page_count
#     file_size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
#     modified_time = datetime.fromtimestamp(
#         os.path.getmtime(pdf_path)
#     ).strftime("%d/%m/%Y %H:%M:%S")

#     doc.close()

#     return {
#         "name": os.path.basename(pdf_path),
#         "pages": page_count,
#         "size": f"{file_size_mb:.2f} MB",
#         "modified": modified_time
#     }


# # -------------------------------------------------
# # Create summary page
# # -------------------------------------------------
# def create_summary(old_pdf, new_pdf, diffs, summary_pdf):
#     insertions = sum(1 for d in diffs if d[0] == 1)
#     deletions = sum(1 for d in diffs if d[0] == -1)
#     replacements = sum(1 for d in diffs if d[0] == 0 and d[1].strip())
#     total_changes = insertions + deletions + replacements

#     old_meta = get_pdf_metadata(old_pdf)
#     new_meta = get_pdf_metadata(new_pdf)

#     c = canvas.Canvas(summary_pdf, pagesize=A4)
#     w, h = A4

#     c.setFont("Helvetica", 9)
#     c.setFillColor(HexColor("#888888"))
#     c.drawCentredString(
#         w / 2, h - 40,
#         datetime.now().strftime("%d/%m/%Y %H:%M:%S")
#     )

#     c.setFont("Helvetica-Bold", 20)
#     c.setFillColor(black)
#     c.drawCentredString(w / 2, h - 70, "Compare Results")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h - 130, "Old File:")
#     c.drawRightString(w - 50, h - 130, "New File:")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h - 150, old_meta["name"])
#     c.setFont("Helvetica", 9)
#     c.drawString(50, h - 165, f'{old_meta["pages"]} pages ({old_meta["size"]})')
#     c.drawString(50, h - 180, old_meta["modified"])

#     c.setFont("Helvetica-Bold", 10)
#     c.drawRightString(w - 50, h - 150, new_meta["name"])
#     c.setFont("Helvetica", 9)
#     c.drawRightString(
#         w - 50, h - 165,
#         f'{new_meta["pages"]} pages ({new_meta["size"]})'
#     )
#     c.drawRightString(w - 50, h - 180, new_meta["modified"])

#     c.setFillColor(HexColor("#999999"))
#     c.drawCentredString(w / 2, h - 170, "versus")

#     y = h - 250
#     c.setFillColor(black)
#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, y, "Total Changes")

#     c.setFont("Helvetica-Bold", 36)
#     c.drawString(50, y - 40, str(total_changes))

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(220, y, "Content")

#     c.setFont("Helvetica", 10)
#     c.drawString(220, y - 25, f"{replacements}  Replacements")
#     c.drawString(220, y - 45, f"{insertions}  Insertions")
#     c.drawString(220, y - 65, f"{deletions}  Deletions")

#     c.showPage()
#     c.save()


# # -------------------------------------------------
# # Helper: colored comment annotation (FIXED)
# # -------------------------------------------------
# def add_colored_comment(page, pos, text, color, subject):
#     annot = page.add_text_annot(pos, text)

#     annot.set_info({
#         "icon": "Comment",
#         "title": "PDF Compare",
#         "subject": subject
#     })

#     annot.set_colors(stroke=color)

#     # ❌ REMOVED explicit popup rectangle
#     # This avoids blank horizontal space in PDF viewers

#     annot.set_open(False)
#     annot.set_flags(4)  # PRINT
#     annot.update()


# # -------------------------------------------------
# # Main compare function
# # -------------------------------------------------
# def compare_pdfs(old_pdf, new_pdf, output_pdf):
#     old_doc = fitz.open(old_pdf)
#     new_doc = fitz.open(new_pdf)

#     dmp = diff_match_patch()

#     old_all = "".join(p.get_text() for p in old_doc)
#     new_all = "".join(p.get_text() for p in new_doc)

#     summary_diffs = dmp.diff_main(old_all, new_all)
#     dmp.diff_cleanupSemantic(summary_diffs)

#     tmp_summary = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
#     create_summary(old_pdf, new_pdf, summary_diffs, tmp_summary)

#     out = fitz.open(tmp_summary)

#     for i in range(min(len(old_doc), len(new_doc))):
#         old_page = old_doc[i]

#         page = out.new_page(
#             width=old_page.rect.width,
#             height=old_page.rect.height
#         )
#         page.show_pdf_page(page.rect, old_doc, i)

#         old_words = old_page.get_text("words")
#         new_words = new_doc[i].get_text("words")

#         diffs = dmp.diff_main(
#             " ".join(w[4] for w in old_words),
#             " ".join(w[4] for w in new_words)
#         )
#         dmp.diff_cleanupSemantic(diffs)

#         old_idx = new_idx = 0

#         for op, txt in diffs:
#             words = txt.split()

#             if op == 0:
#                 old_idx += len(words)
#                 new_idx += len(words)
#                 continue

#             for _ in words:
#                 if op == -1 and old_idx < len(old_words):
#                     x0, y0, x1, y1, w, *_ = old_words[old_idx]
#                     page.draw_rect(fitz.Rect(x0, y0, x1, y1),
#                                    fill=(1, 0, 0), fill_opacity=0.3)
#                     add_colored_comment(page, (x1 + 3, y0),
#                                        f"[Old]: {w}\n[New]: (deleted)",
#                                        (1, 0, 0), "DELETE")
#                     old_idx += 1

#                 elif op == 1 and new_idx < len(new_words):
#                     x0, y0, x1, y1, w, *_ = new_words[new_idx]
#                     page.draw_rect(fitz.Rect(x0, y0, x1, y1),
#                                    fill=(0.4, 0.7, 1), fill_opacity=0.3)
#                     add_colored_comment(page, (x1 + 3, y0),
#                                        f"[Old]: (inserted)\n[New]: {w}",
#                                        (0.4, 0.7, 1), "ADD")
#                     new_idx += 1

#                 elif old_idx < len(old_words) and new_idx < len(new_words):
#                     x0, y0, x1, y1, ow, *_ = old_words[old_idx]
#                     _, _, _, _, nw, *_ = new_words[new_idx]

#                     if ow != nw:
#                         page.draw_rect(fitz.Rect(x0, y0, x1, y1),
#                                        fill=(1, 1, 0), fill_opacity=0.3)
#                         add_colored_comment(page, (x1 + 3, y0),
#                                            f"[Old]: {ow}\n[New]: {nw}",
#                                            (1, 1, 0), "REPLACE")

#                     old_idx += 1
#                     new_idx += 1

#     out.save(output_pdf)
#     out.close()
#     old_doc.close()
#     new_doc.close()


# # -------------------------------------------------
# # Run
# # -------------------------------------------------
# if __name__ == "__main__":
#     compare_pdfs("old.pdf", "new.pdf", "compare_output.pdf")
#     print("✅ PDF comparison completed successfully")







# One code funcital allmost is correct ------------------

# import fitz  # PyMuPDF
# from diff_match_patch import diff_match_patch
# from reportlab.lib.pagesizes import A4
# from reportlab.pdfgen import canvas
# from reportlab.lib.colors import HexColor, black
# from datetime import datetime
# import os
# import tempfile


# # -------------------------------------------------
# # Get PDF metadata
# # -------------------------------------------------
# def get_pdf_metadata(pdf_path):
#     doc = fitz.open(pdf_path)
#     meta = {
#         "name": os.path.basename(pdf_path),
#         "pages": doc.page_count,
#         "size": f"{os.path.getsize(pdf_path) / (1024 * 1024):.2f} MB",
#         "modified": datetime.fromtimestamp(
#             os.path.getmtime(pdf_path)
#         ).strftime("%d/%m/%Y %H:%M:%S")
#     }
#     doc.close()
#     return meta


# # -------------------------------------------------
# # Create summary page
# # -------------------------------------------------
# def create_summary(old_pdf, new_pdf, diffs, summary_pdf):
#     insertions = sum(1 for d in diffs if d[0] == 1)
#     deletions = sum(1 for d in diffs if d[0] == -1)
#     replacements = sum(1 for d in diffs if d[0] == 0 and d[1].strip())
#     total = insertions + deletions + replacements

#     old_meta = get_pdf_metadata(old_pdf)
#     new_meta = get_pdf_metadata(new_pdf)

#     c = canvas.Canvas(summary_pdf, pagesize=A4)
#     w, h = A4

#     c.setFont("Helvetica", 9)
#     c.setFillColor(HexColor("#888888"))
#     c.drawCentredString(w / 2, h - 40, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

#     c.setFont("Helvetica-Bold", 20)
#     c.setFillColor(black)
#     c.drawCentredString(w / 2, h - 70, "Compare Results")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h - 130, "Old File:")
#     c.drawRightString(w - 50, h - 130, "New File:")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h - 150, old_meta["name"])
#     c.setFont("Helvetica", 9)
#     c.drawString(50, h - 165, f'{old_meta["pages"]} pages ({old_meta["size"]})')
#     c.drawString(50, h - 180, old_meta["modified"])

#     c.setFont("Helvetica-Bold", 10)
#     c.drawRightString(w - 50, h - 150, new_meta["name"])
#     c.setFont("Helvetica", 9)
#     c.drawRightString(w - 50, h - 165,
#                       f'{new_meta["pages"]} pages ({new_meta["size"]})')
#     c.drawRightString(w - 50, h - 180, new_meta["modified"])

#     c.setFillColor(HexColor("#999999"))
#     c.drawCentredString(w / 2, h - 170, "versus")

#     y = h - 250
#     c.setFillColor(black)
#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, y, "Total Changes")
#     c.setFont("Helvetica-Bold", 36)
#     c.drawString(50, y - 40, str(total))

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(220, y, "Content")
#     c.setFont("Helvetica", 10)
#     c.drawString(220, y - 25, f"{replacements}  Replacements")
#     c.drawString(220, y - 45, f"{insertions}  Insertions")
#     c.drawString(220, y - 65, f"{deletions}  Deletions")

#     c.showPage()
#     c.save()


# # -------------------------------------------------
# # Add message/comment icon
# # -------------------------------------------------
# def add_comment(page, x, y, text, subject):
#     annot = page.add_text_annot((x, y), text)
#     # annot.set_icon("Comment")
#     annot.set_info({"icon": "Comment"})
#     annot.set_info({
#         "title": "PDF Compare",
#         "subject": subject
#     })
#     annot.set_open(False)
#     annot.set_flags(4)  # PRINT
#     annot.update()


# # -------------------------------------------------
# # Main compare function
# # -------------------------------------------------
# def compare_pdfs(old_pdf, new_pdf, output_pdf):
#     old_doc = fitz.open(old_pdf)
#     new_doc = fitz.open(new_pdf)

#     dmp = diff_match_patch()

#     old_all = "".join(p.get_text() for p in old_doc)
#     new_all = "".join(p.get_text() for p in new_doc)

#     summary_diffs = dmp.diff_main(old_all, new_all)
#     dmp.diff_cleanupSemantic(summary_diffs)

#     tmp_summary = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
#     create_summary(old_pdf, new_pdf, summary_diffs, tmp_summary)

#     out = fitz.open(tmp_summary)

#     for i in range(min(len(old_doc), len(new_doc))):
#         old_page = old_doc[i]
#         new_page = new_doc[i]

#         page = out.new_page(
#             width=old_page.rect.width,
#             height=old_page.rect.height
#         )
#         page.show_pdf_page(page.rect, old_doc, i)

#         old_words = old_page.get_text("words")
#         new_words = new_page.get_text("words")

#         diffs = dmp.diff_main(
#             " ".join(w[4] for w in old_words),
#             " ".join(w[4] for w in new_words)
#         )
#         dmp.diff_cleanupSemantic(diffs)

#         old_idx = new_idx = 0

#         for op, txt in diffs:
#             words = txt.split()

#             if op == 0:
#                 old_idx += len(words)
#                 new_idx += len(words)
#                 continue

#             for _ in words:
#                 icon_x = page.rect.width - 18

#                 # DELETE
#                 if op == -1 and old_idx < len(old_words):
#                     x0, y0, x1, y1, w, *_ = old_words[old_idx]
#                     page.draw_rect(
#                         fitz.Rect(x0, y0, x1, y1),
#                         fill=(1, 0.3, 0.3),
#                         fill_opacity=0.3
#                     )
#                     add_comment(
#                         page, icon_x, y0,
#                         f"[Old]: {w}\n[New]: (deleted)",
#                         "DELETE"
#                     )
#                     old_idx += 1

#                 # INSERT
#                 elif op == 1 and new_idx < len(new_words):
#                     x0, y0, x1, y1, w, *_ = new_words[new_idx]
#                     page.draw_rect(
#                         fitz.Rect(x0, y0, x1, y1),
#                         fill=(0.4, 0.7, 1),
#                         fill_opacity=0.3
#                     )
#                     add_comment(
#                         page, icon_x, y0,
#                         f"[Old]: (inserted)\n[New]: {w}",
#                         "INSERT"
#                     )
#                     new_idx += 1

#                 # REPLACE
#                 elif old_idx < len(old_words) and new_idx < len(new_words):
#                     x0, y0, x1, y1, ow, *_ = old_words[old_idx]
#                     _, _, _, _, nw, *_ = new_words[new_idx]

#                     if ow.lower() != nw.lower():
#                         page.draw_rect(
#                             fitz.Rect(x0, y0, x1, y1),
#                             fill=(1, 0.85, 0.3),
#                             fill_opacity=0.3
#                         )
#                         add_comment(
#                             page, icon_x, y0,
#                             f"[Old]: {ow}\n[New]: {nw}",
#                             "REPLACE"
#                         )

#                     old_idx += 1
#                     new_idx += 1

#     out.save(output_pdf)
#     out.close()
#     old_doc.close()
#     new_doc.close()


# # -------------------------------------------------
# # Run
# # -------------------------------------------------
# if __name__ == "__main__":
#     compare_pdfs("old.pdf", "new.pdf", "compare_output.pdf")
#     print("✅ PDF comparison completed successfully")
























# import fitz  # PyMuPDF
# from diff_match_patch import diff_match_patch
# from reportlab.lib.pagesizes import A4
# from reportlab.pdfgen import canvas
# from reportlab.lib.colors import HexColor, black
# from datetime import datetime
# import os
# import tempfile


# # -------------------------------------------------
# # Get PDF metadata
# # -------------------------------------------------
# def get_pdf_metadata(pdf_path):
#     doc = fitz.open(pdf_path)
#     meta = {
#         "name": os.path.basename(pdf_path),
#         "pages": doc.page_count,
#         "size": f"{os.path.getsize(pdf_path) / (1024 * 1024):.2f} MB",
#         "modified": datetime.fromtimestamp(
#             os.path.getmtime(pdf_path)
#         ).strftime("%d/%m/%Y %H:%M:%S")
#     }
#     doc.close()
#     return meta


# # -------------------------------------------------
# # Create summary page
# # -------------------------------------------------
# def create_summary(old_pdf, new_pdf, diffs, summary_pdf):
#     insertions = sum(1 for d in diffs if d[0] == 1)
#     deletions = sum(1 for d in diffs if d[0] == -1)
#     replacements = sum(1 for d in diffs if d[0] == 0 and d[1].strip())
#     total = insertions + deletions + replacements

#     old_meta = get_pdf_metadata(old_pdf)
#     new_meta = get_pdf_metadata(new_pdf)

#     c = canvas.Canvas(summary_pdf, pagesize=A4)
#     w, h = A4

#     c.setFont("Helvetica", 9)
#     c.setFillColor(HexColor("#888888"))
#     c.drawCentredString(w / 2, h - 40, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

#     c.setFont("Helvetica-Bold", 20)
#     c.setFillColor(black)
#     c.drawCentredString(w / 2, h - 70, "Compare Results")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h - 130, "Old File:")
#     c.drawRightString(w - 50, h - 130, "New File:")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h - 150, old_meta["name"])
#     c.setFont("Helvetica", 9)
#     c.drawString(50, h - 165, f'{old_meta["pages"]} pages ({old_meta["size"]})')
#     c.drawString(50, h - 180, old_meta["modified"])

#     c.setFont("Helvetica-Bold", 10)
#     c.drawRightString(w - 50, h - 150, new_meta["name"])
#     c.setFont("Helvetica", 9)
#     c.drawRightString(w - 50, h - 165,
#                       f'{new_meta["pages"]} pages ({new_meta["size"]})')
#     c.drawRightString(w - 50, h - 180, new_meta["modified"])

#     c.setFillColor(HexColor("#999999"))
#     c.drawCentredString(w / 2, h - 170, "versus")

#     y = h - 250
#     c.setFillColor(black)
#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, y, "Total Changes")
#     c.setFont("Helvetica-Bold", 36)
#     c.drawString(50, y - 40, str(total))

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(220, y, "Content")
#     c.setFont("Helvetica", 10)
#     c.drawString(220, y - 25, f"{replacements}  Replacements")
#     c.drawString(220, y - 45, f"{insertions}  Insertions")
#     c.drawString(220, y - 65, f"{deletions}  Deletions")

#     c.showPage()
#     c.save()


# # -------------------------------------------------
# # Add grouped comment icon (FINAL)
# # -------------------------------------------------
# def add_grouped_comment(page, x, y, lines, subject):
#     text = subject + ":\n" + "\n".join(lines)
#     annot = page.add_text_annot((x, y), text)

#     annot.set_info({
#         "icon": "Comment",
#         "title": "PDF Compare",
#         "subject": subject
#     })

#     annot.set_open(False)
#     annot.set_flags(4)
#     annot.update()


# # -------------------------------------------------
# # Main compare function (GROUPED FORMAT)
# # -------------------------------------------------
# def compare_pdfs(old_pdf, new_pdf, output_pdf):
#     old_doc = fitz.open(old_pdf)
#     new_doc = fitz.open(new_pdf)

#     dmp = diff_match_patch()

#     old_all = "".join(p.get_text() for p in old_doc)
#     new_all = "".join(p.get_text() for p in new_doc)

#     summary_diffs = dmp.diff_main(old_all, new_all)
#     dmp.diff_cleanupSemantic(summary_diffs)

#     tmp_summary = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
#     create_summary(old_pdf, new_pdf, summary_diffs, tmp_summary)

#     out = fitz.open(tmp_summary)

#     for i in range(min(len(old_doc), len(new_doc))):
#         old_page = old_doc[i]
#         new_page = new_doc[i]

#         page = out.new_page(
#             width=old_page.rect.width,
#             height=old_page.rect.height
#         )
#         page.show_pdf_page(page.rect, old_doc, i)

#         old_words = old_page.get_text("words")
#         new_words = new_page.get_text("words")

#         diffs = dmp.diff_main(
#             " ".join(w[4] for w in old_words),
#             " ".join(w[4] for w in new_words)
#         )
#         dmp.diff_cleanupSemantic(diffs)

#         old_idx = new_idx = 0
#         grouped = {}

#         for op, txt in diffs:
#             words = txt.split()

#             if op == 0:
#                 old_idx += len(words)
#                 new_idx += len(words)
#                 continue

#             for _ in words:
#                 if op == -1 and old_idx < len(old_words):
#                     x0, y0, x1, y1, ow, *_ = old_words[old_idx]
#                     line = int(y0 // 14)
#                     grouped.setdefault(line, []).append(f"{ow} → (deleted)")

#                     page.draw_rect(
#                         fitz.Rect(x0, y0, x1, y1),
#                         fill=(1, 0.3, 0.3),
#                         fill_opacity=0.3
#                     )
#                     old_idx += 1

#                 elif op == 1 and new_idx < len(new_words):
#                     x0, y0, x1, y1, nw, *_ = new_words[new_idx]
#                     line = int(y0 // 14)
#                     grouped.setdefault(line, []).append(f"(inserted) → {nw}")

#                     page.draw_rect(
#                         fitz.Rect(x0, y0, x1, y1),
#                         fill=(0.4, 0.7, 1),
#                         fill_opacity=0.3
#                     )
#                     new_idx += 1

#                 elif old_idx < len(old_words) and new_idx < len(new_words):
#                     x0, y0, x1, y1, ow, *_ = old_words[old_idx]
#                     _, _, _, _, nw, *_ = new_words[new_idx]

#                     if ow.lower() != nw.lower():
#                         line = int(y0 // 14)
#                         grouped.setdefault(line, []).append(f"{ow} → {nw}")

#                         page.draw_rect(
#                             fitz.Rect(x0, y0, x1, y1),
#                             fill=(1, 0.85, 0.3),
#                             fill_opacity=0.3
#                         )

#                     old_idx += 1
#                     new_idx += 1

#         for line, items in grouped.items():
#             add_grouped_comment(
#                 page,
#                 page.rect.width - 22,
#                 line * 14,
#                 items,
#                 "CHANGES"
#             )

#     out.save(output_pdf)
#     out.close()
#     old_doc.close()
#     new_doc.close()


# # -------------------------------------------------
# # Run
# # -------------------------------------------------
# if __name__ == "__main__":
#     compare_pdfs("old.pdf", "new.pdf", "compare_output.pdf")
#     print("✅ PDF comparison completed successfully")













# import fitz  # PyMuPDF
# from diff_match_patch import diff_match_patch
# from reportlab.lib.pagesizes import A4
# from reportlab.pdfgen import canvas
# from reportlab.lib.colors import HexColor, black
# from datetime import datetime
# import os
# import tempfile


# # -------------------------------------------------
# # Get PDF metadata
# # -------------------------------------------------
# def get_pdf_metadata(pdf_path):
#     doc = fitz.open(pdf_path)
#     meta = {
#         "name": os.path.basename(pdf_path),
#         "pages": doc.page_count,
#         "size": f"{os.path.getsize(pdf_path) / (1024 * 1024):.2f} MB",
#         "modified": datetime.fromtimestamp(
#             os.path.getmtime(pdf_path)
#         ).strftime("%d/%m/%Y %H:%M:%S")
#     }
#     doc.close()
#     return meta


# # -------------------------------------------------
# # Create summary page
# # -------------------------------------------------
# def create_summary(old_pdf, new_pdf, diffs, summary_pdf):
#     insertions = sum(1 for d in diffs if d[0] == 1)
#     deletions = sum(1 for d in diffs if d[0] == -1)
#     replacements = sum(1 for d in diffs if d[0] == 0 and d[1].strip())
#     total = insertions + deletions + replacements

#     old_meta = get_pdf_metadata(old_pdf)
#     new_meta = get_pdf_metadata(new_pdf)

#     c = canvas.Canvas(summary_pdf, pagesize=A4)
#     w, h = A4

#     c.setFont("Helvetica", 9)
#     c.setFillColor(HexColor("#888888"))
#     c.drawCentredString(
#         w / 2, h - 40,
#         datetime.now().strftime("%d/%m/%Y %H:%M:%S")
#     )

#     c.setFont("Helvetica-Bold", 20)
#     c.setFillColor(black)
#     c.drawCentredString(w / 2, h - 70, "Compare Results")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h - 150, old_meta["name"])
#     c.drawRightString(w - 50, h - 150, new_meta["name"])

#     c.setFont("Helvetica", 9)
#     c.drawString(50, h - 165, f'{old_meta["pages"]} pages ({old_meta["size"]})')
#     c.drawRightString(
#         w - 50, h - 165,
#         f'{new_meta["pages"]} pages ({new_meta["size"]})'
#     )

#     y = h - 240
#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, y, "Total Changes")
#     c.setFont("Helvetica-Bold", 36)
#     c.drawString(50, y - 40, str(total))

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(220, y, "Content")
#     c.setFont("Helvetica", 10)
#     c.drawString(220, y - 25, f"{replacements} Replacements")
#     c.drawString(220, y - 45, f"{insertions} Insertions")
#     c.drawString(220, y - 65, f"{deletions} Deletions")

#     c.showPage()
#     c.save()


# # -------------------------------------------------
# # Add grouped comment (VERSION SAFE)
# # -------------------------------------------------
# def add_grouped_comment(page, x, y, lines, subject):
#     text = subject + ":\n" + "\n".join(lines)

#     annot = page.add_text_annot((x, y), text)

#     # ONLY valid keys – no icon, no set_icon
#     annot.set_info({
#         "title": "PDF Compare",
#         "subject": subject
#     })

#     annot.set_open(False)
#     annot.set_flags(4)  # ✅ PRINT flag (works in all PyMuPDF versions)
#     annot.update()


# # -------------------------------------------------
# # Main compare function
# # -------------------------------------------------
# def compare_pdfs(old_pdf, new_pdf, output_pdf):
#     old_doc = fitz.open(old_pdf)
#     new_doc = fitz.open(new_pdf)
#     dmp = diff_match_patch()

#     # ---- summary diff ----
#     old_all = "".join(p.get_text() for p in old_doc)
#     new_all = "".join(p.get_text() for p in new_doc)

#     summary_diffs = dmp.diff_main(old_all, new_all)
#     dmp.diff_cleanupSemantic(summary_diffs)

#     tmp_summary = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
#     create_summary(old_pdf, new_pdf, summary_diffs, tmp_summary)

#     out = fitz.open(tmp_summary)

#     # ---- page-by-page comparison ----
#     for i in range(min(len(old_doc), len(new_doc))):
#         old_page = old_doc[i]
#         new_page = new_doc[i]

#         page = out.new_page(
#             width=old_page.rect.width,
#             height=old_page.rect.height
#         )

#         # Preserve original layout
#         page.show_pdf_page(page.rect, old_doc, i)

#         old_words = old_page.get_text("words")
#         new_words = new_page.get_text("words")

#         diffs = dmp.diff_main(
#             " ".join(w[4] for w in old_words),
#             " ".join(w[4] for w in new_words)
#         )
#         dmp.diff_cleanupSemantic(diffs)

#         old_idx = new_idx = 0
#         grouped = {}

#         for op, txt in diffs:
#             words = txt.split()

#             if op == 0:
#                 old_idx += len(words)
#                 new_idx += len(words)
#                 continue

#             for _ in words:
#                 # DELETE
#                 if op == -1 and old_idx < len(old_words):
#                     x0, y0, x1, y1, ow, *_ = old_words[old_idx]
#                     grouped.setdefault(y0, []).append(f"{ow} → (deleted)")

#                     page.draw_rect(
#                         fitz.Rect(x0, y0, x1, y1),
#                         fill=(1, 0.3, 0.3),
#                         fill_opacity=0.35
#                     )
#                     old_idx += 1

#                 # INSERT
#                 elif op == 1 and new_idx < len(new_words):
#                     x0, y0, x1, y1, nw, *_ = new_words[new_idx]
#                     grouped.setdefault(y0, []).append(f"(inserted) → {nw}")

#                     page.draw_rect(
#                         fitz.Rect(x0, y0, x1, y1),
#                         fill=(0.4, 0.7, 1),
#                         fill_opacity=0.35
#                     )
#                     new_idx += 1

#                 # REPLACE
#                 elif old_idx < len(old_words) and new_idx < len(new_words):
#                     x0, y0, x1, y1, ow, *_ = old_words[old_idx]
#                     _, _, _, _, nw, *_ = new_words[new_idx]

#                     if ow.lower() != nw.lower():
#                         grouped.setdefault(y0, []).append(f"{ow} → {nw}")

#                         page.draw_rect(
#                             fitz.Rect(x0, y0, x1, y1),
#                             fill=(1, 0.85, 0.3),
#                             fill_opacity=0.35
#                         )

#                     old_idx += 1
#                     new_idx += 1

#         # ---- add one comment icon per line ----
#         for y, items in grouped.items():
#             add_grouped_comment(
#                 page,
#                 page.rect.width - 20,
#                 y,
#                 items,
#                 "CHANGES"
#             )

#     out.save(output_pdf)
#     out.close()
#     old_doc.close()
#     new_doc.close()


# # -------------------------------------------------
# # Run
# # -------------------------------------------------
# if __name__ == "__main__":
#     compare_pdfs("old.pdf", "new.pdf", "compare_output.pdf")
#     print("✅ PDF comparison completed successfully")





# import fitz  # PyMuPDF
# from diff_match_patch import diff_match_patch
# from reportlab.lib.pagesizes import A4
# from reportlab.pdfgen import canvas
# from reportlab.lib.colors import HexColor, black
# from datetime import datetime
# import os
# import tempfile

# GROUP_THRESHOLD = 2   # 🔥 minimum changes to create grouped comment


# # -------------------------------------------------
# # Metadata
# # -------------------------------------------------
# def get_pdf_metadata(path):
#     doc = fitz.open(path)
#     meta = {
#         "name": os.path.basename(path),
#         "pages": doc.page_count,
#         "size": f"{os.path.getsize(path) / (1024*1024):.2f} MB",
#         "modified": datetime.fromtimestamp(
#             os.path.getmtime(path)
#         ).strftime("%d/%m/%Y %H:%M:%S")
#     }
#     doc.close()
#     return meta


# # -------------------------------------------------
# # Summary Page
# # -------------------------------------------------
# def create_summary(old_pdf, new_pdf, diffs, out_pdf):
#     ins = sum(1 for d in diffs if d[0] == 1)
#     dele = sum(1 for d in diffs if d[0] == -1)
#     rep = sum(1 for d in diffs if d[0] == 0 and d[1].strip())
#     total = ins + dele + rep

#     o = get_pdf_metadata(old_pdf)
#     n = get_pdf_metadata(new_pdf)

#     c = canvas.Canvas(out_pdf, pagesize=A4)
#     w, h = A4

#     c.setFont("Helvetica", 9)
#     c.setFillColor(HexColor("#888"))
#     c.drawCentredString(w/2, h-40, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

#     c.setFont("Helvetica-Bold", 20)
#     c.setFillColor(black)
#     c.drawCentredString(w/2, h-70, "Compare Results")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h-130, "Old File:")
#     c.drawRightString(w-50, h-130, "New File:")

#     c.drawString(50, h-150, o["name"])
#     c.drawRightString(w-50, h-150, n["name"])

#     c.setFont("Helvetica", 9)
#     c.drawString(50, h-165, f'{o["pages"]} pages ({o["size"]})')
#     c.drawRightString(w-50, h-165, f'{n["pages"]} pages ({n["size"]})')

#     c.setFillColor(HexColor("#999"))
#     c.drawCentredString(w/2, h-170, "versus")

#     y = h-250
#     c.setFillColor(black)
#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, y, "Total Changes")
#     c.setFont("Helvetica-Bold", 36)
#     c.drawString(50, y-40, str(total))

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(220, y, "Content")
#     c.setFont("Helvetica", 10)
#     c.drawString(220, y-25, f"{rep} Replacements")
#     c.drawString(220, y-45, f"{ins} Insertions")
#     c.drawString(220, y-65, f"{dele} Deletions")

#     c.showPage()
#     c.save()


# # -------------------------------------------------
# # Grouped Comment (SAFE)
# # -------------------------------------------------
# def add_group_comment(page, x, y, items):
#     text = "CHANGES:\n" + "\n".join(items)
#     annot = page.add_text_annot((x, y), text)
#     annot.set_info({
#         "title": "PDF Compare",
#         "subject": "Grouped changes"
#     })
#     annot.set_open(False)
#     annot.update()


# # -------------------------------------------------
# # MAIN COMPARE (SMART GROUP-WISE)
# # -------------------------------------------------
# def compare_pdfs(old_pdf, new_pdf, output_pdf):
#     old_doc = fitz.open(old_pdf)
#     new_doc = fitz.open(new_pdf)
#     dmp = diff_match_patch()

#     full_old = "".join(p.get_text() for p in old_doc)
#     full_new = "".join(p.get_text() for p in new_doc)

#     summary_diffs = dmp.diff_main(full_old, full_new)
#     dmp.diff_cleanupSemantic(summary_diffs)

#     tmp_summary = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
#     create_summary(old_pdf, new_pdf, summary_diffs, tmp_summary)

#     out = fitz.open(tmp_summary)

#     for i in range(min(len(old_doc), len(new_doc))):
#         old_page = old_doc[i]
#         new_page = new_doc[i]

#         page = out.new_page(
#             width=old_page.rect.width,
#             height=old_page.rect.height
#         )
#         page.show_pdf_page(page.rect, old_doc, i)

#         ow = old_page.get_text("words")
#         nw = new_page.get_text("words")

#         diffs = dmp.diff_main(
#             " ".join(w[4] for w in ow),
#             " ".join(w[4] for w in nw)
#         )
#         dmp.diff_cleanupSemantic(diffs)

#         oi = ni = 0
#         grouped = {}

#         for op, txt in diffs:
#             words = txt.split()

#             if op == 0:
#                 oi += len(words)
#                 ni += len(words)
#                 continue

#             for _ in words:
#                 if op == -1 and oi < len(ow):
#                     x0,y0,x1,y1,w,*_ = ow[oi]
#                     line = int(y0 // 14)
#                     grouped.setdefault(line, []).append(f"{w} → (deleted)")
#                     page.draw_rect(fitz.Rect(x0,y0,x1,y1),
#                                    fill=(1,0.3,0.3), fill_opacity=0.3)
#                     oi += 1

#                 elif op == 1 and ni < len(nw):
#                     x0,y0,x1,y1,w,*_ = nw[ni]
#                     line = int(y0 // 14)
#                     grouped.setdefault(line, []).append(f"(inserted) → {w}")
#                     page.draw_rect(fitz.Rect(x0,y0,x1,y1),
#                                    fill=(0.4,0.7,1), fill_opacity=0.3)
#                     ni += 1

#                 elif oi < len(ow) and ni < len(nw):
#                     x0,y0,x1,y1,owd,*_ = ow[oi]
#                     _,_,_,_,nwd,*_ = nw[ni]
#                     if owd != nwd:
#                         line = int(y0 // 14)
#                         grouped.setdefault(line, []).append(f"{owd} → {nwd}")
#                         page.draw_rect(fitz.Rect(x0,y0,x1,y1),
#                                        fill=(1,0.85,0.3), fill_opacity=0.3)
#                     oi += 1
#                     ni += 1

#         # ✅ ADD GROUPED COMMENT ONLY IF MANY CHANGES
#         for line, items in grouped.items():
#             if len(items) >= GROUP_THRESHOLD:
#                 add_group_comment(
#                     page,
#                     page.rect.width - 20,
#                     line * 14,
#                     items
#                 )

#     out.save(output_pdf)
#     out.close()
#     old_doc.close()
#     new_doc.close()


# # -------------------------------------------------
# # RUN
# # -------------------------------------------------
# if __name__ == "__main__":
#     compare_pdfs("old.pdf", "new.pdf", "compare_output.pdf")
#     print("✅ GROUP-WISE PDF comparison completed")







# import fitz  # PyMuPDF
# from diff_match_patch import diff_match_patch
# from reportlab.lib.pagesizes import A4
# from reportlab.pdfgen import canvas
# from reportlab.lib.colors import HexColor, black
# from datetime import datetime
# import os
# import tempfile

# GROUP_THRESHOLD = 2   # Minimum changes per line to create grouped icon


# # -------------------------------------------------
# # Metadata
# # -------------------------------------------------
# def get_pdf_metadata(path):
#     doc = fitz.open(path)
#     meta = {
#         "name": os.path.basename(path),
#         "pages": doc.page_count,
#         "size": f"{os.path.getsize(path)/(1024*1024):.2f} MB",
#         "modified": datetime.fromtimestamp(
#             os.path.getmtime(path)
#         ).strftime("%d/%m/%Y %H:%M:%S")
#     }
#     doc.close()
#     return meta


# # -------------------------------------------------
# # Summary Page
# # -------------------------------------------------
# def create_summary(old_pdf, new_pdf, diffs, out_pdf):

#     ins = sum(1 for d in diffs if d[0] == 1)
#     dele = sum(1 for d in diffs if d[0] == -1)
#     rep = sum(1 for d in diffs if d[0] == 0 and d[1].strip())
#     total = ins + dele + rep

#     o = get_pdf_metadata(old_pdf)
#     n = get_pdf_metadata(new_pdf)

#     c = canvas.Canvas(out_pdf, pagesize=A4)
#     w, h = A4

#     c.setFont("Helvetica", 9)
#     c.setFillColor(HexColor("#888"))
#     c.drawCentredString(w/2, h-40,
#                         datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

#     c.setFont("Helvetica-Bold", 20)
#     c.setFillColor(black)
#     c.drawCentredString(w/2, h-70, "Compare Results")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h-130, "Old File:")
#     c.drawRightString(w-50, h-130, "New File:")

#     c.drawString(50, h-150, o["name"])
#     c.drawRightString(w-50, h-150, n["name"])

#     c.setFont("Helvetica", 9)
#     c.drawString(50, h-165,
#                  f'{o["pages"]} pages ({o["size"]})')
#     c.drawRightString(w-50, h-165,
#                       f'{n["pages"]} pages ({n["size"]})')

#     c.setFillColor(HexColor("#999"))
#     c.drawCentredString(w/2, h-170, "versus")

#     y = h-250
#     c.setFillColor(black)
#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, y, "Total Changes")

#     c.setFont("Helvetica-Bold", 36)
#     c.drawString(50, y-40, str(total))

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(220, y, "Content")

#     c.setFont("Helvetica", 10)
#     c.drawString(220, y-25, f"{rep} Replacements")
#     c.drawString(220, y-45, f"{ins} Insertions")
#     c.drawString(220, y-65, f"{dele} Deletions")

#     c.showPage()
#     c.save()


# # -------------------------------------------------
# # Add Colored Group Comment
# # -------------------------------------------------
# def add_group_comment(page, x, y, items):

#     text = "CHANGES:\n" + "\n".join(items)
#     annot = page.add_text_annot((x, y), text)

#     delete_count = sum("(deleted)" in i for i in items)
#     insert_count = sum("(inserted)" in i for i in items)

#     # Decide dominant type
#     if delete_count > insert_count:
#         annot.set_colors(stroke=(1, 0, 0))        # 🔴 Red
#         subject = "DELETE"
#     elif insert_count > delete_count:
#         annot.set_colors(stroke=(0, 0, 1))        # 🔵 Blue
#         subject = "INSERT"
#     else:
#         annot.set_colors(stroke=(1, 0.75, 0))     # 🟡 Yellow
#         subject = "REPLACE"

#     annot.set_info({
#         "title": "PDF Compare",
#         "subject": subject
#     })

#     annot.set_open(False)
#     annot.update()


# # -------------------------------------------------
# # MAIN COMPARE FUNCTION
# # -------------------------------------------------
# def compare_pdfs(old_pdf, new_pdf, output_pdf):

#     old_doc = fitz.open(old_pdf)
#     new_doc = fitz.open(new_pdf)
#     dmp = diff_match_patch()

#     # Summary diff
#     full_old = "".join(p.get_text() for p in old_doc)
#     full_new = "".join(p.get_text() for p in new_doc)

#     summary_diffs = dmp.diff_main(full_old, full_new)
#     dmp.diff_cleanupSemantic(summary_diffs)

#     tmp_summary = tempfile.NamedTemporaryFile(
#         delete=False, suffix=".pdf").name

#     create_summary(old_pdf, new_pdf, summary_diffs, tmp_summary)

#     out = fitz.open(tmp_summary)

#     for i in range(min(len(old_doc), len(new_doc))):

#         old_page = old_doc[i]
#         new_page = new_doc[i]

#         page = out.new_page(
#             width=old_page.rect.width,
#             height=old_page.rect.height
#         )

#         page.show_pdf_page(page.rect, old_doc, i)

#         ow = old_page.get_text("words")
#         nw = new_page.get_text("words")

#         diffs = dmp.diff_main(
#             " ".join(w[4] for w in ow),
#             " ".join(w[4] for w in nw)
#         )
#         dmp.diff_cleanupSemantic(diffs)

#         oi = ni = 0
#         grouped = {}

#         for op, txt in diffs:
#             words = txt.split()

#             if op == 0:
#                 oi += len(words)
#                 ni += len(words)
#                 continue

#             for _ in words:

#                 if op == -1 and oi < len(ow):
#                     x0,y0,x1,y1,w,*_ = ow[oi]
#                     line = int(y0 // 14)
#                     grouped.setdefault(line, []).append(
#                         f"{w} → (deleted)")
#                     page.draw_rect(
#                         fitz.Rect(x0,y0,x1,y1),
#                         fill=(1,0.3,0.3),
#                         fill_opacity=0.3
#                     )
#                     oi += 1

#                 elif op == 1 and ni < len(nw):
#                     x0,y0,x1,y1,w,*_ = nw[ni]
#                     line = int(y0 // 14)
#                     grouped.setdefault(line, []).append(
#                         f"(inserted) → {w}")
#                     page.draw_rect(
#                         fitz.Rect(x0,y0,x1,y1),
#                         fill=(0.4,0.7,1),
#                         fill_opacity=0.3
#                     )
#                     ni += 1

#                 elif oi < len(ow) and ni < len(nw):
#                     x0,y0,x1,y1,owd,*_ = ow[oi]
#                     _,_,_,_,nwd,*_ = nw[ni]
#                     if owd != nwd:
#                         line = int(y0 // 14)
#                         grouped.setdefault(line, []).append(
#                             f"{owd} → {nwd}")
#                         page.draw_rect(
#                             fitz.Rect(x0,y0,x1,y1),
#                             fill=(1,0.85,0.3),
#                             fill_opacity=0.3
#                         )
#                     oi += 1
#                     ni += 1

#         # Add grouped icon only if threshold met
#         for line, items in grouped.items():
#             if len(items) >= GROUP_THRESHOLD:
#                 add_group_comment(
#                     page,
#                     page.rect.width - 18,
#                     line * 14,
#                     items
#                 )

#     out.save(output_pdf)
#     out.close()
#     old_doc.close()
#     new_doc.close()


# # -------------------------------------------------
# # RUN
# # -------------------------------------------------
# if __name__ == "__main__":
#     compare_pdfs("old.pdf", "new.pdf", "compare_output.pdf")
#     print("✅ GROUP-WISE PDF comparison completed successfully")





# import fitz  # PyMuPDF
# from diff_match_patch import diff_match_patch
# from reportlab.lib.pagesizes import A4
# from reportlab.pdfgen import canvas
# from reportlab.lib.colors import HexColor, black
# from datetime import datetime
# import os
# import tempfile

# GROUP_THRESHOLD = 2  # Minimum changes in same line to create grouped icon


# # -------------------------------------------------
# # METADATA
# # -------------------------------------------------
# def get_pdf_metadata(path):
#     doc = fitz.open(path)
#     meta = {
#         "name": os.path.basename(path),
#         "pages": doc.page_count,
#         "size": f"{os.path.getsize(path)/(1024*1024):.2f} MB",
#         "modified": datetime.fromtimestamp(
#             os.path.getmtime(path)
#         ).strftime("%d/%m/%Y %H:%M:%S")
#     }
#     doc.close()
#     return meta


# # -------------------------------------------------
# # SUMMARY PAGE
# # -------------------------------------------------
# def create_summary(old_pdf, new_pdf, diffs, out_pdf):

#     insertions = sum(1 for d in diffs if d[0] == 1)
#     deletions = sum(1 for d in diffs if d[0] == -1)
#     replacements = sum(1 for d in diffs if d[0] == 0 and d[1].strip())
#     total = insertions + deletions + replacements

#     o = get_pdf_metadata(old_pdf)
#     n = get_pdf_metadata(new_pdf)

#     c = canvas.Canvas(out_pdf, pagesize=A4)
#     w, h = A4

#     c.setFont("Helvetica", 9)
#     c.setFillColor(HexColor("#888"))
#     c.drawCentredString(w/2, h-40,
#                         datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

#     c.setFont("Helvetica-Bold", 20)
#     c.setFillColor(black)
#     c.drawCentredString(w/2, h-70, "Compare Results")

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, h-130, "Old File:")
#     c.drawRightString(w-50, h-130, "New File:")

#     c.drawString(50, h-150, o["name"])
#     c.drawRightString(w-50, h-150, n["name"])

#     c.setFont("Helvetica", 9)
#     c.drawString(50, h-165,
#                  f'{o["pages"]} pages ({o["size"]})')
#     c.drawRightString(w-50, h-165,
#                       f'{n["pages"]} pages ({n["size"]})')

#     c.setFillColor(HexColor("#999"))
#     c.drawCentredString(w/2, h-170, "versus")

#     y = h-250
#     c.setFillColor(black)
#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(50, y, "Total Changes")

#     c.setFont("Helvetica-Bold", 36)
#     c.drawString(50, y-40, str(total))

#     c.setFont("Helvetica-Bold", 10)
#     c.drawString(220, y, "Content")

#     c.setFont("Helvetica", 10)
#     c.drawString(220, y-25, f"{replacements} Replacements")
#     c.drawString(220, y-45, f"{insertions} Insertions")
#     c.drawString(220, y-65, f"{deletions} Deletions")

#     c.showPage()
#     c.save()


# # -------------------------------------------------
# # ADD GROUP COMMENT WITH BEFORE / AFTER
# # -------------------------------------------------
# def add_group_comment(page, x, y, before_words, after_words):

#     before_text = " ".join(before_words).strip()
#     after_text = " ".join(after_words).strip()

#     popup_text = (
#         "BEFORE:\n"
#         + (before_text if before_text else "(none)")
#         + "\n\nAFTER:\n"
#         + (after_text if after_text else "(none)")
#     )

#     annot = page.add_text_annot((x, y), popup_text)

#     # Decide color
#     if before_text and not after_text:
#         annot.set_colors(stroke=(1, 0, 0))      # 🔴 Delete
#         subject = "DELETE"
#     elif after_text and not before_text:
#         annot.set_colors(stroke=(0, 0, 1))      # 🔵 Insert
#         subject = "INSERT"
#     else:
#         annot.set_colors(stroke=(1, 0.75, 0))   # 🟡 Replace
#         subject = "REPLACE"

#     annot.set_info({
#         "title": "PDF Compare",
#         "subject": subject
#     })

#     annot.set_open(False)
#     annot.update()


# # -------------------------------------------------
# # MAIN COMPARE FUNCTION
# # -------------------------------------------------
# def compare_pdfs(old_pdf, new_pdf, output_pdf):

#     old_doc = fitz.open(old_pdf)
#     new_doc = fitz.open(new_pdf)
#     dmp = diff_match_patch()

#     # SUMMARY DIFF
#     full_old = "".join(p.get_text() for p in old_doc)
#     full_new = "".join(p.get_text() for p in new_doc)

#     summary_diffs = dmp.diff_main(full_old, full_new)
#     dmp.diff_cleanupSemantic(summary_diffs)

#     tmp_summary = tempfile.NamedTemporaryFile(
#         delete=False, suffix=".pdf").name

#     create_summary(old_pdf, new_pdf, summary_diffs, tmp_summary)

#     out = fitz.open(tmp_summary)

#     # PAGE BY PAGE
#     for i in range(min(len(old_doc), len(new_doc))):

#         old_page = old_doc[i]
#         new_page = new_doc[i]

#         page = out.new_page(
#             width=old_page.rect.width,
#             height=old_page.rect.height
#         )

#         page.show_pdf_page(page.rect, old_doc, i)

#         ow = old_page.get_text("words")
#         nw = new_page.get_text("words")

#         diffs = dmp.diff_main(
#             " ".join(w[4] for w in ow),
#             " ".join(w[4] for w in nw)
#         )
#         dmp.diff_cleanupSemantic(diffs)

#         oi = ni = 0
#         grouped = {}

#         for op, txt in diffs:
#             words = txt.split()

#             if op == 0:
#                 oi += len(words)
#                 ni += len(words)
#                 continue

#             for _ in words:

#                 if op == -1 and oi < len(ow):
#                     x0,y0,x1,y1,w,*_ = ow[oi]
#                     line = int(y0 // 14)

#                     grouped.setdefault(line, {
#                         "before": [],
#                         "after": [],
#                         "count": 0
#                     })

#                     grouped[line]["before"].append(w)
#                     grouped[line]["count"] += 1

#                     page.draw_rect(
#                         fitz.Rect(x0,y0,x1,y1),
#                         fill=(1,0.3,0.3),
#                         fill_opacity=0.3
#                     )

#                     oi += 1

#                 elif op == 1 and ni < len(nw):
#                     x0,y0,x1,y1,w,*_ = nw[ni]
#                     line = int(y0 // 14)

#                     grouped.setdefault(line, {
#                         "before": [],
#                         "after": [],
#                         "count": 0
#                     })

#                     grouped[line]["after"].append(w)
#                     grouped[line]["count"] += 1

#                     page.draw_rect(
#                         fitz.Rect(x0,y0,x1,y1),
#                         fill=(0.4,0.7,1),
#                         fill_opacity=0.3
#                     )

#                     ni += 1

#                 elif oi < len(ow) and ni < len(nw):
#                     x0,y0,x1,y1,owd,*_ = ow[oi]
#                     _,_,_,_,nwd,*_ = nw[ni]

#                     if owd != nwd:
#                         line = int(y0 // 14)

#                         grouped.setdefault(line, {
#                             "before": [],
#                             "after": [],
#                             "count": 0
#                         })

#                         grouped[line]["before"].append(owd)
#                         grouped[line]["after"].append(nwd)
#                         grouped[line]["count"] += 1

#                         page.draw_rect(
#                             fitz.Rect(x0,y0,x1,y1),
#                             fill=(1,0.85,0.3),
#                             fill_opacity=0.3
#                         )

#                     oi += 1
#                     ni += 1

#         # ADD GROUPED ICON IF THRESHOLD MET
#         for line, data in grouped.items():
#             if data["count"] >= GROUP_THRESHOLD:
#                 add_group_comment(
#                     page,
#                     page.rect.width - 18,
#                     line * 14,
#                     data["before"],
#                     data["after"]
#                 )

#     out.save(output_pdf)
#     out.close()
#     old_doc.close()
#     new_doc.close()


# # -------------------------------------------------
# # RUN
# # -------------------------------------------------
# if __name__ == "__main__":
#     compare_pdfs("old.pdf", "new.pdf", "compare_output.pdf")
#     print("✅ FINAL GROUPED PDF comparison completed successfully")



import fitz  # PyMuPDF
from diff_match_patch import diff_match_patch
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, black
from datetime import datetime
import os
import tempfile

GROUP_THRESHOLD = 2

# -------------------------------------------------
# METADATA
# -------------------------------------------------
def get_pdf_metadata(path):
    doc = fitz.open(path)
    meta = {
        "name": os.path.basename(path),
        "pages": doc.page_count,
        "size": f"{os.path.getsize(path)/(1024*1024):.2f} MB",
        "modified": datetime.fromtimestamp(os.path.getmtime(path)).strftime("%d/%m/%Y %H:%M:%S")
    }
    doc.close()
    return meta

# -------------------------------------------------
# SUMMARY PAGE (Page 1 of your report)
# -------------------------------------------------
def create_summary(old_pdf, new_pdf, diffs, out_pdf):
    insertions = sum(len(d[1].split()) for d in diffs if d[0] == 1)
    deletions = sum(len(d[1].split()) for d in diffs if d[0] == -1)
    # Simplified replacement logic for the summary
    replacements = sum(1 for i in range(len(diffs)-1) if diffs[i][0] == -1 and diffs[i+1][0] == 1)
    total = insertions + deletions + replacements

    o = get_pdf_metadata(old_pdf)
    n = get_pdf_metadata(new_pdf)

    c = canvas.Canvas(out_pdf, pagesize=A4)
    w, h = A4

    c.setFont("Helvetica", 9)
    c.setFillColor(HexColor("#888"))
    c.drawCentredString(w/2, h-40, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

    c.setFont("Helvetica-Bold", 20)
    c.setFillColor(black)
    c.drawCentredString(w/2, h-70, "Compare Results")

    # Header details are dynamic: they come from the actual input PDF metadata.
    c.setFont("Helvetica", 12)
    c.setFillColor(HexColor("#888"))
    c.drawCentredString(110, h-130, "Old File:")
    c.drawCentredString(w-110, h-130, "New File:")

    c.setFillColor(HexColor("#444"))
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(110, h-155, o["name"])
    c.drawCentredString(w-110, h-155, n["name"])

    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(HexColor("#888"))
    c.drawCentredString(110, h-182, f'{o["pages"]} pages ({o["size"]})')
    c.drawCentredString(w-110, h-182, f'{n["pages"]} pages ({n["size"]})')

    c.setFont("Helvetica", 13)
    c.setFillColor(HexColor("#7f7f7f"))
    c.drawCentredString(110, h-208, o["modified"])
    c.drawCentredString(w-110, h-208, n["modified"])

    c.setFillColor(HexColor("#999"))
    c.setFont("Helvetica", 16)
    c.drawCentredString(w/2, h-165, "versus")

    # Summary Stats
    y = h-250
    c.setFillColor(black)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Total Changes")
    c.setFont("Helvetica-Bold", 48)
    c.drawString(50, y-50, str(total))

    c.setFont("Helvetica-Bold", 12)
    c.drawString(220, y, "Content Breakdown")
    c.setFont("Helvetica", 11)
    c.drawString(220, y-25, f"• {replacements} Replacements")
    c.drawString(220, y-45, f"• {insertions} Insertions")
    c.drawString(220, y-65, f"• {deletions} Deletions")

    c.showPage()
    c.save()

# -------------------------------------------------
# GROUPED ANNOTATIONS
# -------------------------------------------------
def add_group_comment(page, x, y, before_words, after_words):
    before_text = " ".join(before_words).strip()
    after_text = " ".join(after_words).strip()
    if before_text and not after_text:
        subject = "DELETE"
    elif after_text and not before_text:
        subject = "INSERT"
    else:
        subject = "REPLACE"

    popup_text = (
        f"[Old]: \"{before_text or '(none)'}\"\n"
        f"[New]: \"{after_text or '(none)'}\""
    )

    # Force comment-bubble icon style in viewers that honor icon at creation.
    try:
        annot = page.add_text_annot((x, y), popup_text, icon="Comment")
    except TypeError:
        # Backward-compatible fallback for older PyMuPDF versions.
        annot = page.add_text_annot((x, y), popup_text)

    if before_text and not after_text:
        color = (1, 0.3, 0.3)  # Red for Delete
    elif after_text and not before_text:
        color = (0.4, 0.7, 1)  # Blue for Insert
    else:
        color = (1, 0.85, 0.3) # Yellow for Replace

    annot.set_colors(stroke=color)
    annot.set_info({
        "icon": "Comment",
        "title": "PDF Compare",
        "subject": subject
    })
    annot.set_open(False)
    annot.set_flags(4)  # PRINT
    annot.update()

# -------------------------------------------------
# MAIN COMPARE LOGIC
# -------------------------------------------------
def compare_pdfs(old_pdf, new_pdf, output_pdf):
    old_doc = fitz.open(old_pdf)
    new_doc = fitz.open(new_pdf)
    dmp = diff_match_patch()

    # Generate the Summary Page first
    full_old = " ".join(p.get_text() for p in old_doc)
    full_new = " ".join(p.get_text() for p in new_doc)
    summary_diffs = dmp.diff_main(full_old, full_new)
    dmp.diff_cleanupSemantic(summary_diffs)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        create_summary(old_pdf, new_pdf, summary_diffs, tmp.name)
        out = fitz.open(tmp.name)

    # Process Pages
    for i in range(min(len(old_doc), len(new_doc))):
        old_page = old_doc[i]
        new_page = new_doc[i]
        page = out.new_page(width=new_page.rect.width, height=new_page.rect.height)
        page.show_pdf_page(page.rect, new_doc, i) # Overlay new content

        ow = old_page.get_text("words") # (x0, y0, x1, y1, "word", block_no, line_no, word_no)
        nw = new_page.get_text("words")
        
        diffs = dmp.diff_main(" ".join(w[4] for w in ow), " ".join(w[4] for w in nw))
        dmp.diff_cleanupSemantic(diffs)

        oi = ni = 0
        delete_runs = []
        insert_runs = []
        replace_runs = []
        active_delete = None
        active_insert = None

        def flush_active_runs():
            nonlocal active_delete, active_insert
            if active_delete is None and active_insert is None:
                return
            if active_delete is not None and active_insert is not None:
                replace_runs.append({
                    "before": active_delete["before"] + active_insert["before"],
                    "after": active_delete["after"] + active_insert["after"],
                    "y": min(active_delete["y"], active_insert["y"]),
                    "x": max(active_delete["x"], active_insert["x"]),
                    "old_rects": active_delete["old_rects"] + active_insert["old_rects"],
                    "new_rects": active_delete["new_rects"] + active_insert["new_rects"],
                })
            elif active_delete is not None:
                delete_runs.append(active_delete)
            else:
                insert_runs.append(active_insert)
            active_delete = None
            active_insert = None

        for op, txt in diffs:
            words = txt.split()
            if not words: continue

            if op == 0: # No change
                # Any unchanged segment ends the current change run.
                flush_active_runs()
                oi += len(words)
                ni += len(words)
            elif op == -1: # Deletion
                # If a complete replace run is already formed, close it before starting a new one.
                if active_delete is not None and active_insert is not None:
                    flush_active_runs()
                for _ in range(len(words)):
                    if oi < len(ow):
                        rect = fitz.Rect(ow[oi][:4])
                        if active_delete is None:
                            active_delete = {
                                "before": [],
                                "after": [],
                                "y": rect.y0,
                                "x": rect.x1,
                                "old_rects": [],
                                "new_rects": []
                            }
                        active_delete["x"] = max(active_delete["x"], rect.x1)
                        active_delete["y"] = min(active_delete["y"], rect.y0)
                        active_delete["before"].append(ow[oi][4])
                        active_delete["old_rects"].append(rect)
                        oi += 1
            elif op == 1: # Insertion
                # If a complete replace run is already formed, close it before starting a new one.
                if active_delete is not None and active_insert is not None:
                    flush_active_runs()
                for _ in range(len(words)):
                    if ni < len(nw):
                        rect = fitz.Rect(nw[ni][:4])
                        if active_insert is None:
                            active_insert = {
                                "before": [],
                                "after": [],
                                "y": rect.y0,
                                "x": rect.x1,
                                "old_rects": [],
                                "new_rects": []
                            }
                        active_insert["x"] = max(active_insert["x"], rect.x1)
                        active_insert["y"] = min(active_insert["y"], rect.y0)
                        active_insert["after"].append(nw[ni][4])
                        active_insert["new_rects"].append(rect)
                        ni += 1

        # Flush trailing changes at end of page diff.
        flush_active_runs()

        # Draw highlights after classification so replace can be colored distinctly.
        for data in delete_runs:
            for rect in data["old_rects"]:
                page.draw_rect(rect, color=None, fill=(1, 0.3, 0.3), fill_opacity=0.3)
        for data in insert_runs:
            for rect in data["new_rects"]:
                page.draw_rect(rect, color=None, fill=(0.4, 0.7, 1), fill_opacity=0.3)
        for data in replace_runs:
            for rect in data["old_rects"] + data["new_rects"]:
                page.draw_rect(rect, color=None, fill=(1, 0.85, 0.3), fill_opacity=0.3)

        # Add Grouped Margin Annotations
        for data in delete_runs:
            icon_x = min(page.rect.width - 20, data["x"] + 6)
            add_group_comment(page, icon_x, data["y"], data["before"], data["after"])

        for data in insert_runs:
            icon_x = min(page.rect.width - 20, data["x"] + 6)
            add_group_comment(page, icon_x, data["y"], data["before"], data["after"])

        for data in replace_runs:
            icon_x = min(page.rect.width - 20, data["x"] + 6)
            add_group_comment(page, icon_x, data["y"], data["before"], data["after"])

    out.save(output_pdf)
    out.close()
    old_doc.close()
    new_doc.close()

if __name__ == "__main__":
    compare_pdfs("old.pdf", "new.pdf", "compare_output.pdf")
