import docx

# Create a test Word document
doc = docx.Document()

# Add a title
doc.add_heading('Test Word Document', level=1)

# Add some paragraphs
doc.add_paragraph('This is a test Word document to verify the RAG system can handle Word files properly.')
doc.add_paragraph('Word documents are commonly used for business reports, formal communications, and other professional documents.')
doc.add_paragraph('The RAG system should be able to extract text from Word documents and make it available for retrieval.')

# Add a table
table = doc.add_table(rows=3, cols=3)
table.style = 'Table Grid'

# Add table headers
table.cell(0, 0).text = 'Name'
table.cell(0, 1).text = 'Age'
table.cell(0, 2).text = 'Department'

# Add table data
table.cell(1, 0).text = 'John Doe'
table.cell(1, 1).text = '30'
table.cell(1, 2).text = 'Engineering'

table.cell(2, 0).text = 'Jane Smith'
table.cell(2, 1).text = '28'
table.cell(2, 2).text = 'Marketing'

# Add another paragraph
doc.add_paragraph('This document contains both regular text and tabular data to test the Word loader.')

# Save the document
doc.save('test_word.docx')

print('Test Word document created: test_word.docx')
