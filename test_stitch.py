import fitz

def stitch_pdf_pages(input_path, output_path):
    doc = fitz.open(input_path)
    new_doc = fitz.open()
    for i in range(0, len(doc), 2):
        page_left = doc[i]
        page_right = doc[i+1] if i + 1 < len(doc) else None
        
        r1 = page_left.rect
        w, h = r1.width, r1.height
        
        new_page = new_doc.new_page(width=w*2, height=h)
        new_page.show_pdf_page(fitz.Rect(0, 0, w, h), doc, i)
        
        if page_right:
            new_page.show_pdf_page(fitz.Rect(w, 0, w*2, h), doc, i+1)
            
    new_doc.save(output_path)
    doc.close()
    new_doc.close()

stitch_pdf_pages("test.pdf", "test_out.pdf")
