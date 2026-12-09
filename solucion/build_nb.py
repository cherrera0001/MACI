import nbformat, re, sys
src=open('nb_src.py',encoding='utf-8').read()
cells=[]; 
for block in re.split(r'^# %%', src, flags=re.M)[1:]:
    if block.startswith(' [markdown]'):
        body=block[len(' [markdown]'):].strip('\n')
        body='\n'.join(l[2:] if l.startswith('# ') else ('' if l=='#' else l) for l in body.split('\n'))
        cells.append(nbformat.v4.new_markdown_cell(body))
    else:
        cells.append(nbformat.v4.new_code_cell(block.strip('\n')))
nb=nbformat.v4.new_notebook(cells=cells, metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'},'language_info':{'name':'python'}})
nbformat.write(nb,'Tarea2_NorthRetail.ipynb'); print(len(cells),'cells')
