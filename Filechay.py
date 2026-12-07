import os

thu_muc = os.path.expanduser("~/Desktop/SÁNG TẠO THANH THIẾU NIÊN, NHI ĐỒNG")
file_goc = os.path.join(thu_muc, "BanDo_3Tinh_Chuan.html")

with open(file_goc, "r", encoding="utf-8") as f:
    html = f.read()


html = html.replace("font-family: Arial, sans-serif;", 'font-family: "Times New Roman", Times, serif;')
html = html.replace("justify-content: space-between;", "justify-content: center;")
html = html.replace('<span class="tag">DỮ LIỆU CẤP HUYỆN</span>', "")

file_index = os.path.join(thu_muc, "index.html")
with open(file_index, "w", encoding="utf-8") as f:
    f.write(html)

print("Dung lượng file index.html:", os.path.getsize(file_index), "bytes")
os.system(f'open -a "Google Chrome" "{file_index}"')
