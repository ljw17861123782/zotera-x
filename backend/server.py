from flask import Flask, request, jsonify
import os
import sys
import subprocess
import shutil
import tempfile
import fitz  # PyMuPDF for stitching pages

app = Flask(__name__)

@app.route('/translate', methods=['POST'])
def translate():
    try:
        data = request.get_json()
        file_path = data.get('file_path')

        if not file_path or not os.path.exists(file_path):
            return jsonify({'error': 'Invalid file path'}), 400

        print(f"Received request to translate: {file_path}")
        print("Starting real AI translation via pdf2zh (this might take a few minutes)...")

        # Get pdf2zh.exe path in the same Scripts folder as python.exe
        pdf2zh_exe = os.path.join(os.path.dirname(sys.executable), 'pdf2zh.exe')
        
        if not os.path.exists(pdf2zh_exe):
            print(f"!!! ERROR: Could not find pdf2zh at {pdf2zh_exe}")
            print("Make sure you are running this server using the virtual environment (venv) where pdf2zh is installed!")
            return jsonify({'error': f'Cannot find pdf2zh executable at {pdf2zh_exe}'}), 500

        # Create a temporary directory to avoid Zotero Permission Denied locking errors!
        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_filename = os.path.basename(file_path)
            temp_pdf_path = os.path.join(temp_dir, pdf_filename)
            
            # Copy original file to the safe isolated temp directory
            shutil.copy2(file_path, temp_pdf_path)
            
            # Run pdf2zh isolated in the temp dir
            result = subprocess.run(
                [pdf2zh_exe, temp_pdf_path],
                capture_output=True,
                cwd=temp_dir
            )

            try:
                error_text = result.stderr.decode('utf-8', errors='replace') if result.stderr else ''
                out_text = result.stdout.decode('utf-8', errors='replace') if result.stdout else ''
            except Exception:
                error_text = "Could not decode stderr"
                out_text = "Could not decode stdout"

            if result.returncode != 0:
                print(f"pdf2zh error stdout: {out_text}")
                print(f"pdf2zh error stderr: {error_text}")
                return jsonify({'error': f"Translation failed: {error_text}"}), 500

            # Find the translated file in the temp dir
            base_name, ext = os.path.splitext(pdf_filename)
            temp_mono_pdf = os.path.join(temp_dir, f"{base_name}-mono.pdf")
            temp_dual_pdf = os.path.join(temp_dir, f"{base_name}-dual.pdf")

            if os.path.exists(temp_mono_pdf):
                print("Translation finished. Returning pure translated mono PDF...")
                final_output_path = file_path.replace('.pdf', '-zh.pdf')
                shutil.copy2(temp_mono_pdf, final_output_path)
                print(f"Real translated file created at: {final_output_path}")
                return jsonify({'status': 'success', 'output_path': final_output_path})
            elif os.path.exists(temp_dual_pdf):
                print("Translation finished, extracting pure translation from dual PDF...")
                temp_extract_pdf = os.path.join(temp_dir, f"{base_name}-zh.pdf")
                try:
                    doc = fitz.open(temp_dual_pdf)
                    new_doc = fitz.open()

                    # pdf2zh dual output usually has: Page 0 (Orig), Page 1 (Transl)...
                    for i in range(1, len(doc), 2):
                        new_doc.insert_pdf(doc, from_page=i, to_page=i)
                            
                    new_doc.save(temp_extract_pdf)
                    doc.close()
                    new_doc.close()
                    
                    final_output_path = file_path.replace('.pdf', '-zh.pdf')
                    shutil.copy2(temp_extract_pdf, final_output_path)
                    print(f"Real translated file created at: {final_output_path}")
                    return jsonify({'status': 'success', 'output_path': final_output_path})
                except Exception as extract_err:
                    print(f"Extraction failed: {extract_err}. Falling back to default dual pdf...")
                    final_output_path = file_path.replace('.pdf', '-dual.pdf')
                    shutil.copy2(temp_dual_pdf, final_output_path)
                    return jsonify({'status': 'success', 'output_path': final_output_path})
            else:
                print(f"Translation finished but file not found. stdout: {out_text}")
                return jsonify({'error': 'Translation finished but expected translated file not found.'}), 500
    except Exception as e:
        print(f"Error in translate endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Zotera-X REAL Backend Server with pdf2zh on http://127.0.0.1:8888 ...")
    app.run(host='127.0.0.1', port=8888, debug=False)
