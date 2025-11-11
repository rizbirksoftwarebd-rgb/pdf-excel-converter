import os
import pdfplumber
import pandas as pd


class PDFProcessor:
    def process_pdf(self, input_path: str, original_filename: str, output_folder: str):
        try:
            output_rows = []
            headers = None
            pages_processed = 0

            with pdfplumber.open(input_path) as pdf:
                for page_num, page in enumerate(pdf.pages, start=1):
                    table = page.extract_table()
                    if not table:
                        continue

                    for row in table:
                        if not row or self._is_metadata_row(row[0] if row else ""):
                            continue

                        row = [cell.replace("\n", "").strip() if cell else "" for cell in row]

                        if headers is None:
                            headers = row
                        else:
                            if row == headers:
                                continue
                            output_rows.append(row)

                    pages_processed += 1

            if not output_rows or headers is None:
                return {
                    "success": False,
                    "message": "No valid table data found in PDF"
                }

            # Create Excel file
            output_path = self._create_excel(headers, output_rows, original_filename, output_folder)
            file_size = os.path.getsize(output_path)

            return {
                "success": True,
                "message": "PDF successfully converted to Excel",
                "filename": os.path.basename(output_path),
                "file_size": file_size,
                "pages_processed": pages_processed
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Processing failed: {str(e)}"
            }

    def _is_metadata_row(self, first_cell: str) -> bool:
        if not first_cell:
            return True
        first_cell_str = str(first_cell)
        return any(term in first_cell_str for term in ['Page', 'End of Report'])

    def _create_excel(self, headers, data_rows, original_filename: str, output_folder: str):
        max_cols = max(len(headers), *(len(r) for r in data_rows))
        headers = headers + [""] * (max_cols - len(headers))
        data_rows = [r + [""] * (max_cols - len(r)) for r in data_rows]

        df = pd.DataFrame(data_rows, columns=headers)

        input_name = os.path.splitext(os.path.basename(original_filename))[0]
        file_id = str(uuid.uuid4())[:8]
        output_filename = f"{input_name}_{file_id}.xlsx"
        output_path = os.path.join(output_folder, output_filename)

        df.to_excel(output_path, index=False)
        return output_path