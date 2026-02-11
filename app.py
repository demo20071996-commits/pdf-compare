import streamlit as st
import os
from compare import compare_pdfs

st.set_page_config(page_title="PDF Comparison Tool")

st.title("📄 PDF Comparison Tool")
st.write("Upload original and updated PDFs to generate annotated comparison report.")

original_file = st.file_uploader("Upload Original PDF", type=["pdf"])
updated_file = st.file_uploader("Upload Updated PDF", type=["pdf"])

if original_file and updated_file:
    if st.button("Compare PDFs"):
        os.makedirs("temp", exist_ok=True)

        original_path = "temp/original.pdf"
        updated_path = "temp/updated.pdf"
        output_path = "temp/comparison_output.pdf"

        with open(original_path, "wb") as f:
            f.write(original_file.read())

        with open(updated_path, "wb") as f:
            f.write(updated_file.read())

        compare_pdfs(original_path, updated_path, output_path)

        st.success("✅ Comparison completed!")

        with open(output_path, "rb") as f:
            st.download_button(
                label="⬇️ Download Comparison PDF",
                data=f,
                file_name="comparison_output.pdf",
                mime="application/pdf"
            )
